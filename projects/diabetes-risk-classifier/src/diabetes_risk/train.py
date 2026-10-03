"""Train and persist the educational diabetes-risk classifier."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from diabetes_risk.schema import FEATURE_COLUMNS, TARGET_COLUMN, validate_training_data

RANDOM_STATE = 42


def train(input_path: Path, output_dir: Path) -> dict[str, object]:
    """Train a reproducible model and return its recorded metadata."""
    try:
        dataframe = validate_training_data(pd.read_csv(input_path))
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Training data file not found: {input_path}") from error
    except PermissionError as error:
        raise PermissionError(f"Training data file is not readable: {input_path}") from error
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError(f"Failed to parse training data file: {input_path}") from error
    features = dataframe[FEATURE_COLUMNS]
    target = dataframe[TARGET_COLUMN]
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=target,
    )
    model = RandomForestClassifier(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=RANDOM_STATE,
    )
    model.fit(x_train, y_train)
    probabilities = model.predict_proba(x_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)

    metadata: dict[str, object] = {
        "model_name": "random_forest_classifier",
        "model_version": datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ"),
        "trained_at": datetime.now(UTC).isoformat(),
        "random_state": RANDOM_STATE,
        "input_path": str(input_path),
        "feature_columns": FEATURE_COLUMNS,
        "threshold": 0.5,
        "train_rows": len(x_train),
        "test_rows": len(x_test),
        "metrics": {
            "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
            "precision": round(float(precision_score(y_test, predictions)), 4),
            "recall": round(float(recall_score(y_test, predictions)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, probabilities)), 4),
        },
        "library_versions": {"scikit_learn": sklearn.__version__},
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_dir / "model.joblib")
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the diabetes-risk model")
    parser.add_argument("--input", type=Path, required=True, help="Path to input CSV")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/latest"),
        help="Directory for model and metadata",
    )
    arguments = parser.parse_args()
    metadata = train(arguments.input, arguments.output_dir)
    print(json.dumps(metadata["metrics"], indent=2))


if __name__ == "__main__":
    main()