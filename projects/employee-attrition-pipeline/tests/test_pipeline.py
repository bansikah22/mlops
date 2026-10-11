from pathlib import Path

import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from employee_attrition import api
from employee_attrition.data import FEATURE_COLUMNS, load_sample_data
from employee_attrition.model import load_model, predict
from employee_attrition.prepare import split_features_and_target
from employee_attrition.train import train


def test_sample_data_matches_the_feature_contract() -> None:
    features, labels = split_features_and_target(load_sample_data())

    assert list(features.columns) == FEATURE_COLUMNS
    assert set(labels.unique()) == {0, 1}


def test_missing_required_columns_are_rejected() -> None:
    with pytest.raises(ValueError, match="overtime"):
        split_features_and_target(pd.DataFrame({"age": [30], "attrition": [0]}))


def test_training_writes_a_loadable_model_and_metrics(tmp_path: Path) -> None:
    metrics = train(tmp_path)
    model = joblib.load(tmp_path / "attrition_model.joblib")
    sample = load_sample_data().loc[[0], FEATURE_COLUMNS]

    assert (tmp_path / "metrics.json").is_file()
    assert metrics["feature_count"] == len(FEATURE_COLUMNS)
    assert model.predict(sample)[0] in {0, 1}


def test_prediction_interface_uses_the_trained_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    train(tmp_path)
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "attrition_model.joblib"))
    load_model.cache_clear()

    label, probability = predict(
        {
            "age": 25,
            "monthly_income": 3200,
            "years_at_company": 1,
            "overtime": "Yes",
            "job_level": 1,
        }
    )

    assert label in {0, 1}
    assert 0.0 <= probability <= 1.0


def test_api_serves_a_trained_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    train(tmp_path)
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "attrition_model.joblib"))
    load_model.cache_clear()
    client = TestClient(api.app)
    payload = {
        "age": 25,
        "monthly_income": 3200,
        "years_at_company": 1,
        "overtime": "Yes",
        "job_level": 1,
    }

    assert client.get("/health").json() == {"status": "ok"}
    response = client.post("/predict", json=payload)

    assert response.status_code == 200
    assert response.json()["prediction"] in {0, 1}


def test_api_rejects_invalid_request() -> None:
    client = TestClient(api.app)

    response = client.post(
        "/predict",
        json={
            "age": 25,
            "monthly_income": 3200,
            "years_at_company": 1,
            "overtime": "Maybe",
            "job_level": 1,
        },
    )

    assert response.status_code == 422