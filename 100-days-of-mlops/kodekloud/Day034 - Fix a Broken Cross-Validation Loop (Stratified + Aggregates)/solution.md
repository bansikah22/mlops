# Day 034: Fix a Broken Cross-Validation Loop (Stratified + Aggregates)

## Question

The xFusionCorp Industries ML platform team is evaluating fraud-detection candidates using k-fold cross-validation. It is essential that each fold is tracked in MLflow, ensuring that they remain independently visible and comparable, rather than being aggregated into a single score. A cross-validation scaffold is available at `/root/code/fraud-detection/src/models/cross_validate.py`. Within this scaffold, the fold loop, the stratified splitter, and the aggregate report are already properly configured; however, the computation of per-fold metrics is incomplete, and each fold has not yet been logged as its own MLflow run. Your task is to complete the per-fold metrics and log each fold as a nested MLflow run under a single parent run.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `fraud-detection-cv` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A pre-generated 200-row synthetic binary-classification dataset with an imbalanced class split (roughly 70 / 30). Do not regenerate it.
- `src/models/cross_validate.py` – The cross-validation scaffold. Fold iteration, the `StratifiedKFold` splitter (which preserves the class ratio across folds), the mean/std aggregate report, JSON persistence, and artefact logging are already wired; the per-fold metric computation and the nested MLflow run per fold need to be authored.
- `reports/` – Where the cross-validation report must land.
3. The end state must include:

- A file at `/root/code/fraud-detection/reports/cv_results.json` (absolute path, inside the project's reports directory).
- That JSON contains exactly these seven top-level keys: `mean_accuracy`, `std_accuracy`, `mean_f1`, `std_f1`, `mean_roc_auc`, `std_roc_auc`, `folds`. Every `mean_*` and `std_*` value is numeric.
- The `folds` value is a list of five per-fold dictionaries; each carries the keys `fold`, `accuracy`, `f1`, `roc_auc`.
- One parent MLflow run named `cv-parent` in the `fraud-detection-cv` experiment, with five **nested** children (`fold-1` through `fold-5`)—each a true nested run under the parent—logging the per-fold metrics.

> `accuracy_score`, `f1_score`, and `roc_auc_score` are already imported at the top of the scaffold—no new imports are required.

## Concepts

Stratified k-fold validation divides the dataset into five held-out folds while
preserving the class balance in each split. Each fold yields its own metrics;
the aggregate report then summarizes their mean and standard deviation.

In MLflow, a parent run groups the overall cross-validation job, while
`nested=True` creates independently inspectable child runs for the folds. The
children preserve fold-level detail; the parent can hold aggregate metrics.

## Follow the Steps

Run commands on **controlplane**. Edit only
`/root/code/fraud-detection/src/models/cross_validate.py`. Do not change the
dataset, splitter, aggregate report, JSON persistence, or artifact logging.

### 1. Confirm the starting state

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
wc -l data/train.csv
```

The CSV should have 201 lines (header plus 200 rows). In the MLflow UI,
`fraud-detection-cv` should be empty before you run the scaffold.

### 2. Inspect the scaffold and TODOs

```bash
cat src/models/cross_validate.py
```

The `StratifiedKFold` loop, `preds`, class-1 `proba`, parent run, aggregate
calculation, and report/artifact writes are already present. The fold dict lacks
its metrics, and the loop needs one nested MLflow run per fold.

### 3. Complete the per-fold metrics

Inside the fold loop, replace the incomplete fold dict with:

```python
            fold = {
                "fold": fold_idx,
                "accuracy": round(accuracy_score(y_test, preds), 6),
                "f1": round(f1_score(y_test, preds), 6),
                "roc_auc": round(roc_auc_score(y_test, proba), 6),
            }
```

Use the already-computed `preds` for accuracy and F1, and class-1
probabilities `proba` for ROC AUC. Leave `fold_results.append(fold)` in place.

### 4. Log each fold as a nested run

Between the fold dict and `fold_results.append(fold)`, add:

```python
            with mlflow.start_run(run_name=f"fold-{fold_idx}", nested=True):
                mlflow.log_param("fold", fold_idx)
                mlflow.log_metric("accuracy", fold["accuracy"])
                mlflow.log_metric("f1", fold["f1"])
                mlflow.log_metric("roc_auc", fold["roc_auc"])
```

`nested=True` makes each fold a child of the surrounding `cv-parent` run.
Keep `fold_results.append(fold)` after and outside the nested `with` block,
aligned with `with`, not with the logging calls. Keep the parent run and
aggregate logging intact.

### 5. Run cross-validation once

```bash
cd /root/code/fraud-detection
python3 src/models/cross_validate.py
cat reports/cv_results.json
```

### 6. Verify the report and run hierarchy

This read-only check validates the exact top-level keys, five folds, numeric
aggregates, and per-fold fields:

```bash
python3 -c "
import json
from pathlib import Path
path = Path('/root/code/fraud-detection/reports/cv_results.json')
report = json.loads(path.read_text())
expected = {'mean_accuracy', 'std_accuracy', 'mean_f1', 'std_f1', 'mean_roc_auc', 'std_roc_auc', 'folds'}
assert set(report) == expected, sorted(report)
assert all(isinstance(report[k], (int, float)) for k in expected if k != 'folds')
assert len(report['folds']) == 5
assert all(set(fold) == {'fold', 'accuracy', 'f1', 'roc_auc'} for fold in report['folds'])
print('OK: five folds and seven report keys')
"
```

In **MLflow UI** → **Model training** → **Experiments** →
`fraud-detection-cv`, confirm one `cv-parent` run with five child runs named
`fold-1` through `fold-5`. Open each child to inspect its own `accuracy`, `f1`,
and `roc_auc`. The parent should show the aggregate metrics, and the report
should be at `/root/code/fraud-detection/reports/cv_results.json`.

[<img src="day34mlopsimage1.png" alt="Finished cv-parent run showing five child runs, StratifiedKFold with five splits, and aggregate mean accuracy, F1, and ROC AUC." width="900">](day34mlopsimage1.png)

The parent page lists `fold-1` through `fold-5` as child runs and shows
`mean_accuracy=0.71`, `mean_f1=0.393399`, and `mean_roc_auc=0.66046`.

[<img src="day34mlopsimage2.png" alt="MLflow cv-parent Artifacts tab listing the attached cv_results.json report." width="900">](day34mlopsimage2.png)

The artifact screenshot confirms the report is attached to the parent run.
Its contents are not previewed here; the terminal output and JSON check
confirm the seven top-level keys and five fold dictionaries.

Click the lab's **Verify** button after the JSON and nested run hierarchy are
confirmed.

## Validation Evidence

The user confirmed the lab verification passed. The terminal report check
printed `OK: five folds and seven report keys`. The screenshots show a finished
parent with five child runs and the attached `cv_results.json` artifact.
Day 34 is completed.

## References

- [MLflow nested runs](https://mlflow.org/docs/latest/python_api/mlflow.html)
- [scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- [StratifiedKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedKFold.html)
