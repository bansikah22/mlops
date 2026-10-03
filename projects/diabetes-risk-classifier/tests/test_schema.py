import pandas as pd
import pytest

from diabetes_risk.schema import (
    REQUIRED_COLUMNS,
    normalize_openml_diabetes,
    validate_training_data,
)


def test_validate_training_data_accepts_binary_numeric_data() -> None:
    dataframe = pd.DataFrame(
        [
            [1, 85, 66, 29, 0, 26.6, 0.351, 31, 0],
            [6, 148, 72, 35, 0, 33.6, 0.627, 50, 1],
        ],
        columns=REQUIRED_COLUMNS,
    )

    result = validate_training_data(dataframe)

    assert result.equals(dataframe)


def test_validate_training_data_rejects_unexpected_columns() -> None:
    dataframe = pd.DataFrame([[0] * 10], columns=[*REQUIRED_COLUMNS, "extra"])

    with pytest.raises(ValueError, match="unexpected"):
        validate_training_data(dataframe)


def test_normalize_openml_diabetes_maps_source_fields_and_target() -> None:
    features = pd.DataFrame(
        [
            [6, 148, 72, 35, 0, 33.6, 0.627, 50],
            [1, 85, 66, 29, 0, 26.6, 0.351, 31],
        ],
        columns=["preg", "plas", "pres", "skin", "insu", "mass", "pedi", "age"],
    )
    target = pd.Series(["tested_positive", "tested_negative"])

    result = normalize_openml_diabetes(features, target)

    assert result.columns.tolist() == REQUIRED_COLUMNS
    assert result.iloc[0]["Outcome"] == 1


def test_normalize_openml_diabetes_rejects_unknown_target_values() -> None:
    features = pd.DataFrame(
        [[6, 148, 72, 35, 0, 33.6, 0.627, 50]],
        columns=["preg", "plas", "pres", "skin", "insu", "mass", "pedi", "age"],
    )

    with pytest.raises(ValueError, match="Unexpected OpenML target values"):
        normalize_openml_diabetes(features, pd.Series(["unknown"]))