# Day 029: Fix MLflow's Remote Artifact-Store Wiring (PostgreSQL + SeaweedFS)

## Question

The xFusionCorp Industries ML platform team has successfully deployed a shared MLflow instance that employs a production-grade tracking store, specifically PostgreSQL, and a production-grade artifact store, SeaweedFS (which is S3-compatible). While the MLflow server is operational and correctly writing metadata to PostgreSQL, a team member has noticed that artifacts are not being stored in the `mlflow-artifacts` bucket within SeaweedFS. This suggests that the connection between MLflow and SeaweedFS is not properly configured.

Your task is to diagnose the issue in the MLflow server's startup configuration, rectify it, and re-run the pre-staged smoke test to ensure that one round trip successfully stores metadata in PostgreSQL **and** the model artifact in SeaweedFS.

1. The pre-staged state:

- **PostgreSQL** container `mlflow-db` is running on port `5432` (database `mlflow`, credentials `mlflow` / `mlflow123`).
- **SeaweedFS** is running on port `8333` (S3 API) / `8888` (Filer UI), credentials `weedadmin` / `weedadmin123`, with a pre-created bucket `mlflow-artifacts`.
- **MLflow tracking server** is running on port `5000` and was launched by `/root/code/start-mlflow.sh`. Its log is at `/tmp/mlflow.log`.
- Reference scripts: `/root/code/start-mlflow.sh` (the MLflow startup command), `/root/code/restart-mlflow.sh` (kills the running server and re-launches via `start-mlflow.sh`), and `/root/code/log_test_run.py` (the smoke-test that exercises one full round trip).
2. As pre-staged, the smoke-test in `log_test_run.py` only half-succeeds: the MLflow run appears in the **MLflow UI** (the metadata write to PostgreSQL succeeds), but the model artefact upload step raises an error and the **SeaweedFS Filer** shows `/buckets/mlflow-artifacts/` still empty. Run `python3 /root/code/log_test_run.py` to observe the artefact-upload error directly, and inspect the server log at `/tmp/mlflow.log`. Once the startup configuration in `/root/code/start-mlflow.sh` is corrected, `restart-mlflow.sh` re-launches the server.
3. The end state must include:

