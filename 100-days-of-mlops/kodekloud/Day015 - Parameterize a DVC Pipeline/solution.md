# Day 015: Parameterize a DVC Pipeline

## Question

The xFusionCorp Industries ML team manages model hyperparameters using `params.yaml`, enabling experiments to be conducted without altering the code. In the fraud-detection project, the `train` stage retrieves the `n_estimators` parameter from `params.yaml`, but this parameter is not declared to DVC, which means that changing its value does not initiate retraining. Integrate the parameter into the pipeline and illustrate the concept of parameter-driven reproducibility.

A project exists at `/root/code/fraud-detection/` with a three-stage DVC pipeline (`process_data`, `split_data`, `train`) and a `params.yaml` declaring `n_estimators: 100`. `src/models/train.py` already reads `n_estimators` from `params.yaml`. Do not modify the Python files.

The `train` stage in `dvc.yaml` currently has no `params:` section, so DVC does not track `n_estimators` — changing it would not re-run the stage.

Acceptance criteria:

- The `train` stage in `dvc.yaml` lists `n_estimators` under a `params:` section, and the pipeline has been reproduced.
- Parameter-driven retraining is demonstrated: with `n_estimators` changed to a different value (for example `200`), re-running the pipeline re-executes only the `train` stage, records the new value in `dvc.lock`, and regenerates `models/model.pkl`.

> `dvc params diff` reports changes to the tracked parameter values across Git commits, which is useful when comparing experiments.

## Objective

Declare the training parameter, reproduce a baseline at 100 trees, then change
the parameter to 200 and demonstrate that DVC reruns only training.

## Tools and Flow

- **DVC:** tracks `n_estimators` using the training stage's `params` list.
  Unqualified parameter names are read from `params.yaml` by default.
- **PyYAML:** the supplied training script calls `yaml.safe_load` to read the
  parameter file. Reading it in Python does not automatically register it as
  a DVC dependency.
- **pandas:** cleans duplicates and missing rows upstream. Training drops
  `is_fraud`, `transaction_id`, and `merchant` from the features and one-hot
  encodes `category` using `get_dummies`; `is_fraud` is the target.
- **scikit-learn:** splits the data with `test_size=0.2` and `random_state=42`,
  then trains `RandomForestClassifier`. `n_estimators` controls the number of
  trees, and the classifier also uses `random_state=42`.
- **joblib:** `joblib.dump` writes the trained estimator to `models/model.pkl`.
- **dvc.lock:** records the parameter value, command, dependencies, and output
  hashes used by the reproduced stage. DVC writes this file automatically.

```text
raw transactions -> process_data -> cleaned transactions
    -> split_data -> train.csv + test.csv
train.csv + src/models/train.py + params.yaml:n_estimators
    -> train -> models/model.pkl
```

Only `train` consumes `n_estimators`, so changing it should not invalidate
processing or splitting. Both stages remain unchanged in this exercise.

## Declare the Parameter

On controlplane, edit `/root/code/fraud-detection/dvc.yaml`. Add `params` at
the same indentation as `cmd`, `deps`, and `outs` within `train`. The complete
pipeline should be:

```yaml
stages:
  process_data:
    cmd: python3 src/data/process_data.py
    deps:
      - data/raw/transactions.csv
      - src/data/process_data.py
    outs:
      - data/processed/clean_transactions.csv

  split_data:
    cmd: python3 src/data/split_data.py
    deps:
      - data/processed/clean_transactions.csv
      - src/data/split_data.py
    outs:
      - data/processed/train.csv
      - data/processed/test.csv

  train:
    cmd: python3 src/models/train.py
    deps:
      - data/processed/train.csv
      - src/models/train.py
    params:
      - n_estimators
    outs:
      - models/model.pkl
```

Do not modify the Python files or add the parameter to upstream stages.

## Reproduce the Baseline

Keep `params.yaml` at `n_estimators: 100` for this first run:

```bash
cd /root/code/fraud-detection
cat params.yaml
dvc repro
cat dvc.lock
dvc status
```

[<img src="day-15-mlops-image1.png" alt="Training stage declares n_estimators, the baseline lockfile records 100, and DVC reports the pipeline is up to date." width="900">](day-15-mlops-image1.png)

The baseline capture shows `n_estimators` declared under the training stage's
`params` list and locked at 100. The model size is 69,497 bytes, and DVC
reports `Data and pipelines are up to date.`

Confirm `dvc.lock` records `n_estimators: 100` under the training stage's
`params` entry for `params.yaml`. On the first reproduction, upstream stages
may run if they have not yet been reproduced; that does not invalidate the
experiment. Establish this up-to-date baseline before changing the parameter.

## Change the Parameter and Retrain

Change the existing parameter from 100 to 200, then reproduce normally:

```bash
cd /root/code/fraud-detection
sed -i 's/^n_estimators: 100$/n_estimators: 200/' params.yaml
cat params.yaml
dvc repro
```

Before running reproduction, verify the displayed parameter is 200. The
`sed -i` syntax above is for the Linux controlplane, not macOS.

Expected results for this second run:

- `process_data` and `split_data` are unchanged and skipped.
- DVC executes `python3 src/models/train.py`.
- Training prints `Trained RandomForestClassifier with n_estimators=200`.
- DVC regenerates `models/model.pkl` and updates `dvc.lock`.

Do not use `dvc repro --force`, delete outputs, or edit the scripts to trigger
the second run: that would not demonstrate parameter-driven invalidation.

## Verify

```bash
cat params.yaml
cat dvc.lock
test -s models/model.pkl && echo "trained model exists and is nonempty"
dvc status
git diff -- src/data/process_data.py src/data/split_data.py src/models/train.py
```

[<img src="day-15-mlops-image2.png" alt="Updated lockfile records n_estimators at 200 with a changed model hash, a nonempty model artifact, and an up-to-date pipeline." width="900">](day-15-mlops-image2.png)

The verification capture records `n_estimators: 200` and a different model
hash from the baseline. The model size is now 139,097 bytes, the nonempty-file
check succeeds, and DVC again reports `Data and pipelines are up to date.`
These results show the model artifact changed after the parameter update.

The training stage's lockfile entry must now include:

```yaml
params:
  params.yaml:
    n_estimators: 200
```

This is an excerpt from the generated lockfile, not content to write manually.
Confirm `dvc status` reports `Data and pipelines are up to date.` and the
Python-file diff is empty. Together with the second run's training output,
these checks demonstrate the model was regenerated for the tracked parameter.

Leave the parameter at 200 and keep the regenerated model and lockfile.
No Git commit or remote push is required by the stated acceptance criteria.

## Comparing Experiments

`dvc params diff` compares tracked parameter values, by default between the
last Git commit and the workspace. If parameter files are committed for each
experiment, `dvc params diff <baseline-commit> <experiment-commit>` compares
those revisions. This is optional: it does not replace reproducing the
pipeline and inspecting `dvc.lock` for this lab.

## Validation Evidence

The user confirmed the lab passed. The screenshots above record the declared
parameter, the baseline locked value of 100, and the updated value of 200
with a changed model artifact and clean DVC status. The screenshots capture
the resulting states; the stage-skipping messages are not visible in these
captures.

## References

- [DVC pipeline parameters](https://dvc.org/doc/user-guide/project-structure/dvcyaml-files#params)
- [DVC repro](https://dvc.org/doc/command-reference/repro)
- [DVC params diff](https://dvc.org/doc/command-reference/params/diff)
- [scikit-learn RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [joblib.dump](https://joblib.readthedocs.io/en/latest/generated/joblib.dump.html)