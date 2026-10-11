"""Load the persisted model and provide a single prediction contract."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from employee_attrition.data import FEATURE_COLUMNS

DEFAULT_MODEL_PATH = Path("artifacts/attrition_model.joblib")


class ModelUnavailableError(RuntimeError):
    """Raised when a configured model artifact cannot serve predictions."""


def model_path() -> Path:
    """Return the artifact path, allowing deployment configuration by environment."""
    return Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH)))


@lru_cache
def load_model(path: Path) -> Any:
    """Load and cache a model artifact for repeat predictions in one process."""
    if not path.is_file():
        raise ModelUnavailableError("Model artifact is unavailable.")
    try:
        return joblib.load(path)
    except Exception as error:
        raise ModelUnavailableError("Model artifact could not be loaded.") from error


def predict(features: dict[str, int | float | str]) -> tuple[int, float]:
    """Predict attrition label and probability for one named employee record."""
    missing_columns = set(FEATURE_COLUMNS).difference(features)
    unexpected_columns = set(features).difference(FEATURE_COLUMNS)
    if missing_columns or unexpected_columns:
        problems = []
        if missing_columns:
            problems.append(f"missing: {', '.join(sorted(missing_columns))}")
        if unexpected_columns:
            problems.append(f"unexpected: {', '.join(sorted(unexpected_columns))}")
        raise ValueError("Invalid feature columns; " + "; ".join(problems) + ".")

    model = load_model(model_path())
    record = pd.DataFrame([features], columns=FEATURE_COLUMNS)
    try:
        label = int(model.predict(record)[0])
        probability = float(model.predict_proba(record)[0, 1])
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        raise ModelUnavailableError("Model prediction is unavailable.") from error
    return label, round(probability, 4)