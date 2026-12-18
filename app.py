"""FastAPI application for Grievances AI – Smart Public Grievance Management System."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.database import (
    create_grievance,
    get_grievance_by_id,
    get_stats,
    init_db,
    list_grievances,
    update_grievance_status,
)
from backend.ml_service import ml_service
from backend.schemas import (
    ALLOWED_CATEGORIES,
    ALLOWED_STATUSES,
    GrievanceCreate,
    GrievanceListResponse,
    GrievanceRecord,
    GrievanceStats,
    GrievanceStatusUpdate,
    PredictRequest,
    PredictResponse,
)


FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Grievances AI – Smart Public Grievance Management System",
    version="1.0.0",
    description="Civic grievance intake, ML-powered urgency classification, and administrative triage API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    stats = get_stats()
    ml_status = ml_service.get_status()
    return {
        "status": "ok",
        "database": "connected",
        "total_grievances": stats["total"],
        "ml": ml_status,
    }


@app.get("/api/categories")
def get_metadata():
    return {
        "categories": ALLOWED_CATEGORIES,
        "statuses": ALLOWED_STATUSES,
        "urgencies": ["Low", "Medium", "High", "Critical"],
    }


@app.get("/api/ml/status")
def get_ml_status():
    return ml_service.get_status()


@app.post("/api/ml/reload")
def reload_ml_model():
    return ml_service.reload_model()


@app.post("/api/predict", response_model=PredictResponse)
def predict_urgency(payload: PredictRequest):
    text = payload.combined_text()
    if len(text) < 3:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Please provide at least 3 characters of complaint text for urgency prediction.",
        )
    result = ml_service.predict(text)
    return PredictResponse(**result)


@app.post(
    "/api/grievances",
    response_model=GrievanceRecord,
    status_code=status.HTTP_201_CREATED,
)
def submit_grievance(payload: GrievanceCreate):
    combined_text = f"{payload.title}. {payload.description}".strip()
    prediction = ml_service.predict(combined_text)
    created = create_grievance(payload.model_dump(), prediction)
    return GrievanceRecord(**created)


@app.get("/api/grievances", response_model=GrievanceListResponse)
def fetch_grievances(
    search: Optional[str] = Query(default=None, max_length=200),
    category: Optional[str] = Query(default=None, max_length=80),
    urgency: Optional[str] = Query(default=None, max_length=30),
    grievance_status: Optional[str] = Query(default=None, alias="status", max_length=40),
    email: Optional[str] = Query(default=None, max_length=120),
    sort: str = Query(default="newest", pattern="^(newest|oldest|urgency)$"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    items, total = list_grievances(
        search=search,
        category=category,
        urgency=urgency,
        status=grievance_status,
        email=email,
        sort=sort,
        limit=limit,
        offset=offset,
    )
    stats = get_stats()
    return GrievanceListResponse(
        items=[GrievanceRecord(**item) for item in items],
        total=total,
        stats=GrievanceStats(**stats),
    )


@app.get("/api/grievances/{grievance_id}", response_model=GrievanceRecord)
def fetch_single_grievance(grievance_id: str):
    item = get_grievance_by_id(grievance_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Grievance '{grievance_id}' was not found.",
        )
    return GrievanceRecord(**item)


@app.patch("/api/grievances/{grievance_id}/status", response_model=GrievanceRecord)
@app.put("/api/grievances/{grievance_id}/status", response_model=GrievanceRecord)
def change_grievance_status(grievance_id: str, payload: GrievanceStatusUpdate):
    updated = update_grievance_status(
        grievance_id=grievance_id,
        status=payload.status,
        admin_notes=payload.admin_notes,
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Grievance '{grievance_id}' was not found.",
        )
    return GrievanceRecord(**updated)


@app.get("/api/stats", response_model=GrievanceStats)
def fetch_stats():
    return GrievanceStats(**get_stats())


if FRONTEND_DIR.is_dir():
    @app.get("/", include_in_schema=False)
    def serve_index():
        return FileResponse(FRONTEND_DIR / "index.html")

    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
