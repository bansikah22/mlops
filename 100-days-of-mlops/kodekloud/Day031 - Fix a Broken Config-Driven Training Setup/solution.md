# Day 031: Fix a Broken Config-Driven Training Setup

## Question

The xFusionCorp Industries ML platform team maintains a configuration-driven training pipeline that allows for hyperparameter adjustments without the need to modify Python code. A training scaffold is located at `/root/code/fraud-detection/`, with the trainer already set up. However, the YAML configuration is currently in a broken state, preventing the pipeline from running successfully. Your objective is to rectify the configuration so that one successful training run is recorded on the MLflow tracking server, and the trained model is saved within the project tree.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `fraud-detection` experiment already in place.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A pre-generated 200-row synthetic binary classification dataset (columns: `amount`, `hour`, `num_tx_past_day`, `is_fraud`).
- `src/models/train.py` – The config-driven trainer. This file is correct and must not be modified.
- `configs/train_config.yaml` – The project's training configuration.
- `models/` – Where the serialised model must land.
3. Run the trainer once against the scaffold as-is—`python src/models/train.py`—to see how it currently fails.
4. The end state must include:

- A successful training run printed to stdout.
- Exactly one new MLflow run in the `fraud-detection` experiment, with the estimator's hyperparameters logged as run parameters.
- A serialised model at `/root/code/fraud-detection/models/model.pkl` (absolute path, inside the project tree).

## Concepts

Config-driven training separates settings from Python code. The trainer reads
YAML, resolves an estimator through its allowed-class registry, and uses the
configured data, label column, and output path. A valid YAML document can still
contain incorrect values: the estimator name must match the registry, the
target must exist in the CSV, and the model must be saved to the required path.
This task repairs configuration, not model quality or trainer code.

## Follow the Steps

Run commands on **controlplane**. Keep the existing MLflow server running.

### 1. Observe the original failure

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
python src/models/train.py
```

Run the broken trainer once before editing. The reference scaffold reports an
unknown estimator or missing target column, depending on which validation runs
first. Note the actual error; do not modify `train.py` to bypass it.

[<img src="day31mlopsimage1.png" alt="Initial trainer failure reporting unknown estimator type RandomForest and listing supported class names." width="900">](day31mlopsimage1.png)

### 2. Inspect the config and trainer contract

```bash
cat configs/train_config.yaml
cat src/models/train.py
head -5 data/train.csv
```

The trainer uses `yaml.safe_load` and an `ESTIMATOR_REGISTRY` accepting the
full class names `RandomForestClassifier`, `GradientBoostingClassifier`, and
`LogisticRegression`. The CSV's label column is `is_fraud`.

[<img src="day31mlopsimage2.png" alt="Terminal inspection showing CSV columns amount, hour, num_tx_past_day, and is_fraud." width="900">](day31mlopsimage2.png)

The registry lists what the trainer can construct, not what the grader accepts.
The grader explicitly requires `model.type: RandomForestClassifier` for this
exercise. Do not substitute `LogisticRegression` or another estimator.

### 3. Correct three existing YAML values

Open `/root/code/fraud-detection/configs/train_config.yaml` in the lab editor.
Use this complete corrected configuration:

```yaml
model:
  type: RandomForestClassifier
  n_estimators: 100
  max_depth: 5
  random_state: 42

data:
  train_path: /root/code/fraud-detection/data/train.csv
  target_column: is_fraud

output:
  model_path: /root/code/fraud-detection/models/model.pkl

mlflow:
  tracking_uri: http://localhost:5000
  experiment_name: fraud-detection
```

Only `model.type`, `data.target_column`, and `output.model_path` change from
the supplied scaffold. The hyperparameters, dataset path, and MLflow settings
remain unchanged. Save the YAML in the editor; do not paste it into Bash or
modify `train.py`.

### 4. Run the repaired trainer once

```bash
cd /root/code/fraud-detection
python src/models/train.py
```

Expect `accuracy=...`, `f1_score=...`, and a message that the model was saved to
`/root/code/fraud-detection/models/model.pkl`. After a successful run, do not
rerun training for verification: the task requires exactly one new MLflow run.
Use the read-only checks below instead.

#### Known lab-environment blocker

In the recorded attempt, MLflow `3.16.1`, scikit-learn `1.9.1`, and skops
`0.16.0` failed at `mlflow.sklearn.log_model(model, name="model")` with:

```text
UntrustedTypesFoundException: Untrusted types found in the file: ['sklearn.tree._tree.Tree'].
```

The trainer saves the local joblib file before this call, so that file may
exist even though the MLflow run is FAILED. Its existence alone is not success.
The supplied trainer does not expose a YAML setting for MLflow serialization
or `skops_trusted_types`; adding those under `model` would instead pass them
to the estimator constructor.

If this error recurs, stop and retain the traceback, package versions, and
run ID for a KodeKloud review/support request. Do not modify the protected
trainer, bypass skops checks, downgrade dependencies, or substitute another
estimator as a purported config-only repair. A supported environment fix is
not yet verified. Resetting the lab can clear the run history, but does not
guarantee different dependency behavior.

[<img src="day31mlopsimage3.png" alt="MLflow fraud-detection experiment showing funny-sloth-281 with failed status." width="900">](day31mlopsimage3.png)

### 5. Verify the model and MLflow run

```bash
test -s /root/code/fraud-detection/models/model.pkl && \
  ls -lh /root/code/fraud-detection/models/model.pkl
```

Open **MLflow UI** → **Model training** → **Experiments** → `fraud-detection`.
Confirm exactly one new run is present and **FINISHED**, then inspect:

- **Parameters:** `model_type=RandomForestClassifier`, `n_estimators=100`,
  `max_depth=5`, and `random_state=42` for the reference config.
- **Metrics:** `accuracy` and `f1_score`, matching the training output.
- **Artifacts / logged model:** the model descriptor, serialized estimator,
  and dependency metadata.

The local model file is a separate required output; a visible MLflow artifact
alone does not confirm that the file was saved inside the project tree.

Click the lab's **Verify** button after checking the run and local model file.
Keep the server, config, and model in place.

## Validation Evidence

The user confirmed the final lab verification passed. Day 31 is completed.
The retained screenshots document earlier diagnostic steps, not the final
passing state. No screenshot of the final successful verification was supplied.

An earlier attempt with the corrected Random Forest configuration failed
during MLflow's skops serialization check for `sklearn.tree._tree.Tree`.
A suggested LogisticRegression workaround was incorrect for this exercise
and was rejected by the grader:

```text
model.type must be 'RandomForestClassifier' (the full sklearn class name). Found 'LogisticRegression'.
```

The intended configuration above remains RandomForestClassifier. Screenshots
of the rejected LogisticRegression run have been omitted from the walkthrough
to avoid presenting that run as the successful solution. The exact resolution
of the earlier serialization issue was not provided; the lab pass does not
establish a reproducible fix for that environment-specific error.

## References

- [scikit-learn RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [PyYAML documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [MLflow logging API](https://mlflow.org/docs/latest/python_api/mlflow.html)