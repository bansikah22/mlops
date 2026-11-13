# Day 037: Fix a Four-Stage Training Pipeline's Inter-Stage Wiring

## Question

The xFusionCorp Industries ML platform team operates a fraud-detection training process structured as a four-stage pipeline: preprocess, featurize, train, and evaluate. This pipeline is managed by a single Python script that consolidates the entire run into one MLflow execution. However, two critical issues need to be addressed.

First, the stage chain is incorrectly configured, resulting in two stages reading from the incorrect upstream source. As a consequence, the preprocess and featurize stages do not successfully transmit their outputs to the model, despite the pipeline indicating a successful run.

Second, the orchestrator currently fails to log the run; neither the pipeline's configuration nor its final metrics are recorded in MLflow.

Your task is to identify and rectify the miswiring in the stage chain and to enhance the orchestrator, ensuring that a single MLflow run accurately captures the parameters of the pipeline and its evaluation metrics.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `training-pipeline` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/raw/train.csv` – The same 200-row synthetic binary-classification dataset the rest of the Training section uses (imbalanced roughly 70 / 30).
- `configs/pipeline_config.yaml` – Declares the data paths, model hyperparameters, output paths, and MLflow settings every stage consumes. Correct and must remain intact.
- `src/preprocess.py`, `src/featurize.py`, `src/train.py`, `src/evaluate.py` – The four pipeline stages. `preprocess.py` drops negligible-amount rows (`amount < 50`) and duplicates before writing the processed CSV. The four stages are wired through the config's `data:` paths.
- `run_pipeline.py` – The orchestrator that executes the four stages in order under a single MLflow run. The stage-execution loop and fail-fast handling are wired; two tracking steps (logging the config parameters and the final metrics) are marked `TODO` for you to complete.
3. Run the orchestrator once against the scaffold as-is—`python run_pipeline.py`—then inspect the row counts of the intermediate CSVs under `data/` to see where the stage chain diverges (the pipeline reports success even though outputs do not flow through).
4. The end state must include:

- The row count of `data/features/features.csv` equals the row count of `data/processed/train_clean.csv` and is strictly less than the 200-row raw CSV.
- The training stage consumes the feature matrix — the engineered `amount_log` column produced by featurize is present in the training data (and in the persisted held-out set), not the pre-featurize processed data.
- `models/model.pkl` and `reports/evaluation.json` are written and the report carries `accuracy`, `f1`, and `roc_auc` as numeric values.
- Exactly one MLflow run exists in the `training-pipeline` experiment, carrying `params.model_type`, `params.n_estimators`, `params.max_depth`, and the three evaluation metrics.

## Concepts

A multi-stage pipeline is a dataflow: each stage should consume the output of
its immediate predecessor. Here preprocess filters the raw rows, featurize
adds `amount_log`, train fits on those features and persists the held-out set,
and evaluate produces metrics. A wrong input path can let every script finish
while silently skipping upstream transformations.

The orchestrator owns the end-to-end MLflow run. It should log the config's
model parameters once and the final evaluation metrics once, while keeping
stage subprocesses in order and failing fast on errors.

## Follow the Steps

Run commands on **controlplane**. Preserve `configs/pipeline_config.yaml` and
the four stage scripts; correct only the two stage input paths and the two
orchestrator TODOs.

### 1. Confirm the starting state and read the code

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
cat configs/pipeline_config.yaml
grep -n 'config\[' src/preprocess.py src/featurize.py src/train.py src/evaluate.py
cat run_pipeline.py
```

The `grep` lists which config key each stage reads. Each stage should read its
predecessor's output: featurize reads `processed_path`, and train reads
`features_path`. In the recorded first attempt, featurize read `raw_path` and
train read `processed_path`.

The task suggests running the orchestrator once before editing. Every run of
`run_pipeline.py` creates an MLflow run, and the end state requires exactly one
run in `training-pipeline`, so this walkthrough diagnoses from the code and
runs the orchestrator once, after the fixes. The draft run in the first attempt
showed the same fault:

```text
[preprocess] raw_rows=200 -> processed_rows=192  (8 dropped)
[featurize] input=data/raw/train.csv  rows=200  columns=5
[train] rows=192  model_saved=models/model.pkl
```

The processed CSV had 193 lines, the features CSV had 201 (the raw count), and
`data/features/test_set.csv` had no `amount_log` column.

### 2. Wire featurize to the preprocess output

Open `src/featurize.py`. Change its input path to read `processed_path` from
the existing configuration:

```python
input_path = config["data"]["processed_path"]
```

Do not edit `pipeline_config.yaml`; its paths are already correct.

### 3. Wire train to the feature output

Open `src/train.py`. Change its data path assignment to use the featurized
matrix:

```python
features_path = config["data"]["features_path"]
```

This ensures training and the persisted held-out set include `amount_log`.

### 4. Log pipeline parameters in the orchestrator

Open `run_pipeline.py`. Inside the existing `with mlflow.start_run(...)` block,
replace TODO 1 with:

```python
        mlflow.log_param("model_type", config["model"]["type"])
        mlflow.log_param("n_estimators", config["model"]["n_estimators"])
        mlflow.log_param("max_depth", config["model"]["max_depth"])
```

