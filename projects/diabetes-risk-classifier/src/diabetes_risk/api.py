"""FastAPI service for the trained diabetes-risk model."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from diabetes_risk.schema import feature_record

MODEL_PATH = Path(os.getenv("MODEL_PATH", "artifacts/latest/model.joblib"))

app = FastAPI(
    title="Diabetes Risk Classifier",
    version="0.1.0",
    description="Educational only. This service is not medical advice or diagnostic software.",
)


class ModelUnavailableError(RuntimeError):
    """Raised when the configured model cannot serve predictions."""


class PredictionRequest(BaseModel):
    pregnancies: int = Field(ge=0, le=25)
    glucose: float = Field(ge=0, le=300)
    blood_pressure: float = Field(ge=0, le=250)
    skin_thickness: float = Field(ge=0, le=150)
    insulin: float = Field(ge=0, le=1000)
    bmi: float = Field(ge=0, le=100)
    diabetes_pedigree_function: float = Field(ge=0, le=3)
    age: int = Field(ge=1, le=120)


class PredictionResponse(BaseModel):
    prediction: int
    probability: float
    model_note: str


@lru_cache
def load_model() -> object:
    if not MODEL_PATH.is_file():
        raise ModelUnavailableError("Model artifact is unavailable.")
    try:
        return joblib.load(MODEL_PATH)
    except Exception as error:
        raise ModelUnavailableError("Model artifact could not be loaded.") from error


@app.get("/health")
def health() -> dict[str, str]:
    try:
        load_model()
    except ModelUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        model = load_model()
    except ModelUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    features = feature_record(
        [
            request.pregnancies,
            request.glucose,
            request.blood_pressure,
            request.skin_thickness,
            request.insulin,
            request.bmi,
            request.diabetes_pedigree_function,
            request.age,
        ]
    )
    try:
        probability = float(model.predict_proba(features)[0, 1])
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=503, detail="Model prediction is unavailable."
        ) from error
    return PredictionResponse(
        prediction=int(probability >= 0.5),
        probability=round(probability, 4),
        model_note="Educational output only; not medical advice or a diagnosis.",
    )