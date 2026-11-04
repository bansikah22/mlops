# Day 030: End-to-End MLflow: Register, Serve, and Monitor the Champion

## Question

The xFusionCorp Industries MLOps team requires the promotion of the `fraud-detection-v2` candidate from the tracking server to live inference, which includes comprehensive end-to-end monitoring. The supporting infrastructure, encompassing PostgreSQL, SeaweedFS, MLflow tracking server, and three candidate runs, has already been established. Your objective is to complete the remaining lifecycle tasks: model promotion, serving, and health monitoring.

1. The infrastructure is fully up: PostgreSQL container `mlflow-db` on port `5432`, SeaweedFS on ports `8333` (S3 API) and `8888` (Filer UI), MLflow tracking server on port `5000` with the PostgreSQL backend and the `mlflow-artifacts` S3 bucket. The `fraud-detection-v2` experiment contains three candidate runs (`baseline`, `improved`, `regression`) with logged `f1_score` metrics. The **MLflow UI** and **SeaweedFS Filer** buttons at the top of the lab can be opened to view each web UI.
2. The complete end state requires the following.

- A registered model named **`fraud-detector-v2`** exists in the MLflow Model Registry.
- A **`champion`** alias on that model points at the version sourced from the `fraud-detection-v2` run with the **highest** `f1_score`.
- An `mlflow models serve` process listens on port `5001`, serving the champion version (`--env-manager=local` is the supported choice for the lab). Export `MLFLOW_TRACKING_URI=http://localhost:5000` in the serving shell so the `models:/` URI can be resolved against the tracking server. The tracking server proxies the model download from SeaweedFS itself, so no S3 credentials are needed in the serving shell.
- The served endpoint returns `200` on `GET /health`.
- A shell script at `/root/code/monitor.sh` exists, is executable, probes the served model's `/health` endpoint once, and exits with status `0` when the endpoint is healthy.
3. The top run can be identified either through the **MLflow UI** Compare view or with a one-off `MlflowClient.search_runs()` call—whichever is preferable. The registration and alias assignment are likewise available from the UI (Models tab) or the SDK.

> `mlflow models serve` is long-running; start it in the background, and ensure that the new process is listening on port `5001` before writing the monitoring script.

## Concepts

This task follows one candidate from a tracking run into the Model Registry,
assigns the movable `champion` alias, and serves the alias rather than a
hard-coded version. The tracking server uses PostgreSQL for metadata and
SeaweedFS for artifacts. When the serving process resolves the registry URI,
the tracking server proxies the model download from SeaweedFS, so the serving
shell needs the tracking URI but not the SeaweedFS credentials. The monitor is
a one-shot health probe: exit status `0` signals a healthy endpoint; non-zero
signals failure.

## Follow the Steps

Run commands on **controlplane**. PostgreSQL, SeaweedFS, and the MLflow
tracking server are pre-started; do not launch duplicate instances.

### 1. Confirm the services and candidates

```bash
docker exec mlflow-db pg_isready -U mlflow -d mlflow
curl --fail http://localhost:8333/status
curl --fail http://localhost:5000/health
```

In **MLflow UI**, switch to **Model training** if needed, then open
**Experiments** → `fraud-detection-v2`. The `baseline`, `improved`, and
`regression` runs should be present. The reference candidates rank `improved`
highest with F1 `0.92`; verify the actual ranking in your lab before registering.

[<img src="day30mlopsimage1.png" alt="Controlplane checks showing PostgreSQL accepting connections and successful HTTP responses from SeaweedFS and MLflow." width="900">](day30mlopsimage1.png)

[<img src="day30mlopsimage2.png" alt="MLflow fraud-detection-v2 experiment listing the baseline, improved, and regression candidate runs." width="900">](day30mlopsimage2.png)

### 2. Identify the highest-F1 run

Select the three runs and use **Compare** to inspect `f1_score`, or run this
read-only query on controlplane:

```bash
python3 -c "
import mlflow
mlflow.set_tracking_uri('http://localhost:5000')
experiment = mlflow.get_experiment_by_name('fraud-detection-v2')
runs = mlflow.search_runs(
    [experiment.experiment_id],
    order_by=['metrics.f1_score DESC'],
)
print(runs[['run_id', 'tags.mlflow.runName', 'metrics.f1_score']].head())
"
```

Use the run with the highest `metrics.f1_score` (the reference run is
`improved`, F1 `0.92`). Do not assume the run name alone identifies the winner.

[<img src="day30mlopsimage3.png" alt="Sorted MLflow search results showing the top candidate at F1 0.92, followed by scores 0.80 and 0.75." width="900">](day30mlopsimage3.png)

