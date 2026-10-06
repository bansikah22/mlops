"""Flask API for Iris predictions."""

from __future__ import annotations

from flask import Flask, jsonify, request

from hello_world_mlops.model import ModelUnavailableError, load_model, predict

app = Flask(__name__)


@app.get("/health")
def health():
    try:
        load_model()
    except ModelUnavailableError:
        return jsonify(detail="Model artifact could not be loaded."), 503
    return jsonify(status="ok")


@app.post("/predict")
def prediction():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or "features" not in body:
        return jsonify(detail="Request JSON must include features."), 400
    try:
        result, probability = predict(body["features"])
    except ValueError as error:
        return jsonify(detail=str(error)), 400
    except ModelUnavailableError:
        return jsonify(detail="Model prediction is unavailable."), 503
    return jsonify(prediction=result, probability=probability)