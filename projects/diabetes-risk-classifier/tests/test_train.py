import json

import pandas as pd
import pytest

from diabetes_risk.schema import REQUIRED_COLUMNS
from diabetes_risk.train import train


def test_train_writes_a_model_and_metrics(tmp_path) -> None:
    rows = []
    for index in range(20):
        rows.append(
            [
                index % 8,
                80 + index * 5,
                60 + index,
                20 + index,
                index * 3,
                20 + index / 2,
                0.2 + index / 100,
                21 + index,
                index % 2,
            ]
        )
    input_path = tmp_path / "input.csv"
    output_dir = tmp_path / "artifacts"
    pd.DataFrame(rows, columns=REQUIRED_COLUMNS).to_csv(input_path, index=False)

    metadata = train(input_path, output_dir)

    assert (output_dir / "model.joblib").is_file()
    assert json.loads((output_dir / "metadata.json").read_text()) == metadata
    assert set(metadata["metrics"]) == {"accuracy", "precision", "recall", "roc_auc"}


def test_train_reports_a_missing_input_file(tmp_path) -> None:
    input_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError, match="Training data file not found"):
        train(input_path, tmp_path / "artifacts")