"""Validate data and build the reusable feature transformation pipeline."""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from employee_attrition.data import FEATURE_COLUMNS, TARGET_COLUMN

NUMERIC_FEATURES = ["age", "monthly_income", "years_at_company", "job_level"]
CATEGORICAL_FEATURES = ["overtime"]


def split_features_and_target(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Validate the local dataset and return model features and labels."""
    expected_columns = {*FEATURE_COLUMNS, TARGET_COLUMN}
    missing_columns = expected_columns.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}.")

    return data[FEATURE_COLUMNS], data[TARGET_COLUMN]


def build_preprocessor() -> ColumnTransformer:
    """Build transformations shared by training and later inference milestones."""
    return ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
        ]
    )