Keep the stage loop and fail-fast logic unchanged.

### 5. Log evaluation metrics in the same run

After the stage loop completes, replace TODO 2 with:

```python
        with open(config["output"]["report_path"]) as f:
            metrics = json.load(f)
        for key, value in metrics.items():
            mlflow.log_metric(key, value)
```

Confirm `json` is already imported, and preserve the existing run context so
the parameters and metrics belong to one pipeline run. Save the edits.

#### Apply steps 2 to 5 with one script

The four edits can be made together. The script changes a line only if it finds
exactly one match, so it stops with an error on a different or already-fixed
file instead of editing blindly:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import pathlib

def swap(path, old, new):
    p = pathlib.Path(path)
    text = p.read_text()
    assert text.count(old) == 1, f"{path}: expected exactly one match for: {old.strip()}"
    p.write_text(text.replace(old, new))

swap("src/featurize.py",
     'input_path = config["data"]["raw_path"]',
     'input_path = config["data"]["processed_path"]')
swap("src/train.py",
     'features_path = config["data"]["processed_path"]',
     'features_path = config["data"]["features_path"]')
swap("run_pipeline.py",
     '        # config["model"]["max_depth"] as "max_depth".\n',
     '        # config["model"]["max_depth"] as "max_depth".\n'
     '        mlflow.log_param("model_type", config["model"]["type"])\n'
     '        mlflow.log_param("n_estimators", config["model"]["n_estimators"])\n'
     '        mlflow.log_param("max_depth", config["model"]["max_depth"])\n')
swap("run_pipeline.py",
     "        # pipeline's final results are captured in the same run as its params.\n",
     "        # pipeline's final results are captured in the same run as its params.\n"
     '        with open(config["output"]["report_path"]) as f:\n'
     "            metrics = json.load(f)\n"
     "        for key, value in metrics.items():\n"
     "            mlflow.log_metric(key, value)\n")
print("all four edits applied")
EOF
python3 -m py_compile run_pipeline.py src/featurize.py src/train.py && echo compiles
grep -n 'processed_path\|features_path' src/featurize.py src/train.py
```

Before running the pipeline, check that `featurize.py` reads `processed_path`
and `train.py` reads `features_path` (line 25 of `train.py` should read
`config["data"]["features_path"]`). In the recorded attempt `train.py` was left
unchanged, so the held-out `test_set.csv` had no `amount_log` and the metrics
matched the draft's. Running the orchestrator adds an MLflow run, so confirm
the edits first.

Run it once. It was tested on copies of the scaffold's `run_pipeline.py` and
the two stage lines, where it produced only the edits above.

### 6. Run the fixed pipeline and inspect data flow

```bash
cd /root/code/fraud-detection
python3 run_pipeline.py
wc -l data/processed/train_clean.csv data/features/features.csv
head -1 data/features/features.csv
head -1 data/features/test_set.csv
```

The processed and features row counts should match and both be less than the
raw dataset's 200 data rows. Both feature headers should include `amount_log`.
Confirm the run reports success and writes the outputs:

```bash
ls -l models/model.pkl reports/evaluation.json
cat reports/evaluation.json
```

The report should contain numeric `accuracy`, `f1`, and `roc_auc` values.

### 7. Verify the MLflow run

Open **MLflow UI** → **Model training** → **Experiments** →
`training-pipeline`. Confirm exactly one run named `full-pipeline`, with
`model_type`, `n_estimators`, and `max_depth` under Parameters and `accuracy`,
`f1`, and `roc_auc` under Metrics. Run `run_pipeline.py` only once after all
four edits, since each execution adds a run; an earlier execution of the draft
would leave a second run, and runs should not be deleted without checking what
the lab expects.

Click the lab's **Verify** button after the feature-flow, output files, and
MLflow run are confirmed.

[<img src="results.png" alt="MLflow full-pipeline run, Finished, with model_type RandomForestClassifier, n_estimators 100, max_depth 10, and accuracy 0.637931, f1 0.461538, roc_auc 0.595139." width="900">](results.png)

The screenshot shows run `4388670404b242f580792bcd2617e705` finished with the
three logged parameters and the three evaluation metrics. It shows one run's
page, not the experiment's run list.

## Validation Evidence

The user confirmed the lab verification passed. The final pipeline output showed
processed and features CSVs both at 193 lines (192 data rows), and `amount_log`
in both the features CSV and `data/features/test_set.csv`. `evaluation.json` held
`accuracy 0.637931`, `f1 0.461538`, and `roc_auc 0.595139`, which match the
run in the screenshot.

The recorded session needed a correction. The first orchestrator run completed
and logged params and metrics, but `train.py` was still reading `processed_path`,
so `test_set.csv` lacked `amount_log`. After fixing `train.py` and rerunning, the
experiment held two runs. The first, `15d7062c28d8429f9e6ca895ce56a45d`, came
from the broken wiring and was deleted in the MLflow UI, leaving one run, and
the lab then passed. Whether the grader would also have accepted both runs was
not tested. Day 37 is completed.

## References

- [MLflow logging API](https://mlflow.org/docs/latest/python_api/mlflow.html)
- [scikit-learn pipelines and composition](https://scikit-learn.org/stable/modules/compose.html)
- [PyYAML documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)