# Day 024: Enable MLflow Autologging

## Question

The xFusionCorp Industries ML team intends to enhance their training scripts by replacing the manual `log_param` and `log_metric` boilerplate code with MLflow's autologging feature. This integration will ensure that every training run automatically captures its constructor parameters, training metrics, and model artifacts. A training scaffold has been prepared and is located at `/root/code/autolog_experiment.py`. This scaffold configures MLflow, fits a small synthetic sklearn model, and prints a confirmation message. There are two `# TODO` blocks that require completion. Your task is to successfully fill in these blocks to achieve the desired end state as specified.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard; only the `Default` experiment is present on first load.
2. The scaffold at `/root/code/autolog_experiment.py` carries two `# TODO` blocks (each a one-line addition). Once they are completed and the script has been run, the following end state holds:

- An experiment named `autolog-demo` exists on the MLflow server.
- At least one run exists in the `autolog-demo` experiment.
- The run's **Parameters** panel lists every sklearn constructor parameter that the `LogisticRegression` in the scaffold implicitly carries (for example `C`, `max_iter`, `solver`, `tol`, `penalty`) – Not only the three explicit keyword arguments the scaffold passes.
- The **Artifacts** panel on the run contains a model directory with an `MLmodel` descriptor and a pickled estimator.

> No real dataset is loaded by the scaffold—the training step is a deterministic toy that gives MLflow a `.fit()` call to observe. The focus of the lab is autolog configuration, not model quality.

## Concepts

MLflow autologging instruments a supported framework so it can record model
parameters, training metrics, and the fitted model without manual logging
calls. `mlflow.sklearn.autolog()` enables this behavior for scikit-learn.
`mlflow.set_experiment()` selects the experiment that receives the run,
creating it when necessary. Both calls must happen before the model's `.fit()`
so the autolog hook can observe the training call and use the selected
experiment.

## Follow the Steps

Run commands on **controlplane**. The tracking server is already running; do
not start another instance.

### 1. Check the server and inspect the scaffold

```bash
curl --fail http://localhost:5000/health
cat /root/code/autolog_experiment.py
```

Open `/root/code/autolog_experiment.py` in the lab editor. Keep the existing
imports, tracking URI, synthetic data, model definition, fit call, and
confirmation print.

### 2. Enable sklearn autologging

At the first TODO, before the model is fit, add:

```python
mlflow.sklearn.autolog()
```

This hooks subsequent scikit-learn `.fit()` calls and automatically logs the
estimator's full constructor parameter set, training metrics, and fitted model.

### 3. Select the experiment

At the second TODO, also before the model is fit, add:

```python
mlflow.set_experiment("autolog-demo")
```

MLflow creates `autolog-demo` if it does not exist and routes the next run to
it. Both configuration calls must be above `.fit()`. Do not replace these
with manual `log_param`, `log_metric`, or `log_model` calls.

### 4. Run the scaffold

```bash
python3 /root/code/autolog_experiment.py
```

The script should print its completion message. Running it again creates
another run in the same experiment.

[<img src="day-24-mlops-image1.png" alt="Controlplane terminal showing a successful MLflow health check and the autolog experiment script completion message." width="900">](day-24-mlops-image1.png)

### 5. Verify in the MLflow UI

Open **MLflow UI**, switch to **Model training** if needed, select
`autolog-demo`, and open the newest run. Confirm:

- **Parameters:** the full `LogisticRegression` constructor configuration,
  including defaults such as `C`, `max_iter`, `solver`, `tol`, and `penalty`.
- **Metrics:** autologged training metrics such as `training_accuracy_score`,
  `training_f1_score`, `training_precision_score`, and
  `training_recall_score`.
- **Artifacts:** a model directory containing `MLmodel` and a serialized
  estimator (for example `model.pkl`).

[<img src="day-24-mlops-image2.png" alt="MLflow autolog run showing 14 LogisticRegression parameters, training metrics, and the logged model." width="900">](day-24-mlops-image2.png)

The run shows 14 captured constructor parameters, including defaults such as
`C`, `max_iter`, `solver`, and `tol`, along with autologged training metrics.

Open the logged model's artifact contents to confirm the descriptor and
serialized estimator:

[<img src="day-24-mlops-image3.png" alt="MLflow model artifact directory containing MLmodel, model.pkl, and environment metadata files." width="900">](day-24-mlops-image3.png)

The artifact listing includes both `MLmodel` and `model.pkl`, as required.

Keep the server and run in place, then click the lab's **Verify** button.

## Validation Evidence

The screenshots show the successful health check and script execution, an
`autolog-demo` run with 14 parameters and training metrics, and model artifacts
including `MLmodel` and `model.pkl`. The user confirmed the lab verification
passed. Day 24 is completed.

## References

- [MLflow autologging](https://mlflow.org/docs/latest/tracking/autolog.html)
- [MLflow scikit-learn integration](https://mlflow.org/docs/latest/python_api/mlflow.sklearn.html)
- [MLflow `set_experiment` API](https://mlflow.org/docs/latest/python_api/mlflow.html)