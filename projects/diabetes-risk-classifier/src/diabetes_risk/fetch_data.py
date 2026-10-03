"""Retrieve and normalize the baseline OpenML diabetes dataset."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from sklearn.datasets import fetch_openml

from diabetes_risk.schema import normalize_openml_diabetes

OPENML_DATA_ID = 37
OPENML_URL = "https://www.openml.org/d/37"


def fetch(output_dir: Path) -> tuple[Path, Path]:
    """Fetch OpenML dataset 37 and save its normalized CSV plus provenance."""
    try:
        dataset = fetch_openml(data_id=OPENML_DATA_ID, as_frame=True)
    except Exception as error:
        raise RuntimeError(
            f"Failed to fetch OpenML dataset {OPENML_DATA_ID} from {OPENML_URL}."
        ) from error
    dataframe = normalize_openml_diabetes(dataset.data, dataset.target)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "openml-37-diabetes.csv"
    manifest_path = output_dir / "openml-37-manifest.json"
    dataframe.to_csv(csv_path, index=False)
    manifest = {
        "source": "OpenML",
        "data_id": OPENML_DATA_ID,
        "url": OPENML_URL,
        "dataset_name": dataset.details.get("name"),
        "dataset_version": dataset.details.get("version"),
        "retrieved_at": datetime.now(UTC).isoformat(),
        "output_path": str(csv_path),
        "rows": len(dataframe),
        "columns": dataframe.columns.tolist(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    return csv_path, manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch OpenML diabetes dataset 37")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/raw"),
        help="Directory for the normalized CSV and retrieval manifest",
    )
    arguments = parser.parse_args()
    csv_path, manifest_path = fetch(arguments.output_dir)
    print(f"Wrote {csv_path} and {manifest_path}")


if __name__ == "__main__":
    main()