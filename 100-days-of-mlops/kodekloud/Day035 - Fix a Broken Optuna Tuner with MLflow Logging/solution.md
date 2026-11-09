# Day 035: Fix a Broken Optuna Tuner with MLflow Logging

## Question

The xFusionCorp Industries ML platform team is currently tuning hyperparameters for fraud detection using Optuna and reviewing the comprehensive search results in the MLflow Compare view. A draft tuner is available at `/root/code/fraud-detection/src/models/tune.py`. However, the current optimization process is functioning incorrectly, causing no trials to be recorded on the tracking server. Your objective is to modify the tuner so that all 20 trials are visible in MLflow, and ensure that the saved best configuration corresponds to the candidate with the highest F1 score.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `hyperopt-tuning` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A 200-row synthetic binary-classification dataset (imbalanced roughly 70 / 30).
- `src/models/tune.py` – The Optuna tuner scaffold. Fold iteration, metric averaging, Optuna study creation, and YAML persistence are already wired; corrections are required.
- `configs/` – Where `best_params.yaml` is written after the search completes.
3. Run the tuner once against the scaffold as-is—`python src/models/tune.py`—and check the `hyperopt-tuning` experiment to confirm no trials land on the tracking server.
4. The end state must include:

- At least 20 runs exist in the `hyperopt-tuning` experiment on MLflow. Every run carries `params.n_estimators`, `params.max_depth`, and `metrics.f1_score`.
- A YAML file at `/root/code/fraud-detection/configs/best_params.yaml` with exactly two keys: `n_estimators` (integer in the range `[50, 500]`) and `max_depth` (integer in the range `[3, 20]`).
- The saved `best_params` corresponds to the highest-F1 trial in the search space.

## Concepts

Optuna runs an objective repeatedly, sampling hyperparameters for each trial
and using the returned score to choose the best candidate. F1 must be maximized:
minimizing it selects the worst score among the evaluated trials.

One MLflow run per Optuna trial makes the entire search inspectable. Each run
records the sampled hyperparameters and mean cross-validation F1, not a single
fold's result. `study.best_params` then saves the highest-scoring evaluated
candidate; a 20-trial search does not guarantee a global optimum over every
possible parameter combination.

## Follow the Steps

Run commands on **controlplane**. Edit only `src/models/tune.py`; preserve the
dataset, fold iteration, averaging, search bounds, trial count, and YAML output
format. Keep the existing tracking server running.

### 1. Check the server and run the draft once

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
python3 src/models/tune.py
cat configs/best_params.yaml
```

The draft completes 20 Optuna trials but the `hyperopt-tuning` experiment in
MLflow stays empty. Its `best_params.yaml` reflects the minimum-F1 trial
because the study direction is wrong. The corrected search will overwrite
that file; do not treat the draft's saved parameters as the final result.

### 2. Inspect the objective and study

```bash
cat src/models/tune.py
```

Locate the mean F1 `score` inside `objective(trial, X, y)` and its
`return score`. Also locate `optuna.create_study(direction="minimize", ...)`.
The reference scaffold already configures the tracking URI and experiment;
keep that wiring intact.

### 3. Log one MLflow run per trial

After the mean F1 is computed, replace the existing `return score` section
so the end of `objective` looks exactly like this:

```python
    scores = cross_val_score(model, X, y, cv=cv, scoring="f1")
    score = float(np.mean(scores))

    with mlflow.start_run(run_name=f"trial-{trial.number}"):
        mlflow.log_params({"n_estimators": n_estimators, "max_depth": max_depth})
        mlflow.log_metric("f1_score", score)

    return score
```

Log the actual sampled `n_estimators` and `max_depth`. Place this block after
`cross_val_score` and the mean calculation, not inside a fold loop, so one run
records the averaged trial score. Unlike Day 34,
these are independent trial runs; no parent or `nested=True` is needed. Leave
only one final `return score`, after the logging block.

### 4. Maximize F1

Change the study's direction from `"minimize"` to `"maximize"`. The reference
call becomes:

```python
    study = optuna.create_study(
        direction="maximize", study_name=EXPERIMENT_NAME
    )
```

Keep this call inside `main()` at its existing indentation. Keep any other
existing arguments, including sampler settings if present.
Preserve `n_trials=20` and the existing persistence of `study.best_params`.
Save `tune.py` in the lab editor; do not paste Python statements into Bash.

### 5. Run the repaired tuner

```bash
cd /root/code/fraud-detection
python3 src/models/tune.py
cat configs/best_params.yaml
```

Expect 20 completed trials and 20 MLflow runs named `trial-0` through
`trial-19`. Do not hard-code the winning parameters or an expected F1 value;
use the actual best completed trial from this search.

### 6. Check the YAML and compare the trials

This read-only check validates the saved keys, integer types, and bounds:

```bash
python3 -c "
from pathlib import Path
import yaml
params = yaml.safe_load(Path('/root/code/fraud-detection/configs/best_params.yaml').read_text())
assert isinstance(params, dict)
assert set(params) == {'n_estimators', 'max_depth'}, params
assert type(params['n_estimators']) is int and 50 <= params['n_estimators'] <= 500, params
assert type(params['max_depth']) is int and 3 <= params['max_depth'] <= 20, params
print('OK: best_params keys, integer types, and bounds', params)
"
```

Open **MLflow UI** → **Model training** → **Experiments** → `hyperopt-tuning`.
Confirm at least 20 runs, each with `n_estimators`, `max_depth`, and
`f1_score`. Sort by F1 descending and select the trials for **Compare**.
The parameter pair in `best_params.yaml` must belong to a highest-F1 trial;
if multiple trials tie, any maximizing trial selected by Optuna is valid.

Click the lab's **Verify** button after checking both the trial records and
the saved best configuration. Keep the server and output YAML in place.

## Validation Evidence

The supplied terminal output shows the draft selected the minimum F1
`0.3826024426691835` with `n_estimators=500` and `max_depth=4`, without logging
trial runs. After the repair, all 20 trials printed MLflow run links.

Trial 16 had the highest F1, `0.4792261090482704`, with `n_estimators=278` and
`max_depth=10`. The saved YAML matched that candidate:

```yaml
max_depth: 10
n_estimators: 278
```

These are observed results, not values to hard-code for another search. The
user confirmed the lab verification passed. Day 35 is completed.

## References

- [Optuna first optimization](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/001_first.html)
- [Optuna create_study](https://optuna.readthedocs.io/en/stable/reference/generated/optuna.create_study.html)
- [MLflow logging API](https://mlflow.org/docs/latest/python_api/mlflow.html)