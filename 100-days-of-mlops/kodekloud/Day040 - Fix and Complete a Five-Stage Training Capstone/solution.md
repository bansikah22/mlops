# Day 040: Fix and Complete a Five-Stage Training Capstone

## Question

The xFusionCorp Industries ML platform team has developed a comprehensive fraud-detection training pipeline that includes data validation, Optuna tuning across two model families, model selection against a release threshold, Model Registry registration with a release-lane alias, and a consolidated training report. All of these components are integrated behind a single `make train-pipeline` command. Currently, the pre-staged system does not function end-to-end, as each invocation of `make train-pipeline` reveals a wiring issue, and two stages contain unfinished TODO items. To prepare for the release checklist, you must address the necessary updates in the `Makefile`, `src/select_model.py`, `src/register.py`, and `src/report.py`. Your objective is to resolve the wiring issues and complete the two TODO blocks, ensuring that `make train-pipeline` executes successfully from start to finish, the MLflow Model Registry contains a `fraud-detector` version under the `staging` alias, and `reports/training_report.json` compiles all upstream artifacts.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `fraud-detection-tuning` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – The 200-row synthetic binary-classification dataset the rest of the Training section uses.
- `src/validate_data.py` – Schema + null-check gate. Writes `reports/validation_status.json`. Correct.
- `src/tune.py` – Runs 10 Optuna trials across RandomForest and GradientBoosting, each logged as an MLflow run tagged with `model_type` + `params.{n_estimators,max_depth}` + `metrics.f1_score` + the fitted model artefact. Correct.
- `src/select_model.py` – Picks the winning run by the training metric and writes `reports/selection.json`. Has a wiring bug.
- `src/register.py` – Registers the selected run's model as `fraud-detector`; the release-lane alias assignment is left as a `# TODO`.
- `src/report.py` – Aggregates every upstream artefact into `reports/training_report.json`; the report assembly is left as a `# TODO`.
- `Makefile` – `train-pipeline` target runs the five stages in order. Has a wiring bug.
3. The end state must include:

- `make train-pipeline` completes without non-zero exit.
- The `fraud-detection-tuning` MLflow experiment carries at least five trial runs, each with `metrics.f1_score`.
- `reports/selection.json`, `reports/validation_status.json`, and `reports/training_report.json` are all present. The training report carries `best_model`, `best_params`, `metrics`, `total_trials`, and `validation_status` keys; `validation_status` is `"ok"` and `total_trials` is an integer ≥ 5.
- The MLflow Model Registry (**MLflow UI** → **Models**) shows a `fraud-detector` registered model with at least one version. That version carries the `staging` alias and no `production` alias.

> Run `make train-pipeline` once against the scaffold as-is — the first wiring bug surfaces immediately, and each re-run reveals the next. The two `# TODO` blocks (the registry alias and the report assembly) do not crash the pipeline; they are caught by the release checklist, so complete them before expecting a clean pass.

## Concepts

The stage order follows the data dependencies:

```text
validate -> tune -> select -> register -> report
```

Validation gates the input. Optuna fits candidate models and logs their runs
and model artifacts to MLflow. Selection must rank those candidates by the
metric the tuner actually logged, then enforce the existing release threshold.
Changing the threshold or the tuner would not fix an incorrect metric key.

Registering a model creates a version; assigning the `staging` alias makes that
version addressable through `models:/fraud-detector@staging`. Aliases are named
references to versions, not the legacy Model Registry stages. Do not assign a
`production` alias for this lab.

The report assembles upstream results rather than inventing defaults for missing
work. A zero exit code alone is insufficient: an empty report or a missing
alias can leave a successful-looking pipeline unready for release.

## Follow the Steps

Run commands on **controlplane**. The four intended lab changes are in
`Makefile`, `src/select_model.py`, `src/register.py`, and `src/report.py`.
This lab image also required the explicitly approved one-call compatibility
fix in `src/tune.py`, documented in step 6. Preserve the dataset, validation,
tuning logic, threshold, dependencies, and existing artifact-writing code.

These fixes are based on the reference; confirm the actual scaffold before
editing. The recorded attempt confirmed the stage-order fault, then hit a
model-serialization blocker in the tuner; see Validation Evidence below.

