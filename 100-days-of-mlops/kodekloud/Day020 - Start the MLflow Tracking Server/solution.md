# Day 020: Start the MLflow Tracking Server

## Question

The xFusionCorp Industries ML team is in the process of adopting MLflow for their experiment tracking. Your task is to set up a local MLflow tracking server on the ML pipeline workstation, enabling the team to log experiments from their training code.

MLflow is pre-installed on the controlplane. Launch the tracking server in the background and choose the flags that satisfy every end-state requirement below.

1. The server listens on port `5000` and is reachable on all network interfaces, not only `localhost`.
2. The backend store is a SQLite database at `/root/code/mlflow-backend/mlflow.db`. Create any parent directory first — MLflow aborts at startup if the backend directory is missing.
3. The artifact root is `/root/code/mlflow-artifacts/`.
4. The **MLflow UI** button at the top of the lab routes through the lab proxy, which reaches the server with a non-`localhost` host header and a different origin. Launch the server so it accepts **any host header** and **any origin**; otherwise the button returns a 403 or CORS error.
5. The server process persists in the background so it survives terminal closure.

> Once the server is running, the `Default` experiment can be viewed from the **MLflow UI** button. The experiment is empty.

## Concepts

MLflow tracks experiment runs, parameters, and metrics in a backend store;
artifacts such as models and plots go into an artifact store. SQLite provides
the metadata database for this lab. The browser UI and training clients
connect to the tracking server. No model training is required in this task.

## Follow the Steps

Run these commands on **controlplane**.

### 1. Create the storage directories

```bash
mkdir -p /root/code/mlflow-backend /root/code/mlflow-artifacts
```

SQLite needs its parent directory to exist before MLflow starts.

### 2. Start the server

```bash
nohup mlflow server \
  --backend-store-uri sqlite:////root/code/mlflow-backend/mlflow.db \
  --default-artifact-root /root/code/mlflow-artifacts/ \
  --host 0.0.0.0 \
  --port 5000 \
  --allowed-hosts '*' \
  --cors-allowed-origins '*' \
  > /root/code/mlflow-server.log 2>&1 < /dev/null &
```

- `sqlite:////...` selects an absolute SQLite database path.
- `--host 0.0.0.0` listens on all interfaces; `--port 5000` selects the lab port.
- The two quoted wildcards allow the lab proxy's host header and origin.
- `nohup` ignores terminal hangup; `&` runs in the background. Redirection
  disconnects terminal input and writes output/errors to the log file.

Use wildcard host/origin permissions only in this isolated lab. A production
server should restrict access and use appropriate authentication and TLS.

### 3. Verify startup

```bash
curl --fail --retry 15 --retry-connrefused --retry-delay 1 http://localhost:5000/health
ss -ltnp | grep ':5000'
test -f /root/code/mlflow-backend/mlflow.db && echo "backend database exists"
tail -n 20 /root/code/mlflow-server.log
```

[<img src="day-20-mlops.png" alt="MLflow server log showing successful API requests and GET /health returning 200 OK." width="900">](day-20-mlops.png)

The captured log shows successful API requests and a `200 OK` health response.

The health endpoint should respond successfully, the listener should show
`0.0.0.0:5000`, and the database should exist. Startup can take a little time
while MLflow initializes its database. If the health check fails, inspect the
log before launching another instance; a second instance may conflict on port
5000.

### 4. Confirm browser access

Open **MLflow UI** at the top of the lab. Confirm the UI loads without a 403
or CORS error and the empty `Default` experiment is visible. Keep the server
running and click the lab's **Verify** button.

[<img src="day-20-mlops-image2.png" alt="MLflow UI accessed through the lab proxy, showing the Default experiment with no traces in the GenAI overview." width="900">](day-20-mlops-image2.png)

The screenshot shows the `Default` experiment through the lab proxy. MLflow
3.16.1 opens in the **GenAI** overview here; select **Model training** to view
training runs. No runs need to be logged for this task.

Do not stop the process or delete its database/artifact directories before
verification. No Git commit is required by the exercise.

## Validation Evidence

The user confirmed that the lab verification passed. The screenshots above
document successful health/API responses and access to the `Default`
experiment through the lab proxy.

## References

- [MLflow CLI](https://mlflow.org/docs/latest/cli.html)
- [MLflow tracking server](https://mlflow.org/docs/latest/tracking/server.html)
- [MLflow backend stores](https://mlflow.org/docs/latest/tracking/backend-stores.html)