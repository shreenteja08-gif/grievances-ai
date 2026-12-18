"""Machine Learning inference service for Grievances AI.

Loads a trained Scikit-learn pipeline (or separate TF-IDF vectorizer + classifier)
using joblib/pickle. Prioritizes teammate drop-in model files or environment-configured
paths, falling back to the dataset-trained pipeline in backend/models/urgency_pipeline.joblib.
If no trained model artifact exists on disk, uses a clearly marked integration placeholder.
"""

from __future__ import annotations

import json
import math
import os
import pickle
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import joblib


MODELS_DIR = Path(__file__).resolve().parent / "models"
DEFAULT_PIPELINE_PATH = MODELS_DIR / "urgency_pipeline.joblib"
DEFAULT_METADATA_PATH = MODELS_DIR / "model_metadata.json"

NUMERIC_LABEL_MAP = {
    0: "Low",
    1: "Medium",
    2: "High",
    3: "Critical",
}


def _normalize_label(raw_label: Any) -> str:
    if isinstance(raw_label, (int, float)) and not isinstance(raw_label, bool):
        idx = int(raw_label)
        if idx in NUMERIC_LABEL_MAP:
            return NUMERIC_LABEL_MAP[idx]
    text = str(raw_label).strip()
    lowered = text.lower()
    mapping = {
        "low": "Low",
        "medium": "Medium",
        "med": "Medium",
        "high": "High",
        "critical": "Critical",
        "urgent": "High",
        "0": "Low",
        "1": "Medium",
        "2": "High",
        "3": "Critical",
    }
    return mapping.get(lowered, text.title() if text else "Medium")


def _load_artifact(path: Path) -> Any:
    try:
        return joblib.load(path)
    except Exception:
        with path.open("rb") as fh:
            return pickle.load(fh)


def _softmax(scores: list[float]) -> list[float]:
    max_s = max(scores)
    exps = [math.exp(s - max_s) for s in scores]
    total = sum(exps) or 1.0
    return [e / total for e in exps]


