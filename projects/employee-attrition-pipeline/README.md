# Employee Attrition Pipeline

An original MLOps learning project that predicts whether an employee is likely
to leave, using a small deterministic dataset so the complete workflow can run
offline. It follows the local-development progression of the referenced
`mlops-for-devops` project while using independently written code and docs.

## Goal

Milestone 1 makes the local model lifecycle visible: validate records, prepare
features, train a model, evaluate it, and save artifacts that a later service
will load. It is a learning baseline, not a production HR decision system.

## Architecture

```mermaid
flowchart LR
    A[Employee records] --> B[data.py]
    B --> C[prepare.py]
    C --> D[scikit-learn Pipeline]
    D --> E[Random Forest classifier]
    E --> F[metrics.json]
    E --> G[attrition_model.joblib]
   G --> I[FastAPI service]
   I --> J[Docker image]
    H[pytest] --> B
    H --> C
    H --> D
```

## Project Flow

1. `data.py` supplies local records with employee attributes and the attrition
   label. The deterministic sample avoids network availability hiding pipeline
   behavior.
2. `prepare.py` checks the feature contract, scales numeric features, and
   one-hot encodes overtime. The fitted transformations are stored with the
   classifier so training and later prediction use the same representation.
3. `train.py` uses a reproducible stratified split and a seeded Random Forest,
   evaluates accuracy, precision, and recall, and writes artifacts.
4. `model.py` is the shared inference boundary. It loads the artifact once per
   process, enforces the named-feature contract, and turns one record into a
   one-row DataFrame for the saved pipeline.
5. `cli.py` and `api.py` use that same inference boundary, preventing command
   line and HTTP behavior from drifting apart.
6. `tests/` verifies the schema contract, failure behavior, model artifact, and
   API contract.

## Libraries

| Library | How it is used |
| --- | --- |
| `pandas` | Represents and validates labeled employee records. |
| `scikit-learn` | Preprocessing, train/test split, Random Forest model, metrics, and reusable pipeline. |
| `joblib` | Persists and reloads the trained pipeline. |
| `FastAPI` | Provides documented HTTP health and prediction endpoints. |
| `uvicorn` | Runs the FastAPI application locally and later in a container. |
| `pytest` | Verifies the data contract and generated model artifacts. |
| `Docker` | Builds a reproducible API image with its own model artifact and an unprivileged runtime user. |
| `Kubernetes` | Keeps desired API replicas running, checks their health, and exposes them behind one stable Service address. |
| `kind` | Provides a local Kubernetes cluster for validating the deployment workflow. |

## Prerequisites

- Python 3.12 or later

## Run

```bash
cd projects/employee-attrition-pipeline
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m employee_attrition.train
```

Training writes `artifacts/attrition_model.joblib` and `artifacts/metrics.json`.

## Predict

Train first, then provide the five named features as JSON to the CLI:

```bash
python -m employee_attrition.cli --features '{"age":25,"monthly_income":3200,"years_at_company":1,"overtime":"Yes","job_level":1}'
```

Start the HTTP service with the same saved artifact:

```bash
uvicorn employee_attrition.api:app --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/predict \
   -H 'content-type: application/json' \
   -d '{"age":25,"monthly_income":3200,"years_at_company":1,"overtime":"Yes","job_level":1}'
```

`GET /health` returns `503` when the artifact is absent. `POST /predict`
validates fields and returns the label, probability, and an educational-use
notice. A prediction does not support an employment decision.

## Container Delivery

The `Dockerfile` starts from `python:3.12-slim`, installs the project, and runs
the deterministic training command during the image build. This makes the image
self-contained without copying a local `artifacts/` directory into the build
context. The service runs as the dedicated `app` user rather than root.

Build and run it:

```bash
docker build --tag employee-attrition-pipeline:local .
docker run --rm --publish 8000:8000 employee-attrition-pipeline:local
```

Use the health and prediction `curl` commands above against port `8000`. The
image also includes a Docker health check that calls its local `/health`
endpoint.

Run the repeatable container smoke test from the project directory:

