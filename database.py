"""SQLite database layer for Grievances AI."""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple


DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "grievances.db"


def get_db_path() -> Path:
    env_path = os.getenv("GRIEVANCES_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


@contextmanager
def get_connection(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    target = db_path or get_db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[Path] = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS grievances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grievance_id TEXT UNIQUE NOT NULL,
                citizen_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                urgency TEXT NOT NULL,
                confidence REAL,
                probabilities_json TEXT NOT NULL DEFAULT '{}',
                prediction_source TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Submitted',
                admin_notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_grievances_status ON grievances(status)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_grievances_urgency ON grievances(urgency)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_grievances_category ON grievances(category)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_grievances_email ON grievances(email)"
        )


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    raw_probs = row["probabilities_json"] or "{}"
    try:
        probabilities = json.loads(raw_probs)
    except json.JSONDecodeError:
        probabilities = {}

    urgency = row["urgency"]
    urgency_tier = "High" if urgency == "Critical" else urgency

    return {
        "id": row["id"],
        "grievance_id": row["grievance_id"],
        "citizen_name": row["citizen_name"],
        "email": row["email"],
        "phone": row["phone"],
        "category": row["category"],
        "title": row["title"],
        "description": row["description"],
        "location": row["location"],
        "urgency": urgency,
        "urgency_tier": urgency_tier,
        "confidence": row["confidence"],
        "probabilities": probabilities,
        "prediction_source": row["prediction_source"],
        "status": row["status"],
        "admin_notes": row["admin_notes"] or "",
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _generate_grievance_id(conn: sqlite3.Connection, row_id: int) -> str:
    year = datetime.now(timezone.utc).year
    candidate = f"GRV-{year}-{row_id:04d}"
    existing = conn.execute(
        "SELECT 1 FROM grievances WHERE grievance_id = ?", (candidate,)
    ).fetchone()
    if not existing:
        return candidate
    suffix = 1
    while True:
        alt = f"GRV-{year}-{row_id:04d}-{suffix}"
        if not conn.execute(
            "SELECT 1 FROM grievances WHERE grievance_id = ?", (alt,)
        ).fetchone():
            return alt
        suffix += 1


def create_grievance(
    payload: Dict[str, Any],
    prediction: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        temp_id = f"TEMP-{datetime.now(timezone.utc).timestamp()}"
        cursor = conn.execute(
            """
            INSERT INTO grievances (
                grievance_id, citizen_name, email, phone, category,
                title, description, location, urgency, confidence,
                probabilities_json, prediction_source, status, admin_notes,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                temp_id,
                payload["citizen_name"],
                payload["email"],
                payload["phone"],
                payload["category"],
                payload["title"],
                payload["description"],
                payload["location"],
                prediction["urgency"],
                prediction.get("confidence"),
                json.dumps(prediction.get("probabilities", {})),
                prediction["prediction_source"],
                "Submitted",
                "",
                now,
                now,
            ),
        )
        row_id = int(cursor.lastrowid)
        grievance_id = _generate_grievance_id(conn, row_id)
        conn.execute(
            "UPDATE grievances SET grievance_id = ? WHERE id = ?",
            (grievance_id, row_id),
        )
        row = conn.execute(
            "SELECT * FROM grievances WHERE id = ?", (row_id,)
        ).fetchone()
        return _row_to_dict(row)


def get_grievance_by_id(
    grievance_id: str, db_path: Optional[Path] = None
) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM grievances WHERE UPPER(grievance_id) = UPPER(?)",
            (grievance_id.strip(),),
        ).fetchone()
        return _row_to_dict(row) if row else None


def list_grievances(
    *,
    search: Optional[str] = None,
    category: Optional[str] = None,
    urgency: Optional[str] = None,
    status: Optional[str] = None,
    email: Optional[str] = None,
    sort: str = "newest",
    limit: int = 100,
    offset: int = 0,
    db_path: Optional[Path] = None,
) -> Tuple[List[Dict[str, Any]], int]:
    clauses: List[str] = []
    params: List[Any] = []

    if search and search.strip():
        q = f"%{search.strip()}%"
        clauses.append(
            "(grievance_id LIKE ? OR citizen_name LIKE ? OR email LIKE ? OR title LIKE ? OR description LIKE ? OR location LIKE ?)"
        )
        params.extend([q, q, q, q, q, q])

    if category and category.strip() and category != "All":
        clauses.append("category = ?")
        params.append(category.strip())

    if urgency and urgency.strip() and urgency != "All":
        if urgency == "High+Critical":
            clauses.append("urgency IN ('High', 'Critical')")
        else:
            clauses.append("urgency = ?")
            params.append(urgency.strip())

    if status and status.strip() and status != "All":
        if status == "Pending":
            clauses.append("status IN ('Submitted', 'Under Review', 'In Progress')")
        else:
            clauses.append("status = ?")
            params.append(status.strip())

    if email and email.strip():
        clauses.append("LOWER(email) = LOWER(?)")
        params.append(email.strip())

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    order_sql = "ORDER BY created_at DESC, id DESC"
    if sort == "oldest":
        order_sql = "ORDER BY created_at ASC, id ASC"
    elif sort == "urgency":
        order_sql = """
            ORDER BY CASE urgency
                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                WHEN 'Low' THEN 4
                ELSE 5
            END ASC, created_at DESC, id DESC
        """

    with get_connection(db_path) as conn:
        count_row = conn.execute(
            f"SELECT COUNT(*) AS cnt FROM grievances {where_sql}", params
        ).fetchone()
        total = int(count_row["cnt"]) if count_row else 0

        rows = conn.execute(
            f"SELECT * FROM grievances {where_sql} {order_sql} LIMIT ? OFFSET ?",
            [*params, limit, offset],
        ).fetchall()
        return [_row_to_dict(r) for r in rows], total


def update_grievance_status(
    grievance_id: str,
    status: str,
    admin_notes: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT * FROM grievances WHERE UPPER(grievance_id) = UPPER(?)",
            (grievance_id.strip(),),
        ).fetchone()
        if not existing:
            return None

        notes_to_save = (
            admin_notes.strip()
            if admin_notes is not None
            else (existing["admin_notes"] or "")
        )
        conn.execute(
            """
            UPDATE grievances
            SET status = ?, admin_notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (status, notes_to_save, now, existing["id"]),
        )
        updated = conn.execute(
            "SELECT * FROM grievances WHERE id = ?", (existing["id"],)
        ).fetchone()
        return _row_to_dict(updated)


def get_stats(db_path: Optional[Path] = None) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        total = int(conn.execute("SELECT COUNT(*) FROM grievances").fetchone()[0])

        status_rows = conn.execute(
            "SELECT status, COUNT(*) AS cnt FROM grievances GROUP BY status"
        ).fetchall()
        by_status = {row["status"]: int(row["cnt"]) for row in status_rows}

        urgency_rows = conn.execute(
            "SELECT urgency, COUNT(*) AS cnt FROM grievances GROUP BY urgency"
        ).fetchall()
        by_urgency = {row["urgency"]: int(row["cnt"]) for row in urgency_rows}

        category_rows = conn.execute(
            "SELECT category, COUNT(*) AS cnt FROM grievances GROUP BY category"
        ).fetchall()
        by_category = {row["category"]: int(row["cnt"]) for row in category_rows}

        pending = (
            by_status.get("Submitted", 0)
            + by_status.get("Under Review", 0)
            + by_status.get("In Progress", 0)
        )
        resolved = by_status.get("Resolved", 0) + by_status.get("Closed", 0)
        critical_urgency = by_urgency.get("Critical", 0)
        high_urgency = by_urgency.get("High", 0) + critical_urgency

        return {
            "total": total,
            "pending": pending,
            "in_progress": by_status.get("In Progress", 0),
            "resolved": resolved,
            "high_urgency": high_urgency,
            "critical_urgency": critical_urgency,
            "by_urgency": by_urgency,
            "by_status": by_status,
            "by_category": by_category,
        }
