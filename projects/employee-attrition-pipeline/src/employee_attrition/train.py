"""Train, evaluate, and persist an employee attrition classifier."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from employee_attrition.data import FEATURE_COLUMNS, load_sample_data
from employee_attrition.prepare import build_preprocessor, split_features_and_target


def train(output_dir: Path) -> dict[str, float | int | str]:
    """Train a deterministic classifier and persist model and metrics artifacts."""
    features, labels = split_features_and_target(load_sample_data())
    features_train, features_test, labels_train, labels_test = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )
    model = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            (
                "classifier",
                RandomForestClassifier(n_estimators=100, random_state=42),
            ),
        ]
    )
    model.fit(features_train, labels_train)
    predictions = model.predict(features_test)

    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_dir / "attrition_model.joblib")
    metrics: dict[str, float | int | str] = {
        "accuracy": round(float(accuracy_score(labels_test, predictions)), 4),
        "precision": round(float(precision_score(labels_test, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(labels_test, predictions, zero_division=0)), 4),
        "feature_count": len(FEATURE_COLUMNS),
        "dataset": "deterministic local employee sample",
        "trained_at": datetime.now(UTC).isoformat(),
    }
    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    return metrics


if __name__ == "__main__":
    print(json.dumps(train(Path("artifacts")), indent=2))