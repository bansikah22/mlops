import json
from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score


PARAMS_PATH = Path("params.yaml")
TRAIN_PATH = Path("data/processed/train.csv")
TEST_PATH = Path("data/processed/test.csv")
MODEL_PATH = Path("models/model.pkl")
METRICS_PATH = Path("metrics.json")
TARGET_COLUMN = "is_fraud"
DROP_COLUMNS = ["transaction_id", "merchant", TARGET_COLUMN]


def prepare_features(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    features = data.drop(columns=DROP_COLUMNS)
    labels = data[TARGET_COLUMN]
    features = pd.get_dummies(features, columns=["category"], dtype=int)
    return features, labels


def main() -> None:
    with PARAMS_PATH.open() as params_file:
        params = yaml.safe_load(params_file)

    train_data = pd.read_csv(TRAIN_PATH)
    test_data = pd.read_csv(TEST_PATH)
    train_features, train_labels = prepare_features(train_data)
    test_features, test_labels = prepare_features(test_data)
    test_features = test_features.reindex(columns=train_features.columns, fill_value=0)

    model = RandomForestClassifier(
        n_estimators=int(params["n_estimators"]),
        random_state=42,
    )
    model.fit(train_features, train_labels)
    predictions = model.predict(test_features)

    metrics = {
        "accuracy": round(float(accuracy_score(test_labels, predictions)), 4),
        "f1_score": round(float(f1_score(test_labels, predictions, zero_division=0)), 4),
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(f"{json.dumps(metrics, indent=2)}\n")
    print(
        f"Trained RandomForestClassifier with n_estimators={params['n_estimators']}"
    )
    print(f"Evaluation metrics: {metrics}")


if __name__ == "__main__":
    main()