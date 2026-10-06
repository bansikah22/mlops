from pathlib import Path

from hello_world_mlops import api
from hello_world_mlops.model import load_model, predict
from hello_world_mlops.train import train


def test_training_writes_a_loadable_model_and_metrics(tmp_path: Path) -> None:
    metrics = train(tmp_path)

    assert (tmp_path / "model.joblib").is_file()
    assert (tmp_path / "metrics.json").is_file()
    assert metrics["dataset"] == "sklearn Iris"
    prediction, probability = predict([5.1, 3.5, 1.4, 0.2], tmp_path / "model.joblib")
    assert prediction in {0, 1, 2}
    assert 0.0 <= probability <= 1.0


def test_api_serves_a_trained_model(tmp_path: Path, monkeypatch) -> None:
    train(tmp_path)
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "model.joblib"))
    load_model.cache_clear()
    client = api.app.test_client()

    assert client.get("/health").get_json() == {"status": "ok"}
    response = client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})

    assert response.status_code == 200
    assert response.get_json()["prediction"] in {0, 1, 2}


def test_api_rejects_incorrect_feature_count() -> None:
    client = api.app.test_client()
    response = client.post("/predict", json={"features": [5.1]})

    assert response.status_code == 400
    assert response.get_json() == {"detail": "Expected 4 numeric features."}