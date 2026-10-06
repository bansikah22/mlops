"""Run a single Iris prediction from the command line."""

from __future__ import annotations

import argparse
import json

from hello_world_mlops.model import ModelUnavailableError, predict


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict an Iris class.")
    parser.add_argument("--input", required=True, help="JSON array of four numeric features")
    arguments = parser.parse_args()
    try:
        values = json.loads(arguments.input)
        prediction, probability = predict(values)
    except (json.JSONDecodeError, ValueError, ModelUnavailableError) as error:
        parser.error(str(error))
    print(json.dumps({"prediction": prediction, "probability": probability}))


if __name__ == "__main__":
    main()