- The `test-remote` experiment exists on the MLflow server with at least one **successful** run, visible in the **MLflow UI**.
- The `mlflow-artifacts` bucket on SeaweedFS holds the run's model artefacts (`MLmodel` plus the serialized model file), visible in the **SeaweedFS Filer** under `/buckets/mlflow-artifacts/`.
- The PostgreSQL `mlflow` database holds the MLflow schema (the run's metadata).

> PostgreSQL listens on port `5432` with a binary protocol — it is not reachable from a web browser. Use `docker exec mlflow-db psql -U mlflow -d mlflow` for manual inspection if needed.

## Concepts

The backend store holds experiment/run metadata in PostgreSQL; the artifact
store holds model files in SeaweedFS. With proxied artifacts, MLflow's server
uses boto3 (the AWS Python SDK) to upload files to its S3 destination. Credentials
alone do not select an S3-compatible endpoint: without
`MLFLOW_S3_ENDPOINT_URL`, uploads target AWS rather than the lab's SeaweedFS.
That explains why metadata succeeds while artifact storage fails.

## Follow the Steps

Run commands on **controlplane**. Use only the supplied lab credentials; do
not reuse these example credentials in a production deployment.

### 1. Check the backing services

```bash
export AWS_PAGER=""
docker exec mlflow-db pg_isready -U mlflow -d mlflow
curl --fail http://localhost:5000/health
AWS_ACCESS_KEY_ID=weedadmin AWS_SECRET_ACCESS_KEY=weedadmin123 \
  aws --endpoint-url=http://localhost:8333 s3api list-buckets \
  --query 'Buckets[].Name' --output text
```

Expect PostgreSQL to accept connections, MLflow to answer successfully, and
`mlflow-artifacts` to appear in the S3 bucket list. These checks do not yet
prove MLflow's server can upload artifacts.

`AWS_PAGER=""` disables AWS CLI paging for this terminal, including the later
artifact listing. The lab may not have `less` installed; a missing-pager error
is not evidence of a SeaweedFS connection failure. If you already saw it,
export this setting and rerun the bucket-list command.

### 2. Observe the failed upload

```bash
python3 /root/code/log_test_run.py
```

The broken configuration can produce an upload error or stall while boto3
retries the AWS endpoint. If it stalls, press **Ctrl+C** rather than waiting
indefinitely. Then inspect the log and startup script:

```bash
tail -n 80 /tmp/mlflow.log
cat /root/code/start-mlflow.sh
```

Open **MLflow UI** to see the partially recorded run. In **SeaweedFS Filer**,
inspect `/buckets/mlflow-artifacts/`: the failed upload leaves no model files
there. A visible MLflow run alone does not establish successful artifact storage.

[<img src="day29mlopsimage1.png" alt="SeaweedFS Filer showing the empty mlflow-artifacts bucket before the endpoint fix." width="900">](day29mlopsimage1.png)

[<img src="day29mlopsimage2.png" alt="MLflow test-remote experiment showing two failed remote-smoke-test runs before the successful rerun." width="900">](day29mlopsimage2.png)

These are pre-fix screenshots: the bucket is empty and both smoke-test runs
show failed status, despite their metadata being visible in MLflow.

### 3. Fix the server's S3 endpoint

Open `/root/code/start-mlflow.sh` in the lab editor. Alongside the existing
access-key exports, add this line **before** `exec mlflow server`:

```bash
export MLFLOW_S3_ENDPOINT_URL=http://localhost:8333
```

Save the script. Keep the existing credentials, PostgreSQL backend URI,
`--artifacts-destination s3://mlflow-artifacts`, and other server flags unchanged.
Exporting the variable only in your interactive shell is not the persistent
fix: the startup script must pass it to the restarted server process.

### 4. Restart and check readiness

```bash
bash /root/code/restart-mlflow.sh
curl --fail --retry 30 --retry-connrefused --retry-delay 1 \
  --retry-max-time 60 --max-time 5 http://localhost:5000/health
```

If the readiness check fails, inspect `/tmp/mlflow.log` before continuing; do
not launch a second server manually. The restart makes the server inherit the
correct endpoint configuration.

### 5. Re-run the smoke test

```bash
python3 /root/code/log_test_run.py
```

Expect `test-remote run logged successfully`. Refresh **MLflow UI**, select
**Model training** if needed, and open **Experiments** → `test-remote` → the
newest `remote-smoke-test` run. Confirm it is **FINISHED** and its logged model
is accessible. Preserve earlier failed attempts.

[<img src="day29mlopsimage3.png" alt="MLflow test-remote run history showing a successful remote-smoke-test run and the two earlier failed attempts." width="900">](day29mlopsimage3.png)

The final history has three runs: two failed attempts and one successful
rerun. Earlier failures are retained; they do not prevent the lab from passing.

### 6. Verify model files in SeaweedFS

Open **SeaweedFS Filer** and navigate to `/buckets/mlflow-artifacts/`. Drill
into the newest model's artifact path. In this MLflow 3 lab, expect a path like
`<experiment-id>/models/m-<model-id>/artifacts/` containing `MLmodel`, the
serialized estimator (for example `model.skops`), and environment files.
Match the model/run to the successful smoke test rather than assuming any
existing file proves the latest upload.

[<img src="day29mlopsimage4.png" alt="SeaweedFS Filer showing a model directory under buckets/mlflow-artifacts/1/models after the fix." width="900">](day29mlopsimage4.png)

The screenshot confirms a model directory now exists in the remote bucket.
It stops at the directory level; open that directory's `artifacts` child to
inspect `MLmodel` and the serialized estimator, which are not visible here.

You can also list the bucket from the terminal:

```bash
AWS_ACCESS_KEY_ID=weedadmin AWS_SECRET_ACCESS_KEY=weedadmin123 \
  aws --endpoint-url=http://localhost:8333 s3 ls s3://mlflow-artifacts/ --recursive
```

### 7. Check PostgreSQL

```bash
docker exec mlflow-db psql -U mlflow -d mlflow -c '\dt'
docker exec mlflow-db psql -U mlflow -d mlflow -c \
  "SELECT e.name AS experiment, r.run_uuid, r.status FROM runs r JOIN experiments e ON r.experiment_id = e.experiment_id WHERE e.name = 'test-remote';"
```

The first command lists MLflow's schema tables. The second confirms the
experiment's run records are in PostgreSQL, including a `FINISHED` run after
the fix. Use `psql`, not a browser, to access PostgreSQL's port `5432`.

[<img src="day29mlopsimage5.png" alt="PostgreSQL query output listing two FAILED and one FINISHED run in the test-remote experiment." width="900">](day29mlopsimage5.png)

The query confirms all three run records are stored in PostgreSQL, including
the successful smoke-test run.

Click the lab's **Verify** button once the successful run, model files in
SeaweedFS, and PostgreSQL metadata are confirmed. Keep all services and storage
in place.

## Validation Evidence

The user confirmed the lab verification passed. The screenshots document the
initial empty bucket and two failed runs, followed by a successful MLflow run,
a model directory in SeaweedFS, and the matching PostgreSQL run statuses.
The Filer screenshot does not show the individual artifact files; the lab pass
confirms the required end state. Day 29 is completed.

## References

- [MLflow tracking server](https://mlflow.org/docs/latest/tracking/server.html)
- [MLflow artifact stores](https://mlflow.org/docs/latest/tracking/artifact-stores.html)
- [MLflow backend stores](https://mlflow.org/docs/latest/tracking/backend-stores.html)