### 1. Inspect the scaffold and run it once

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
cat -n Makefile
cat -n src/select_model.py
cat -n src/register.py
cat -n src/report.py
make train-pipeline
```

The expected first failure is selection finding no candidate runs because the
recipe invokes selection before tuning. Capture the output rather than treating
this expected failure as proof that the local scaffold matches the reference.

### 2. Correct the Makefile order

In the existing `train-pipeline` recipe, move tuning before selection. Preserve
other targets and use real tab characters for recipe indentation:

```makefile
train-pipeline:
	python3 src/validate_data.py
	python3 src/tune.py
	python3 src/select_model.py
	python3 src/register.py
	python3 src/report.py
```

Check the order without executing, then rerun to expose the selector fault:

```bash
make -n train-pipeline
make train-pipeline
```

The reference describes 10 trials being logged, followed by a selector failure
on `metrics.accuracy`. In the recorded image, serialization failed first; use
the approved compatibility workaround in step 6 if that same error occurs.
The tuner supplies `metrics.f1_score` instead of accuracy. Extra
trial runs from subsequent full executions are allowed: this task requires at
least five, not exactly one. Each full rerun performs tuning again.

### 3. Select by the logged F1 metric

In `src/select_model.py`, change both the MLflow search ordering and the winning
row lookup from `metrics.accuracy` to `metrics.f1_score`:

```python
    runs = mlflow.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=["metrics.f1_score DESC"],
        max_results=200,
    )
```

Keep the existing empty-run handling and threshold check. The score lookup is:

```python
    best = runs.iloc[0]
    score = float(best["metrics.f1_score"])
```

Complete the remaining TODOs before the next full pipeline run.

For the inspected scaffold, this guarded edit handles either original or
already-corrected metric reference, so a partially applied fix is supported:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
from pathlib import Path

path = Path("src/select_model.py")
text = path.read_text()
updated = text
for old, new in [
    ('order_by=["metrics.accuracy DESC"]', 'order_by=["metrics.f1_score DESC"]'),
    ('best["metrics.accuracy"]', 'best["metrics.f1_score"]'),
]:
    if updated.count(old) == 1 and updated.count(new) == 0:
        updated = updated.replace(old, new, 1)
    elif updated.count(old) == 0 and updated.count(new) == 1:
        continue
    else:
        raise SystemExit(f"Unexpected metric reference: {old}; no changes written")
compile(updated, str(path), "exec")
if updated != text:
    path.write_text(updated)
print("Both selector metric references use f1_score")
EOF
```

Once tuning has completed successfully, test just the selector without creating
more trials:

```bash
python3 src/select_model.py && cat reports/selection.json
```

### 4. Assign the staging alias

In `src/register.py`, after registration returns `version`, fill the alias TODO
using the existing client and constants:

```python
    client.set_registered_model_alias(
        REGISTERED_MODEL_NAME, RELEASE_ALIAS, version.version,
    )
```

Confirm `REGISTERED_MODEL_NAME` is `"fraud-detector"` and `RELEASE_ALIAS` is
`"staging"`. Keep the selected model's source URI and registration call intact.
Use the returned version, not a hardcoded version number.

### 5. Assemble the training report

In `src/report.py`, replace the empty `report = {}` at the TODO with:

```python
    report = {
        "best_model": selection.get("model_type", ""),
        "best_params": best_params,
        "metrics": best_metrics,
        "total_trials": total_trials,
        "validation_status": validation.get("status", ""),
    }
```

These variables should already be populated by the scaffold from the validation
and selection files and MLflow. Preserve those reads and the existing JSON
write. Do not hardcode the winning family, hyperparameters, score, or trial count.

### 6. Run the completed pipeline

The recorded lab initially stopped inside `src/tune.py` when MLflow rejected
`sklearn.tree._tree.Tree` during model serialization. If this error appears,
stop rerunning the pipeline and capture the package versions and tuner source.
It is not resolved by the four reference edits. Do not change the tuner or
installed dependencies without explicitly agreeing to expand the lab scope.

#### Approved compatibility workaround

