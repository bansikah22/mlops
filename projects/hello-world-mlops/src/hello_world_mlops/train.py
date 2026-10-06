"""Train and persist an Iris classifier with evaluation metrics."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


def train(output_dir: Path) -> dict[str, float | int | str]:
    dataset = load_iris()
    features_train, features_test, labels_train, labels_test = train_test_split(
        dataset.data,
        dataset.target,
        test_size=0.2,
        random_state=42,
        stratify=dataset.target,
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(features_train, labels_train)

    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_dir / "model.joblib")
    metadata: dict[str, float | int | str] = {
        "accuracy": round(float(accuracy_score(labels_test, model.predict(features_test))), 4),
        "dataset": "sklearn Iris",
        "feature_count": int(features_train.shape[1]),
        "trained_at": datetime.now(UTC).isoformat(),
    }
    (output_dir / "metrics.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return metadata


if __name__ == "__main__":
    print(json.dumps(train(Path("artifacts")), indent=2))