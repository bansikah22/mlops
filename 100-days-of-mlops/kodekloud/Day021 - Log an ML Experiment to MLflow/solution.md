# Day 021: Log an ML Experiment to MLflow

## Question

A data scientist at xFusionCorp Industries requires a training run to be recorded in MLflow in order to establish a baseline record on the tracking dashboard. The essential non-MLflow scaffolding has already been implemented in the script located at `/root/code/log_experiment.py`. Your objective is to complete the script by filling in the TODO blocks with the appropriate MLflow logging calls, ensuring that every aspect of the run is effectively captured by the MLflow tracking server.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard; the `Default` experiment is present on first load.
2. The script at `/root/code/log_experiment.py` prepares a `params` dictionary, fits a trivial sklearn model, and computes a pair of evaluation scores (`accuracy` and `f1`) from that model's predictions. Three blocks marked `# TODO` inside the `mlflow.start_run()` context are the only edits required.
3. Once the TODOs are completed and the script has been run, the end state must include:

- A new run in the `Default` experiment.
- Every hyperparameter in the `params` dict (`n_estimators=100`, `max_depth=5`, `random_state=42`) recorded as a run parameter.
- Both computed scores (`accuracy`, `f1_score`) recorded as run metrics.
- The sklearn model captured as an MLflow model artefact on the run.

> The result can be confirmed in the **MLflow UI**—once the run is opened, the **Parameters**, **Metrics**, and **Artifacts** panels each show the expected content.

## Concepts

An MLflow run groups parameters (settings), metrics (numeric results), and
artifacts (files/models) under one record. MLflow stores the first two in its
backend database and model files in the artifact store. `sklearn` is the
Python import name for scikit-learn; MLflow's sklearn integration serializes
its fitted estimator for later use. This task records a toy model, not a
production-quality fraud detector.

## Follow the Steps

Run commands on **controlplane**. The server is already running; do not start
a second instance.

### 1. Inspect the script and server

```bash
curl --fail http://localhost:5000/health
cat /root/code/log_experiment.py
```

Open the script in the lab editor. Keep the existing imports, tracking-server
configuration, parameter dictionary, training code, and score calculations.

### 2. Fill the three TODO blocks

Within the existing `with mlflow.start_run():` block, replace the TODOs with:

```python
    mlflow.log_params(params)

    mlflow.log_metric("accuracy", accuracy)
    mlflow.log_metric("f1_score", f1)

    mlflow.sklearn.log_model(model, name="model")
```

`log_params` records every dictionary entry. Each `log_metric` records one
computed score; the variable `f1` must be logged under the key `f1_score`.
`mlflow.sklearn.log_model` records the fitted model and its MLflow metadata.
MLflow 3 uses `name="model"`; the older `artifact_path` argument is deprecated.

Keep all calls indented inside the existing run context. Do not replace the
whole script or hard-code the metric values.

### 3. Execute the script

```bash
python3 /root/code/log_experiment.py
```

The script should finish successfully and create a run on the tracking
server. Running it again normally creates another run.

### 4. Verify in the UI

Open **MLflow UI**, select **Model training** if the UI opens in GenAI mode,
then open **Default** and the newest run. Confirm:

- **Parameters:** `n_estimators=100`, `max_depth=5`, and `random_state=42`.
- **Metrics:** `accuracy` and `f1_score`, matching the computed script output.
- **Artifacts / linked model:** the logged model and its files, including
  `MLmodel`, the serialized estimator, and environment/dependency metadata.

[<img src="mlops-day-21.png" alt="MLflow run unique-slug-813 showing all three parameters, accuracy 0.75, F1 0.8571428571428571, and a logged model marked Ready." width="900">](mlops-day-21.png)

The captured `unique-slug-813` run shows all three expected parameters and
both computed metrics. Its **Logged models** section lists `model` with
status **Ready**. **Registered models: None** is expected: logging a model
does not require registering it in the model registry for this task.

Keep the server and logged run in place, then click **Verify**. No Git commit
is required by the lab.

## Validation Evidence

The script completed successfully, and the screenshot confirms the run's
parameters, accuracy `0.75`, F1 `0.8571428571428571`, and logged model.
Run ID: `96215261df19406e8dfea6fd92fe74e1`. The user confirmed successful lab
verification. Day 21 is completed.

## References

- [MLflow logging API](https://mlflow.org/docs/latest/python_api/mlflow.html)
- [MLflow scikit-learn integration](https://mlflow.org/docs/latest/python_api/mlflow.sklearn.html)
- [MLflow tracking](https://mlflow.org/docs/latest/tracking.html)