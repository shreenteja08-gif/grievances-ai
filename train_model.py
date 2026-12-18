"""Train a multilingual TF-IDF + Scikit-learn urgency classification pipeline
from data/grievances_dataset.csv and persist it with joblib.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import VotingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import FeatureUnion, Pipeline


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "grievances_dataset.csv"
MODELS_DIR = PROJECT_ROOT / "backend" / "models"
PIPELINE_PATH = MODELS_DIR / "urgency_pipeline.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"


def build_feature_union() -> FeatureUnion:
    """Combine word and character n-gram TF-IDF features to support
    English, Hindi, Tamil, and Telugu grievance text.
    """
    return FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=1,
                    max_features=20000,
                    sublinear_tf=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    max_features=40000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )


def train_and_evaluate() -> dict:
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["petition_text", "urgency"]).copy()
    X = df["petition_text"].astype(str).str.strip()
    y = df["urgency"].astype(str).str.strip()

    candidates = {
        "LogisticRegression": Pipeline(
            [
                ("features", build_feature_union()),
                (
                    "clf",
                    LogisticRegression(
                        C=5.0,
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=42,
                    ),
                ),
            ]
        ),
        "SoftVotingEnsemble": Pipeline(
            [
                ("features", build_feature_union()),
                (
                    "clf",
                    VotingClassifier(
                        estimators=[
                            (
                                "lr",
                                LogisticRegression(
                                    C=4.0,
                                    max_iter=2000,
                                    class_weight="balanced",
                                    random_state=42,
                                ),
                            ),
                            ("nb", ComplementNB(alpha=0.4)),
                        ],
                        voting="soft",
                        weights=[2, 1],
                    ),
                ),
            ]
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    best_name = None
    best_pipeline = None
    best_f1 = -1.0
    results = {}

    for name, pipe in candidates.items():
        oof_preds = cross_val_predict(pipe, X, y, cv=cv)
        acc = float(accuracy_score(y, oof_preds))
        macro_f1 = float(f1_score(y, oof_preds, average="macro"))
        weighted_f1 = float(f1_score(y, oof_preds, average="weighted"))
        results[name] = {
            "cv_accuracy": round(acc, 4),
            "cv_macro_f1": round(macro_f1, 4),
            "cv_weighted_f1": round(weighted_f1, 4),
        }
        print(f"\n=== {name} (5-fold Stratified CV) ===")
        print(f"Accuracy: {acc:.4f} | Macro F1: {macro_f1:.4f} | Weighted F1: {weighted_f1:.4f}")
        print(classification_report(y, oof_preds, digits=3))

        if macro_f1 > best_f1:
            best_f1 = macro_f1
            best_name = name
            best_pipeline = pipe

    assert best_pipeline is not None and best_name is not None
    best_pipeline.fit(X, y)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, PIPELINE_PATH)

    metadata = {
        "model_name": f"TF-IDF (Word+Char) + {best_name}",
        "artifact_file": PIPELINE_PATH.name,
        "dataset_file": DATA_PATH.name,
        "dataset_rows": int(len(df)),
        "classes": sorted(y.unique().tolist()),
        "languages": sorted(df["language"].dropna().unique().tolist()),
        "metrics": results[best_name],
        "all_candidates": results,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "source": "dataset_trained_pipeline",
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"\nSaved best pipeline ({best_name}) to {PIPELINE_PATH}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
