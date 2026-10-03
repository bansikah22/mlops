# Diabetes Risk Classifier

An educational end-to-end MLOps project that trains and serves a binary
classifier on the Pima Indians Diabetes dataset schema. It predicts a model
score for the `Outcome` field from eight clinical measurements.

> This project is for MLOps learning only. It is not medical software, does not
> provide a diagnosis, and must not be used to make clinical decisions.

## MLOps Flow

```mermaid
flowchart LR
  dataset[CSV input] --> validation[Schema validation]
  validation --> split[Train/test split]
  split --> training[Model training]
  training --> evaluation[Evaluation and artifact metadata]
  evaluation --> service[FastAPI prediction service]
  service --> container[Docker image]
```

The project deliberately keeps data out of Git. The training run records its
data path, feature contract, metrics, model version, and library versions beside
the serialized model so results can be inspected and reproduced.

## Repository Layout

```text
src/diabetes_risk/   Training, validation, artifact, and API code
tests/               Fast, offline unit and API tests
docs/                Data contract, model card, and operating runbook
artifacts/           Local training output (ignored by Git)
```

## Prerequisites

- Python 3.12 or newer for local development
- Docker Desktop for containerized serving
- A CSV conforming to [the data contract](docs/data-contract.md)

## Quick Start

Create an isolated environment, install the project, then place a CSV at a
local path outside source control. To retrieve the baseline dataset, run the
OpenML fetch command first:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev]'
python -m diabetes_risk.fetch_data
python -m diabetes_risk.train --input data/raw/openml-37-diabetes.csv
pytest
uvicorn diabetes_risk.api:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs` to use the generated API documentation. See
[the runbook](docs/runbook.md) for validation, Docker commands, and cleanup.

## API Example

```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "pregnancies": 6,
    "glucose": 148,
    "blood_pressure": 72,
    "skin_thickness": 35,
    "insulin": 0,
    "bmi": 33.6,
    "diabetes_pedigree_function": 0.627,
    "age": 50
  }'
```

The response contains a class prediction and score. Treat both as an educational
model output, not medical advice.

## Documentation

- [Data contract](docs/data-contract.md)
- [Model card](docs/model-card.md)
- [Operating runbook](docs/runbook.md)

## Next MLOps Iterations

The local artifact store is intentional for the first version. A later exercise
can replace it with remote experiment tracking and model registry, add CI, and
introduce monitoring after a deployment target has been selected.