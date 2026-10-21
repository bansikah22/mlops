# Day 016: Track ML Metrics with DVC

## Question

After training a model, the xFusionCorp Industries ML team requires DVC to surface model metrics through `dvc metrics show`. Although the fraud-detection pipeline successfully trains a model and generates a `metrics.json` file, DVC currently does not recognize this file as a metric. Ensure that the `metrics.json` file is properly configured to be recognized by DVC.

A project exists at `/root/code/fraud-detection/` with a three-stage DVC pipeline (`process_data`, `split_data`, `train`). The `train` stage runs `src/models/train.py`, which writes the model to `models/model.pkl` and metrics to `metrics.json`. Do not modify the Python files.

Acceptance criteria:

- The `train` stage in `dvc.yaml` declares `metrics.json` as a DVC metric output rather than a regular file output, with `cache: false` so the JSON lives in Git for diff history rather than in the DVC cache.
- The pipeline has been reproduced so the metric registration takes effect, and `dvc metrics show` reports the `accuracy` and `f1_score` values from `metrics.json`.

> Tip: once the metric is registered, `dvc metrics diff` compares its values across Git commits, which is useful when iterating on the model.

## Objective

Register the training script's existing `metrics.json` output as a DVC metric,
keep it in Git rather than the DVC cache, and expose its metric values through
DVC's metrics commands.

## Tools and Flow

- **DVC pipelines:** the training stage still declares `models/model.pkl` as a
  regular cached output, but declares `metrics.json` separately as a metric.
- **DVC metrics:** `dvc metrics show` reads the registered JSON and displays
  its keys and values; `dvc metrics diff` can compare committed versions.
- **Git:** stores the metric JSON because `cache: false` disables DVC caching
  for this metric output. This allows Git-based metric history and comparisons.
- **Python training script:** already writes the model and metrics. Its code is
  unchanged; this task updates only the DVC pipeline definition.

```text
train.csv + train.py
    -> train stage
    -> models/model.pkl (DVC-cached output)
    -> metrics.json (DVC metric, stored in Git with cache: false)
    -> dvc metrics show / dvc metrics diff
```

Metrics are distinct from ordinary outputs: they are small, human-readable
values intended for inspection and comparison. Declaring the JSON under
`outs` alone does not register its contents with DVC's metrics commands.

## Register the Metric

On controlplane, edit `/root/code/fraud-detection/dvc.yaml`. In the `train`
stage, keep `models/model.pkl` under `outs` and add `metrics.json` under a
separate `metrics` section:

```yaml
stages:
  train:
    cmd: python3 src/models/train.py
    deps:
      - data/processed/train.csv
      - src/models/train.py
    params:
      - n_estimators
    outs:
      - models/model.pkl
    metrics:
      - metrics.json:
          cache: false
```

Preserve the existing `process_data` and `split_data` stage definitions. If
`metrics.json` currently appears under `outs`, remove that entry so it is
registered as a metric only. Do not change the Python files.

## Create the Parameter File

The train stage declares `n_estimators`, so that key must exist at the
top level of `params.yaml`. Check whether the file exists:

```bash
cd /root/code/fraud-detection
ls -l params.yaml
```

If it is missing, create it with the baseline value the training script
expects:

```bash
printf 'n_estimators: 100\n' > params.yaml
```

If `params.yaml` already exists, preserve its other settings and add
`n_estimators: 100` as a top-level entry only if the key is absent. Verify
the file before reproducing:

```bash
cat -n params.yaml
```

## Reproduce the Pipeline

Reproduce from the repository root so DVC reruns the changed training stage
and registers the metric output:

```bash
cd /root/code/fraud-detection
dvc repro
```

The training script writes `metrics.json`; DVC then treats it as a metric
instead of a regular cached output.

### If DVC Reports a Missing Parameter

An error such as `Parameters 'n_estimators' are missing from 'params.yaml'`
means the train-stage declaration is being read, but DVC cannot find that key
at the top level of `params.yaml`. It does not indicate a problem with the
`metrics` stanza. Inspect the file before editing it:

```bash
cd /root/code/fraud-detection
cat -n params.yaml
```

Ensure it contains this top-level entry, preserving any other parameters:

```yaml
n_estimators: 100
```

If the key is absent, add it at the top level of `params.yaml`; do not replace
the whole file if it contains other settings. Then retry:

```bash
dvc repro
```

If `params.yaml` does not exist at all, create it with the required parameter
using the command in [Create the Parameter File](#create-the-parameter-file)
before reproducing.

In the reported failure, `process_data` and `split_data` completed and DVC
updated `dvc.lock` before it stopped at `train`. After restoring the key,
DVC should reuse the up-to-date upstream stages and run training.

## Verify

```bash
cat metrics.json
```

[<img src="day-16-mlops-image1.png" alt="metrics.json contains accuracy and f1_score, both with value 1.0." width="900">](day-16-mlops-image1.png)

Then verify that DVC recognizes the metric and the pipeline is current:

```bash
dvc metrics show
dvc status
git check-ignore -v metrics.json || echo "metrics.json is not ignored by Git"
git diff -- src/models/train.py
```

[<img src="day-16-mlops-image2.png" alt="DVC metrics show reports accuracy and f1_score as 1.0, status is up to date, and metrics.json is not ignored by Git." width="900">](day-16-mlops-image2.png)

Confirm that `metrics.json` contains `accuracy` and `f1_score`, and that
`dvc metrics show` reports both values. `dvc status` should report that the
data and pipelines are up to date. The Git diff for the Python script must be
empty, and `metrics.json` should not be ignored by Git because `cache: false`
keeps this metric in the Git working tree.

The `dvc.yaml` stanza must contain `metrics.json` only under `metrics`, with
`cache: false`; `models/model.pkl` remains under `outs`.

## Metrics Diff Note

`dvc metrics diff` compares metric values between Git revisions; running
experiments and comparing their results is covered in Day 17. In this
validation, the two inspected commits contain the same `accuracy` and
`f1_score` values, so the revision comparison produced no output. DVC compares
metric values, not parameters or model files.

[<img src="day-16-mlops-image3.png" alt="The inspected Git commits both contain metrics.json with accuracy and f1_score equal to 1.0." width="900">](day-16-mlops-image3.png)

## Validation Evidence

The screenshots above show the metric JSON, DVC's reported values and
up-to-date status, and the identical metric values in the inspected commits.

## References

- [DVC metrics](https://dvc.org/doc/user-guide/experiment-management/metrics)
- [DVC pipeline metrics](https://dvc.org/doc/user-guide/project-structure/dvcyaml-files#metrics)
- [DVC metrics show](https://dvc.org/doc/command-reference/metrics/show)
- [DVC metrics diff](https://dvc.org/doc/command-reference/metrics/diff)
- [DVC repro](https://dvc.org/doc/command-reference/repro)