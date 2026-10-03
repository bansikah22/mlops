"""Data contracts shared by training and inference."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

FEATURE_COLUMNS = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]
TARGET_COLUMN = "Outcome"
REQUIRED_COLUMNS = [*FEATURE_COLUMNS, TARGET_COLUMN]

OPENML_FEATURE_COLUMNS = {
    "preg": "Pregnancies",
    "plas": "Glucose",
    "pres": "BloodPressure",
    "skin": "SkinThickness",
    "insu": "Insulin",
    "mass": "BMI",
    "pedi": "DiabetesPedigreeFunction",
    "age": "Age",
}
OPENML_TARGET_VALUES = {"tested_negative": 0, "tested_positive": 1}


def validate_training_data(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize a CSV using the project's explicit data contract."""
    missing = set(REQUIRED_COLUMNS) - set(dataframe.columns)
    unexpected = set(dataframe.columns) - set(REQUIRED_COLUMNS)
    if missing or unexpected:
        raise ValueError(
            f"Expected columns {REQUIRED_COLUMNS}; missing={sorted(missing)}, "
            f"unexpected={sorted(unexpected)}"
        )

    validated = dataframe.loc[:, REQUIRED_COLUMNS].copy()
    for column in REQUIRED_COLUMNS:
        validated[column] = pd.to_numeric(validated[column], errors="coerce")

    if validated.isna().any().any():
        invalid_columns = validated.columns[validated.isna().any()].tolist()
        raise ValueError(f"Data contains missing or non-numeric values: {invalid_columns}")

    outcomes = set(validated[TARGET_COLUMN].unique())
    if not outcomes.issubset({0, 1}) or len(outcomes) < 2:
        raise ValueError("Outcome must contain both binary classes 0 and 1")
    return validated


def feature_record(values: Iterable[float]) -> pd.DataFrame:
    """Create a one-row feature frame in the training feature order."""
    return pd.DataFrame([list(values)], columns=FEATURE_COLUMNS)


def normalize_openml_diabetes(
    features: pd.DataFrame, target: pd.Series
) -> pd.DataFrame:
    """Convert OpenML dataset 37 fields to this project's training contract."""
    missing = set(OPENML_FEATURE_COLUMNS) - set(features.columns)
    if missing:
        raise ValueError(f"OpenML dataset is missing expected features: {sorted(missing)}")

    normalized = features.loc[:, list(OPENML_FEATURE_COLUMNS)].rename(
        columns=OPENML_FEATURE_COLUMNS
    )
    mapped_target = target.map(OPENML_TARGET_VALUES)
    if mapped_target.isna().any():
        unexpected_values = target[mapped_target.isna()].unique().tolist()
        raise ValueError(
            f"Unexpected OpenML target values: {unexpected_values}; "
            f"expected {list(OPENML_TARGET_VALUES)}"
        )
    normalized[TARGET_COLUMN] = mapped_target
    return validate_training_data(normalized)