```bash
sh scripts/smoke-test.sh
```

The script builds a temporary image, starts it on host port `18000`, verifies
both endpoints, and removes the temporary container even when a check fails.

## CI Quality Gate

The project-scoped GitHub Actions workflow in
`.github/workflows/employee-attrition-pipeline.yml` runs on pull requests and
pushes that change this project. It has two sequential checks:

1. **Python contract tests** install the project on Python 3.12 and run
   `pytest`, covering data, model, CLI, and API behavior.
2. **Container smoke test** reuses `scripts/smoke-test.sh` on an Ubuntu runner
   to build the Docker image and verify its live health and prediction
   endpoints.

Reusing the script matters: a pull request is checked using the same container
behavior that developers run before they open it. The workflow has read-only
repository permissions and does not publish an image or expose credentials.

## Kubernetes Serving

**Model serving** is the runtime phase after training: a client sends feature
values to a stable prediction endpoint, the service loads the already-trained
model artifact, applies the saved preprocessing pipeline, and returns a
prediction. Training creates a versioned artifact; serving makes that artifact
available for low-latency, repeatable inference. They are separate concerns so
the API does not retrain the model on every request.

This project packages the deterministic artifact into the Docker image. In a
production system, the image would normally identify a model version in a
registry or artifact store rather than train while building. This learning
approach keeps the deployment self-contained and offline-capable.

```mermaid
flowchart LR
      A[Prediction client] --> B[ClusterIP Service]
      B --> C[FastAPI pod 1]
      B --> D[FastAPI pod 2]
      C --> E[Saved sklearn pipeline]
      D --> E
      F[Readiness and liveness probes] --> C
      F --> D
```

The manifests in [k8s](k8s) define the runtime contract:

- The `Deployment` declares two identical API Pods. Kubernetes recreates a Pod
   that fails its liveness check and sends requests only to Pods that pass the
   readiness check.
- The `Service` gives the Pods one stable internal DNS name and spreads traffic
   across ready replicas. A client does not need to track individual Pod IPs.
- The `ConfigMap` supplies `MODEL_PATH` outside the image configuration.
- The Pods run as the image's explicit non-root UID/GID (`100`/`101`), disable
   privilege escalation, drop Linux capabilities, use a read-only root
   filesystem, and do not receive a service-account token because this API does
   not call the Kubernetes API.
- Resource requests help the scheduler reserve capacity; limits prevent one
   replica from consuming unbounded CPU or memory.

### Run Locally with kind

The manifest uses `imagePullPolicy: Never` because a local kind node cannot
pull a developer's Docker image. The smoke script builds the image and imports
it into the active kind cluster before applying Kubernetes resources.

```bash
cd projects/employee-attrition-pipeline
sh scripts/kind-smoke-test.sh
```

The active context must be a kind context such as `kind-my-cluster`. The script
waits for the rollout, displays the Service endpoint slice, opens a temporary
local port-forward on `18001`, waits for it to accept connections, verifies
`GET /health`, sends a prediction to the Service, and removes the port-forward.
The namespace remains available for inspection:

```bash
kubectl get all --namespace employee-attrition
kubectl get pods --namespace employee-attrition
kubectl logs deployment/employee-attrition-api --namespace employee-attrition
```

Remove only the learning deployment when the kind cluster is shared with other
workloads:

```bash
kubectl delete -k k8s
```

When the cluster was created solely for this learning project, remove the
entire local cluster after the session instead:

```bash
kind delete cluster --name <cluster-name>
```

## Validate

```bash
pytest
cat artifacts/metrics.json
```

The tests verify that required features are present, incomplete data is
rejected, and the saved model can predict from a valid feature row.

## Roadmap

The detailed milestone sequence is in [PROJECT_PLAN.md](PROJECT_PLAN.md).
The next milestone adds Kubernetes manifests and operational serving checks.

## Cleanup

```bash
rm -rf .venv artifacts .pytest_cache src/employee_attrition.egg-info
find . -type d -name '__pycache__' -prune -exec rm -rf {} +
```