### 3. Register the winner and assign `champion`

Register the winning run's logged model as `fraud-detector-v2` and assign the
alias to the version MLflow creates. One way is to use the SDK:

```bash
python3 -c "
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri('http://localhost:5000')
client = MlflowClient()
experiment = client.get_experiment_by_name('fraud-detection-v2')
runs = mlflow.search_runs(
    [experiment.experiment_id],
    order_by=['metrics.f1_score DESC'],
)
best_run_id = runs.iloc[0]['run_id']
registered = mlflow.register_model(
    f'runs:/{best_run_id}/model',
    'fraud-detector-v2',
)
client.set_registered_model_alias(
    'fraud-detector-v2', 'champion', registered.version
)
print(f'registered version {registered.version} as champion from {best_run_id}')
"
```

Alternatively, open the winner's **Models** tab entry, select **Register
model**, create `fraud-detector-v2`, then open **Model registry** and assign
`champion` to that version. Verify the source run is the top-F1 candidate.

In this MLflow 3 environment, registration may warn that the run has no
artifacts at the legacy `model` path, then register from its logged-model URI
instead. The screenshot below shows that warning followed by successful
creation of version 1 and assignment of `champion`.

[<img src="day30mlopsimage4.png" alt="MLflow registration output showing fraud-detector-v2 version 1 successfully assigned the champion alias after resolving the logged-model URI." width="900">](day30mlopsimage4.png)

### 4. Serve the champion on port 5001

In a controlplane terminal, export the tracking URI and start the server in the
background:

```bash
export MLFLOW_TRACKING_URI=http://localhost:5000

nohup mlflow models serve \
  -m "models:/fraud-detector-v2@champion" \
  --host 0.0.0.0 --port 5001 \
  --env-manager=local \
  > /tmp/fraud-detector-v2-serve.log 2>&1 < /dev/null &
```

No S3 credentials are required in this shell. Wait for the process to bind
port `5001` before continuing; inspect `/tmp/fraud-detector-v2-serve.log` if
the endpoint does not become healthy.

```bash
curl --fail --retry 30 --retry-connrefused --retry-delay 1 \
  --retry-max-time 60 --max-time 5 http://localhost:5001/health
```

### 5. Confirm the inference endpoint

```bash
curl --fail -sS -o /dev/null -w 'health=%{http_code}\n' \
  http://localhost:5001/health
curl --fail -sS -X POST http://localhost:5001/invocations \
  -H 'Content-Type: application/json' \
  -d '{"dataframe_split":{"columns":["a","b"],"data":[[0.1,0.5],[0.7,0.2]]}}'
```

The health request should report `health=200`; the invocation should return
JSON with predictions. Keep the serving process running.

[<img src="day30mlopsimage5.png" alt="Served model returning health 200 and predictions from a POST request to the invocations endpoint." width="900">](day30mlopsimage5.png)

### 6. Create the one-shot monitor

Create `/root/code/monitor.sh` in the lab editor with:

```bash
#!/usr/bin/env bash
set -u
if curl -sf -o /dev/null http://localhost:5001/health; then
  echo "healthy"
  exit 0
fi
echo "unhealthy"
exit 1
```

Save it and make it executable:

```bash
chmod +x /root/code/monitor.sh
```

The script sends one health request. `curl -sf` returns success only when the
endpoint responds without an HTTP error, and the script maps that result to an
appropriate exit code.

### 7. Verify the monitor and registry

```bash
/root/code/monitor.sh
echo "exit=$?"
```

With the serving process healthy, expect `healthy` and `exit=0`. In **MLflow
UI** → **Model registry** → `fraud-detector-v2`, confirm the `champion` alias
points to the highest-F1 candidate's version. In **SeaweedFS Filer**, confirm
the candidate's model artifacts remain under `/buckets/mlflow-artifacts/`.

[<img src="day30mlopsimage6.png" alt="Executable monitor.sh printing healthy and exit=0 after probing the served model endpoint." width="900">](day30mlopsimage6.png)

Click the lab's **Verify** button after the serving endpoint and monitor checks
pass. Leave the inference process running.

## Validation Evidence

The screenshots show all three candidates and their F1 ranking, registration
of the top run as `fraud-detector-v2` version 1 with the `champion` alias,
`health=200` and a successful invocation response, and `monitor.sh` exiting
`0`. The user confirmed the lab verification passed. Day 30 is completed.

## References

- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [Deploy an MLflow model locally](https://mlflow.org/docs/latest/deployment/deploy-model-locally.html)
- [MLflow CLI](https://mlflow.org/docs/latest/cli.html)