The recorded environment is MLflow `3.16.1`, scikit-learn `1.9.1`, and skops
`0.16.0`. The user approved a one-call exception in `src/tune.py`: explicitly
trust the tree storage type for the estimator fitted locally immediately before
logging. This is not blanket trust for externally supplied model files. The
user confirmed that the lab passed with this additional edit in place.

Apply this only to the inspected scaffold. All checks happen before writing;
a repeated invocation stops without changing the file:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
from pathlib import Path

path = Path("src/tune.py")
text = path.read_text()
old = '        mlflow.sklearn.log_model(model, name="model")\n'
new = (
    '        mlflow.sklearn.log_model(\n'
    '            model, name="model",\n'
    '            skops_trusted_types=["sklearn.tree._tree.Tree"],\n'
    '        )\n'
)
if text.count(old) != 1:
    raise SystemExit("Expected exactly one original log_model call; no changes written")
updated = text.replace(old, new, 1)
compile(updated, str(path), "exec")
path.write_text(updated)
print("Applied the single-type trust allowlist")
EOF
```

Do not change the models, trials, threshold, or dependencies. The earlier failed
runs logged F1 before serialization failed, so a metric alone does not prove
that a candidate has a usable model artifact. Leave those runs intact; if
selection chooses one and registration fails, inspect the selected run before
making any additional changes.

```bash
cd /root/code/fraud-detection
python3 -m py_compile src/tune.py src/select_model.py src/register.py src/report.py &&
make -n train-pipeline &&
make train-pipeline && echo "pipeline succeeded"
```

Confirm all five stages finish and `pipeline succeeded` prints. Compilation
checks syntax only; it does not validate the MLflow calls or artifact contents.
If a stage fails, capture the traceback before making further changes.

### 7. Check artifacts, trials, and registry aliases

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import json
import math
from pathlib import Path

from mlflow.tracking import MlflowClient

documents = {}
for name in ("validation_status", "selection", "training_report"):
    path = Path("reports") / f"{name}.json"
    documents[name] = json.loads(path.read_text())
    print(path, json.dumps(documents[name], indent=2))

report = documents["training_report"]
required = {"best_model", "best_params", "metrics", "total_trials", "validation_status"}
assert required <= report.keys(), "Report keys are missing"
assert report["validation_status"] == documents["validation_status"]["status"] == "ok"
assert type(report["total_trials"]) is int and report["total_trials"] >= 5
assert report["best_model"] == documents["selection"]["model_type"]
assert isinstance(report["best_params"], dict) and report["best_params"]
assert isinstance(report["metrics"], dict) and "f1_score" in report["metrics"]

client = MlflowClient(tracking_uri="http://localhost:5000")
experiment = client.get_experiment_by_name("fraud-detection-tuning")
assert experiment is not None, "Experiment missing"
trials = client.search_runs([experiment.experiment_id], max_results=1000)
assert len(trials) >= 5, "Fewer than five trial runs"
for trial in trials:
    assert math.isfinite(trial.data.metrics["f1_score"]), trial.info.run_id
print("Trial runs checked:", len(trials))

registered = client.get_registered_model("fraud-detector")
print("Registry aliases:", dict(registered.aliases))
assert "staging" in registered.aliases, "Staging alias missing"
assert "production" not in registered.aliases, "Unexpected production alias"
version = client.get_model_version_by_alias("fraud-detector", "staging")
print("Staging version:", version.version, "source:", version.source)
print("Release checklist passed")
EOF
```

This checks up to 1000 runs, well above the expected number for this lab. Keep
the actual observed count in the evidence rather than assuming every rerun
leaves exactly ten runs in total.

In **MLflow UI**, inspect `fraud-detection-tuning` for trial F1 metrics. Under
**Models**, open `fraud-detector` and confirm the version referenced by `staging`
has no `production` alias. An alias need not point to the numerically newest
version if other versions were created later.

Click the lab's **Verify** button. Useful screenshots are the model's alias
view and the completed report. Keep runs, models, aliases, and reports in place
for grading; no cleanup is required.

## Validation Evidence

The initial scaffold ran validation successfully on 200 rows, then selection
failed because tuning had not produced any candidates. After the Makefile edit,
the dry run listed validate, tune, select, register, and report in that order.
The three edited Python files passed compilation, but their final contents
had not yet been captured at that point.

