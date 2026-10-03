# Operating Runbook

## Local Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev]'
pytest
```

## Train and Inspect

```bash
python -m diabetes_risk.fetch_data
python -m diabetes_risk.train --input data/raw/openml-37-diabetes.csv
cat artifacts/latest/metadata.json
```

Review `data/raw/openml-37-manifest.json`, the schema validation result, and
metrics before serving the model. A successful command creates `model.joblib`
and `metadata.json`.

## Serve Locally

```bash
uvicorn diabetes_risk.api:app --host 0.0.0.0 --port 8000
curl http://localhost:8000/health
```

The health endpoint returns `503` until a model artifact exists.

## Docker

Train before building the image so the local `artifacts/` directory contains a
model, then run:

```bash
docker compose up --build
curl http://localhost:8000/health
docker compose down
```

The service runs as a non-root user and mounts artifacts read-only when Compose
is used. Do not expose this educational example to clinical users.

## Cleanup

```bash
rm -rf artifacts .venv
docker compose down --rmi local
```

Delete any locally downloaded data separately according to its source terms.