# Hello-World MLOps

An educational, end-to-end MLOps project based on the Iris classification
dataset. It demonstrates the smallest useful delivery loop: train a model,
persist model and metric artifacts, predict through a CLI or HTTP API, package
the service in Docker, and test it in CI.

## Architecture

```mermaid
flowchart LR
    Iris[scikit-learn Iris dataset] --> Train[Training module]
    Train --> Model[artifacts/model.joblib]
    Train --> Metrics[artifacts/metrics.json]
    Model --> CLI[CLI prediction]
    Model --> API[Flask /predict API]
    API --> Container[Docker container]
    Tests[pytest] --> CI[GitHub Actions]
    CI --> Train
```

The training step uses a deterministic split and random seed, so repeated runs
produce a comparable model. The API and CLI load the same serialized model
artifact; neither can make predictions until training has produced it.

## Main Libraries

| Library | How this project uses it | Why it matters |
| --- | --- | --- |
| `scikit-learn` | Loads Iris, splits data, trains `RandomForestClassifier`, and calculates accuracy. | Provides the dataset and conventional ML training/evaluation utilities. |
| `joblib` | Serializes the trained estimator to `artifacts/model.joblib` and reloads it for inference. | Separates model training from serving while retaining the fitted model. |
| `Flask` | Serves `GET /health` and `POST /predict`. | Exposes the model through a minimal HTTP contract. |
| `pytest` | Exercises training, artifact loading, API health, successful prediction, and invalid feature input. | Protects the training-to-serving contract from regressions. |
| Docker | Packages the application and a freshly trained artifact into a non-root runtime image. | Makes the service portable across environments. |
| GitHub Actions | Installs the project and runs tests on each push and pull request. | Makes test validation repeatable before changes merge. |

## Project Flow

1. `train.py` loads the built-in Iris dataset and makes a stratified train/test split.
2. A `RandomForestClassifier` learns from the training data.
3. Training writes `model.joblib` and `metrics.json` into `artifacts/`.
4. `cli.py` accepts four numerical features and returns one class prediction.
5. `api.py` exposes the same inference path as JSON over HTTP.
6. Docker creates the artifact at image build time; CI verifies the code path with `pytest`.

## Local Setup And Test

```bash
cd projects/hello-world-mlops
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m pytest
```

## Train And Predict

```bash
.venv/bin/python -m hello_world_mlops.train
.venv/bin/python -m hello_world_mlops.cli --input '[5.1, 3.5, 1.4, 0.2]'
```

Training creates untracked artifacts:

```text
artifacts/model.joblib
artifacts/metrics.json
```

## Run The API

Train once, then start the service:

```bash
.venv/bin/flask --app hello_world_mlops.api:app run --host 0.0.0.0 --port 8000
```

In a second terminal:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

## Docker

The Docker build trains the model inside the image so the container starts with
a compatible artifact:

```bash
docker build -t hello-world-mlops .
docker run --rm -p 8000:8000 hello-world-mlops
```

Use the same `curl` commands above to call the container. The runtime container
uses a non-root `app` user and the model location can be overridden with
`MODEL_PATH`.

## API Contract

`GET /health` returns `{"status":"ok"}` when the model artifact is loadable.

`POST /predict` accepts exactly four numerical Iris features:

```json
{"features": [5.1, 3.5, 1.4, 0.2]}
```

It returns a class index and the model's highest class probability. Invalid
input returns `400`; a missing, corrupt, or incompatible model returns `503`.

## Scope

This is a learning project, not a production-grade classifier or a scientific
decision tool. It intentionally uses a small built-in dataset to focus on the
MLOps delivery lifecycle.