"""Command-line prediction interface for the employee attrition model."""

from __future__ import annotations

import argparse
import json
from typing import Sequence

from employee_attrition.model import ModelUnavailableError, predict


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one prediction from a JSON employee record."""
    parser = argparse.ArgumentParser(description="Predict employee attrition.")
    parser.add_argument("--features", required=True, help="JSON object with employee features.")
    args = parser.parse_args(arguments)
    try:
        features = json.loads(args.features)
        if not isinstance(features, dict):
            raise ValueError("Features must be a JSON object.")
        prediction, probability = predict(features)
    except (json.JSONDecodeError, ModelUnavailableError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps({"prediction": prediction, "probability": probability}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())