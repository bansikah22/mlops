"""FastAPI service for the employee attrition prediction model."""

from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from employee_attrition.model import ModelUnavailableError, load_model, model_path, predict

app = FastAPI(
    title="Employee Attrition Predictor",
    version="0.1.0",
    description="Educational output only. Do not use this model for employment decisions.",
)


class PredictionRequest(BaseModel):
    age: int = Field(ge=16, le=100)
    monthly_income: float = Field(gt=0)
    years_at_company: float = Field(ge=0)
    overtime: Literal["Yes", "No"]
    job_level: int = Field(ge=1, le=5)


class PredictionResponse(BaseModel):
    prediction: int
    probability: float
    model_note: str


@app.get("/health")
def health() -> dict[str, str]:
    """Report whether the configured model artifact can be loaded."""
    try:
        load_model(model_path())
    except ModelUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def prediction(request: PredictionRequest) -> PredictionResponse:
    """Return an attrition label and probability for one employee record."""
    try:
        label, probability = predict(request.model_dump())
    except ModelUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return PredictionResponse(
        prediction=label,
        probability=probability,
        model_note="Educational output only; do not use for employment decisions.",
    )