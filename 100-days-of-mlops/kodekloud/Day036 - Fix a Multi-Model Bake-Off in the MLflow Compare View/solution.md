# Day 036: Fix a Multi-Model Bake-Off in the MLflow Compare View

## Question

The xFusionCorp Industries ML platform team is conducting a three-way bake-off among three candidates for fraud detection: RandomForest, GradientBoosting, and LogisticRegression. Each candidate's performance is recorded as an MLflow run in the `bakeoff` experiment. While three accurate trainer scripts are already implemented, the orchestrator located at `/root/code/fraud-detection/src/models/bakeoff.py` incorrectly identifies the winning model and generates an incomplete report. Your objective is to modify the orchestrator to ensure that the model with the highest F1 score is correctly designated as the winner and that the report clearly indicates which model family triumphed.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `bakeoff` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A 200-row synthetic binary-classification dataset (imbalanced roughly 70 / 30).
- `src/models/train_rf.py`, `src/models/train_gb.py`, `src/models/train_lr.py` – Three independent trainer scripts. Each one fits its named estimator with 3-fold stratified CV and logs one MLflow run tagged `candidate=<model family>` with the mean `f1_score` metric and its hyperparameters. These three files are correct and need no edits.
- `src/models/bakeoff.py` – The orchestrator. It queries the `bakeoff` experiment with `mlflow.search_runs(...)` and writes `/root/code/fraud-detection/reports/winner.json`. The corrections are confined to this file.
3. Each candidate must be logged before the orchestrator can compare them—run the three trainer scripts to populate the `bakeoff` experiment, then run `python src/models/bakeoff.py` and inspect `reports/winner.json` against the runs in MLflow.
4. The end state must include:

- Three runs exist in the `bakeoff` MLflow experiment, one per candidate, each with `tags.candidate`, the candidate's hyperparameters, and `metrics.f1_score`.
- A JSON file at `/root/code/fraud-detection/reports/winner.json` with exactly three keys: `model_type` (one of `random_forest`, `gradient_boosting`, `logistic_regression`), `run_id`, and `f1_score`.
- The `model_type`, `run_id`, and `f1_score` stored in `winner.json` correspond to the candidate with the highest `f1_score` in the `bakeoff` experiment.

> The MLflow Compare view—select all three runs in the experiment's run list and click **Compare**—is the fastest way to eyeball which candidate won and spot-check the report.

## Concepts

The bake-off compares model candidates using a common metric. `mlflow.search_runs`
returns run parameters, metrics, and tags in a DataFrame. Ordering by
`metrics.f1_score ASC` puts the weakest score first; ordering `DESC` puts the
highest F1 first. The orchestrator must also carry the winner's
`tags.candidate` into the report so downstream consumers know which family
won.

## Follow the Steps

Run commands on **controlplane**. The trainers and tracking server are already
configured. Edit only `/root/code/fraud-detection/src/models/bakeoff.py`.

### 1. Confirm the starting state

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
ls src/models/train_rf.py src/models/train_gb.py src/models/train_lr.py src/models/bakeoff.py
```

Open **MLflow UI** → **Model training** → **Experiments** and confirm
`bakeoff` is empty.

### 2. Run the three candidate trainers

```bash
python3 src/models/train_rf.py
python3 src/models/train_gb.py
python3 src/models/train_lr.py
```

Each trainer logs one run. In MLflow, confirm the `bakeoff` experiment now
contains runs tagged `candidate=random_forest`, `candidate=gradient_boosting`,
and `candidate=logistic_regression`, each with hyperparameters and `f1_score`.

### 3. Observe the draft orchestrator

```bash
python3 src/models/bakeoff.py
cat reports/winner.json
```

The draft writes a report, but selects the lowest F1 because its search order
is ascending, and omits `model_type` because it does not read the winning
run's candidate tag.

### 4. Correct the sort direction

Open `src/models/bakeoff.py`. Change the `mlflow.search_runs` argument from
ascending to descending:

```python
    runs = mlflow.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=["metrics.f1_score DESC"],
        max_results=10,
    )
```

Keep any other existing search arguments. The first row will now be the
highest-scoring run.

### 5. Include the winner's model family

After selecting the first row as `winner`, make the report contain exactly
these three fields:

```python
    winner = runs.iloc[0]
    report = {
        "model_type": winner["tags.candidate"],
        "run_id": winner["run_id"],
        "f1_score": float(winner["metrics.f1_score"]),
    }
```

Preserve the scaffold's directory creation and JSON-writing logic. Do not
hard-code a candidate or F1 value.

### 6. Re-run and verify the report

```bash
python3 src/models/bakeoff.py
cat reports/winner.json
```

Confirm the JSON has exactly `model_type`, `run_id`, and `f1_score`. The F1
must equal the maximum value among the three candidate runs, and the model
family and run ID must identify that same run.

### 7. Compare candidates in MLflow

In **MLflow UI** → **Model training** → **Experiments** → `bakeoff`, select all
three runs and click **Compare**. Confirm that the tallest/highest
`f1_score` belongs to the candidate named by `winner.json`, and spot-check
its run ID. Click the lab's **Verify** button after the report and comparison
agree.

## Validation Evidence

The user confirmed lab verification passed. The three logged candidates had
F1 values `0.4533` (random_forest), `0.4076` (gradient_boosting), and `0.5192`
(logistic_regression). The corrected `winner.json` contains
`model_type=logistic_regression`, run ID
`1e8770ee071e47f5aca018b5c7e0bc8c`, and F1 `0.519208310283361`, matching the
highest-F1 run. Day 36 is completed.

## References

- [MLflow search_runs API](https://mlflow.org/docs/latest/python_api/mlflow.html)
- [MLflow run search and ordering](https://mlflow.org/docs/latest/search-runs.html)
- [MLflow tracking UI comparison](https://mlflow.org/docs/latest/tracking.html)