Both subsequent pipeline attempts stopped at Optuna trial 0 while logging a
GradientBoosting model (`n_estimators=160`, `max_depth=7`). The traceback points
to `src/tune.py`, line 62:

```python
mlflow.sklearn.log_model(model, name="model")
```

MLflow's model-save validation rejected `sklearn.tree._tree.Tree` as an
untrusted type. The affected run IDs shown in the output are
`127b181971ae44b58fcf03f00e5d5b03` and `0a07621d716d430bb2f04178a3d33d6e`.
The pipeline exited with Make error 1 before selection, registration, or report
assembly could execute. Syntax checks alone do not establish that those stages
work, and a failed tuning run does not establish a usable model artifact.

The captured versions are MLflow `3.16.1`, scikit-learn `1.9.1`, and skops
`0.16.0`. The tuner source confirms the model is fitted locally before logging.
The user approved the one-call `skops_trusted_types` exception documented above,
beyond the original four-file scope. The subsequent run completed all 10
Optuna trials, confirming that the allowlist resolved the observed logging
failure for both model families. The user later confirmed the lab passed with
this workaround. Do not substitute model families, blindly trust every reported
type, downgrade dependencies, or delete failed runs to conceal the failure.

The best trial was RandomForest with `n_estimators=94`, `max_depth=5`, and
F1 `0.4653417818740399` (run `386283019b18471580267e80db497dac`). The pipeline
then stopped in `src/select_model.py` at the score lookup, which still read
`best["metrics.accuracy"]`, raising `KeyError: 'metrics.accuracy'`. This is the
original selector wiring fault, not a new serialization error. The torch local
version warnings did not stop tuning; model-environment recreation was not
tested.

After the guarded metric correction, running the selector alone succeeded and
wrote the following selection:

```json
{
    "run_id": "386283019b18471580267e80db497dac",
    "model_type": "RandomForest",
    "f1_score": 0.4653417818740399
}
```

The captured registry source contains the alias call using
`REGISTERED_MODEL_NAME`, `RELEASE_ALIAS`, and `version.version`, with
`RELEASE_ALIAS = "staging"`. Its print message still mentions the TODO; that
message is not evidence that the alias is missing. The captured report source
assembles all five required keys from the existing upstream variables. These
source checks were followed by a successful full pipeline run.

The final `make train-pipeline` completed all five stages and printed
`pipeline succeeded`. Selection chose run `2342a8ed91fd4446b17f3f2089ca3a3d`,
a RandomForest with the same best parameters and F1 as the earlier batch.
The generated training report was:

```json
{
    "best_model": "RandomForest",
    "best_params": {
        "n_estimators": "94",
        "max_depth": "5"
    },
    "metrics": {
        "f1_score": 0.4653417818740399
    },
    "total_trials": 22,
    "validation_status": "ok"
}
```

The parameter values are strings as returned by MLflow. The integer trial
count includes two failed logging attempts and two completed batches of ten
trials; it is not a count of successful models alone. Validation reported
200 rows with status `ok`, and selection wrote its JSON before registration.

MLflow registered `fraud-detector` version 1. Its warning about the run's
`model` artifact path was followed by successful registration through logged
model URI `models:/m-bbd2a4722ca44fbba617ec65f619e1d3`. The separate client
check resolved the alias and confirmed no `production` alias:

```text
Aliases: {'staging': '1'}
Staging version: 1
Registry check passed
```

The user-provided output establishes successful pipeline execution, report
contents, and registry alias checks with the approved trust workaround.
The user confirmed the lab verification passed. No screenshots were supplied;
the terminal output is the recorded evidence. Day 40 is completed.

## References

- [GNU Make recipes](https://www.gnu.org/software/make/manual/html_node/Recipes.html)
- [MLflow search runs](https://mlflow.org/docs/latest/python_api/mlflow.html#mlflow.search_runs)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [MLflow tracking client](https://mlflow.org/docs/latest/python_api/mlflow.client.html)
- [Optuna documentation](https://optuna.readthedocs.io/en/stable/)