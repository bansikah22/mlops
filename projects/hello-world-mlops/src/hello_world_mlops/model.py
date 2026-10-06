"""Model artifact loading and feature validation."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib

FEATURE_COUNT = 4
DEFAULT_MODEL_PATH = Path("artifacts/model.joblib")


class ModelUnavailableError(RuntimeError):
    """Raised when a usable trained model artifact cannot be loaded."""


def model_path() -> Path:
    return Path(os.environ.get("MODEL_PATH", DEFAULT_MODEL_PATH))


def validate_features(values: list[float]) -> list[float]:
    if len(values) != FEATURE_COUNT:
        raise ValueError(f"Expected {FEATURE_COUNT} numeric features.")
    try:
        return [float(value) for value in values]
    except (TypeError, ValueError) as error:
        raise ValueError("Features must be numeric.") from error


@lru_cache
def load_model(path: Path | None = None):
    artifact_path = path or model_path()
    try:
        model = joblib.load(artifact_path)
    except (FileNotFoundError, OSError, ValueError, EOFError) as error:
        raise ModelUnavailableError("Model artifact could not be loaded.") from error

    if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
        raise ModelUnavailableError("Model artifact could not be loaded.")
    return model


def predict(values: list[float], path: Path | None = None) -> tuple[int, float]:
    features = validate_features(values)
    model = load_model(path)
    try:
        prediction = int(model.predict([features])[0])
        probability = float(max(model.predict_proba([features])[0]))
    except (AttributeError, TypeError, ValueError, IndexError) as error:
        raise ModelUnavailableError("Model prediction is unavailable.") from error
    return prediction, probability