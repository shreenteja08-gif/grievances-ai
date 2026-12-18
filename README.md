# Grievances AI – Smart Public Grievance Management System

A full-stack civic grievance intake, automated ML urgency triage, and administrative resolution platform built with **FastAPI**, **SQLite**, **Scikit-learn**, and responsive **HTML/CSS/JavaScript**.

## Project Structure

```text
grievances-ai/
├── backend/
│   ├── app.py                  # FastAPI API & static frontend host
│   ├── database.py             # SQLite persistence & filtering queries
│   ├── schemas.py              # Pydantic validation & response schemas
│   ├── ml_service.py           # Joblib Scikit-learn model loader & inference
│   ├── ml/
│   │   └── train_model.py      # Trains TF-IDF + classifier pipeline from CSV
│   └── models/
│       ├── urgency_pipeline.joblib
│       ├── model_metadata.json
│       └── README.md           # Teammate model drop-in guide
├── data/
│   ├── grievances_dataset.csv  # 600-row multilingual grievance dataset
│   └── grievances.db           # SQLite database (auto-initialized on startup)
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   └── test_api.py
└── requirements.txt
```

## Setup & Execution

1. **Activate the virtual environment** (or install `requirements.txt` in Python 3.10+):
   ```powershell
   cd c:\Users\abine\.antigravity-ide\grievances-ai
   .\.venv\Scripts\Activate.ps1
   ```

2. **(Optional) Retrain the ML pipeline from the CSV dataset**:
   ```powershell
   python -m backend.ml.train_model
   ```

3. **Run the application**:
   Double-click `start.bat` (or run `.\start.ps1`), or start manually:
   ```powershell
   uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
   ```

4. **Open in browser**:
   - Application UI: `http://127.0.0.1:8000`
   - Interactive API Docs (Swagger): `http://127.0.0.1:8000/docs`

## Running Automated Tests

```powershell
python -m unittest discover -s tests -v
```

## Integrating Your Teammate's Trained Model

Drop your teammate's `.joblib` or `.pkl` files into `backend/models/` (for example `teammate_pipeline.joblib`, or `teammate_model.joblib` + `teammate_vectorizer.joblib`), then click **ML Model Info → Reload Model Artifacts** in the Admin Dashboard or call `POST /api/ml/reload`.