class UrgencyMLService:
    """Manages loading and predicting with the trained grievance urgency model."""

    def __init__(self, models_dir: Optional[Path] = None) -> None:
        self.models_dir = models_dir or MODELS_DIR
        self.pipeline: Any = None
        self.model: Any = None
        self.vectorizer: Any = None
        self.model_loaded: bool = False
        self.is_placeholder: bool = True
        self.prediction_source: str = "integration_placeholder"
        self.model_name: str = "Integration Placeholder (No Trained Model Loaded)"
        self.metadata: Dict[str, Any] = {}
        self.load_error: Optional[str] = None
        self.artifact_paths: list[str] = []
        self.reload_model()

    def _discover_artifacts(self) -> Tuple[Optional[Path], Optional[Path], Optional[Path], str]:
        env_pipeline = os.getenv("ML_PIPELINE_PATH")
        if env_pipeline and Path(env_pipeline).is_file():
            return Path(env_pipeline), None, None, "teammate_trained_model"

        env_model = os.getenv("ML_MODEL_PATH")
        env_vec = os.getenv("ML_VECTORIZER_PATH")
        if env_model and Path(env_model).is_file():
            vec_path = Path(env_vec) if env_vec and Path(env_vec).is_file() else None
            return None, Path(env_model), vec_path, "teammate_trained_model"

        # Check standard teammate drop-in filenames first
        teammate_pipelines = [
            "teammate_pipeline.joblib",
            "teammate_pipeline.pkl",
            "grievance_pipeline.joblib",
            "grievance_pipeline.pkl",
        ]
        for fname in teammate_pipelines:
            candidate = self.models_dir / fname
            if candidate.is_file():
                return candidate, None, None, "teammate_trained_model"

        teammate_pairs = [
            ("teammate_model.joblib", "teammate_vectorizer.joblib"),
            ("teammate_model.pkl", "teammate_vectorizer.pkl"),
            ("urgency_model.joblib", "tfidf_vectorizer.joblib"),
            ("urgency_model.pkl", "tfidf_vectorizer.pkl"),
            ("model.joblib", "vectorizer.joblib"),
            ("model.pkl", "vectorizer.pkl"),
        ]
        for model_name, vec_name in teammate_pairs:
            m_path = self.models_dir / model_name
            v_path = self.models_dir / vec_name
            if m_path.is_file() and v_path.is_file():
                return None, m_path, v_path, "teammate_trained_model"
            if m_path.is_file():
                return m_path, None, None, "teammate_trained_model"

        default_pipe = self.models_dir / DEFAULT_PIPELINE_PATH.name
        if default_pipe.is_file():
            return default_pipe, None, None, "dataset_trained_pipeline"

        return None, None, None, "integration_placeholder"

    def reload_model(self) -> Dict[str, Any]:
        self.pipeline = None
        self.model = None
        self.vectorizer = None
        self.model_loaded = False
        self.is_placeholder = True
        self.prediction_source = "integration_placeholder"
        self.model_name = "Integration Placeholder (No Trained Model Loaded)"
        self.metadata = {}
        self.load_error = None
        self.artifact_paths = []

        meta_path = self.models_dir / DEFAULT_METADATA_PATH.name
        if meta_path.is_file():
            try:
                self.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:
                self.metadata = {}

        pipe_path, model_path, vec_path, source = self._discover_artifacts()
        try:
            if pipe_path is not None:
                loaded = _load_artifact(pipe_path)
                self.pipeline = loaded
                self.model_loaded = True
                self.is_placeholder = False
                self.prediction_source = source
                self.artifact_paths = [str(pipe_path.name)]
                if source == "dataset_trained_pipeline" and self.metadata.get("model_name"):
                    self.model_name = str(self.metadata["model_name"])
                else:
                    self.model_name = f"Trained Model ({type(loaded).__name__})"
            elif model_path is not None:
                self.model = _load_artifact(model_path)
                self.artifact_paths = [str(model_path.name)]
                if vec_path is not None:
                    self.vectorizer = _load_artifact(vec_path)
                    self.artifact_paths.append(str(vec_path.name))
                self.model_loaded = True
                self.is_placeholder = False
                self.prediction_source = source
                self.model_name = f"Teammate Model ({type(self.model).__name__})"
        except Exception as exc:
            self.load_error = f"Failed to load ML artifact: {exc}"
            self.model_loaded = False
            self.is_placeholder = True
            self.prediction_source = "integration_placeholder"
            self.model_name = "Integration Placeholder (Model Load Error)"

        return self.get_status()

    def get_status(self) -> Dict[str, Any]:
        classes = self.metadata.get("classes", ["Low", "Medium", "High", "Critical"])
        if self.model_loaded:
            estimator = self.pipeline if self.pipeline is not None else self.model
            raw_classes = getattr(estimator, "classes_", None)
            if raw_classes is not None:
                classes = [_normalize_label(c) for c in raw_classes]

        return {
            "model_loaded": self.model_loaded,
            "is_placeholder": self.is_placeholder,
            "prediction_source": self.prediction_source,
            "model_name": self.model_name,
            "artifact_files": self.artifact_paths,
            "classes": classes,
            "metrics": self.metadata.get("metrics") if self.prediction_source == "dataset_trained_pipeline" else None,
            "dataset_rows": self.metadata.get("dataset_rows") if self.prediction_source == "dataset_trained_pipeline" else None,
            "languages": self.metadata.get("languages") if self.prediction_source == "dataset_trained_pipeline" else None,
            "load_error": self.load_error,
        }

    def predict(self, text: str) -> Dict[str, Any]:
        cleaned = (text or "").strip()
        if not cleaned:
            raise ValueError("Complaint text must not be empty for urgency prediction.")

        if not self.model_loaded:
            return {
                "urgency": "Medium",
                "urgency_tier": "Medium",
                "confidence": None,
                "probabilities": {},
                "model_loaded": False,
                "is_placeholder": True,
                "prediction_source": "integration_placeholder",
                "model_name": self.model_name,
                "notice": (
                    self.load_error
                    or "No trained ML model artifact found in backend/models/. "
                    "Using clearly marked integration placeholder."
                ),
            }

        try:
            if self.pipeline is not None:
                estimator = self.pipeline
                features = [cleaned]
            elif self.vectorizer is not None:
                estimator = self.model
                features = self.vectorizer.transform([cleaned])
            else:
                estimator = self.model
                features = [cleaned]

            raw_pred = estimator.predict(features)[0]
            urgency = _normalize_label(raw_pred)

            probabilities: Dict[str, float] = {}
            confidence: Optional[float] = None

            if hasattr(estimator, "predict_proba"):
                proba_vec = estimator.predict_proba(features)[0]
                classes = getattr(estimator, "classes_", [])
                for cls_label, prob in zip(classes, proba_vec):
                    norm_cls = _normalize_label(cls_label)
                    probabilities[norm_cls] = round(float(prob), 4)
                if urgency in probabilities:
                    confidence = probabilities[urgency]
                elif probabilities:
                    confidence = max(probabilities.values())
            elif hasattr(estimator, "decision_function"):
                dec = estimator.decision_function(features)
                scores = dec[0].tolist() if hasattr(dec[0], "tolist") else [float(dec[0])]
                classes = getattr(estimator, "classes_", [])
                if len(scores) == len(classes) and len(scores) > 1:
                    probs = _softmax(scores)
                    for cls_label, prob in zip(classes, probs):
                        probabilities[_normalize_label(cls_label)] = round(float(prob), 4)
                    confidence = probabilities.get(urgency)

            urgency_tier = "High" if urgency == "Critical" else urgency

            return {
                "urgency": urgency,
                "urgency_tier": urgency_tier,
                "confidence": confidence,
                "probabilities": probabilities,
                "model_loaded": True,
                "is_placeholder": False,
                "prediction_source": self.prediction_source,
                "model_name": self.model_name,
                "notice": None,
            }
        except Exception as exc:
            return {
                "urgency": "Medium",
                "urgency_tier": "Medium",
                "confidence": None,
                "probabilities": {},
                "model_loaded": False,
                "is_placeholder": True,
                "prediction_source": "prediction_error_fallback",
                "model_name": self.model_name,
                "notice": f"ML prediction failed gracefully: {exc}",
            }


ml_service = UrgencyMLService()
