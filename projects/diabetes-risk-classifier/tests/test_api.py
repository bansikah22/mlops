import joblib
from fastapi.testclient import TestClient
from sklearn.dummy import DummyClassifier

from diabetes_risk import api


def test_health_and_prediction_with_a_model(tmp_path, monkeypatch) -> None:
    model_path = tmp_path / "model.joblib"
    model = DummyClassifier(strategy="constant", constant=1)
    model.fit([[0] * 8, [1] * 8], [0, 1])
    joblib.dump(model, model_path)
    monkeypatch.setattr(api, "MODEL_PATH", model_path)
    api.load_model.cache_clear()
    client = TestClient(api.app)

    assert client.get("/health").json() == {"status": "ok"}
    response = client.post(
        "/predict",
        json={
            "pregnancies": 6,
            "glucose": 148,
            "blood_pressure": 72,
            "skin_thickness": 35,
            "insulin": 0,
            "bmi": 33.6,
            "diabetes_pedigree_function": 0.627,
            "age": 50,
        },
    )

    assert response.status_code == 200
    assert response.json()["prediction"] == 1
    assert response.json()["probability"] == 1.0