# Day 028: Fix a Broken MLflow Project and Re-Run It

## Question

The xFusionCorp Industries ML platform team has packaged their training runs as **MLflow Projects** to facilitate the reproduction of these runs by any engineer using a single `mlflow run` command. A project has been pre-staged at `/root/code/trainer/`. However, the initial run since the lab startup has failed due to the MLproject command line not correctly invoking the trainer; it forwards an incorrectly named flag and omits several parameters required by `train.py`. Your task is to modify the MLproject command to ensure that all parameters are accurately passed to `train.py`. After implementing the necessary adjustments, please execute the project end-to-end twice to confirm that successful runs are recorded.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard; the `trainer` experiment already contains a **FAILED** run from the automated run that the lab startup triggered against the broken project.
2. `/root/code/trainer/` contains:

- `MLproject` – The project descriptor. Its `train` entry point declares four parameters (`n_estimators`, `max_depth`, `test_size`, `random_seed`), and its `command:` line invokes `train.py`.
- `train.py` – The trainer entry point. This file is correct and must not be modified; its argparse declares the authoritative flag names (`--n_estimators`, `--max_depth`, `--test_size`, `--random_seed`).
3. The fix is confined to `MLproject`. Two successful `mlflow run` invocations of the `train` entry point must then be recorded in the `trainer` experiment — one with `n_estimators=200` and `max_depth=10` supplied as explicit `-P` overrides, and one that lets both fall back to their declared defaults.
4. The end state must include:

- The `MLproject` command forwards every declared parameter (`n_estimators`, `max_depth`, `test_size`, `random_seed`) to `train.py` with flag names that match its argparse declarations.
- The `trainer` experiment contains at least two **FINISHED** runs whose `params.n_estimators` values differ (one at `200`, one at the default `100`), and the explicit run records `params.max_depth=10` (proving the `-P max_depth=10` override reaches `train.py`).
- The original **FAILED** run from the startup is still present – It must not be deleted, because the lab's diagnosis trail depends on it.

> The failed run's page in the MLflow UI and `/tmp/mlflow-run-initial.log` both carry the underlying error. Running `mlflow run .` manually from `/root/code/trainer` reproduces the same error directly in the terminal.

## Concepts

An MLflow Project uses an `MLproject` YAML descriptor to define entry points,
typed parameters, defaults, and commands. MLflow substitutes `{parameter}`
placeholders using defaults or `-P` overrides. Declaring a parameter does not
automatically forward it to a script: the command must pass the correct
argparse flag. Here `--n_est` is rejected, and three parameters are missing.
Fix the invocation, not the trainer.

## Follow the Steps

Run commands on **controlplane**. Keep the existing tracking server running.

### 1. Diagnose the startup failure

Open **MLflow UI** → **Model training** → **Experiments** → `trainer` and
inspect the existing **FAILED** run. Read the captured error and project files:

```bash
cd /root/code/trainer
cat /tmp/mlflow-run-initial.log
cat MLproject
cat train.py
export MLFLOW_TRACKING_URI=http://localhost:5000
```

The reference failure is `unrecognized arguments: --n_est 100`. The trainer
disables argparse abbreviation, so the exact flag `--n_estimators` is required.
Preserve `train.py`, the declared parameter defaults, and the original failed
run. Reproducing the failure manually is optional and creates another failed
run; reading the existing log is enough to diagnose it.

### 2. Repair only the command in MLproject

In the lab editor, replace the `train` entry point's broken `command:` block
with the following. Preserve its indentation under `train` (the example shows
the command block alone). This is YAML to save in `MLproject`, not a command
to paste into the terminal:

```yaml
command: >
  python train.py
  --n_estimators {n_estimators}
  --max_depth {max_depth}
  --test_size {test_size}
  --random_seed {random_seed}
```

YAML's `>` joins these lines into one shell command. Each declared parameter
now reaches the matching trainer flag. Do not edit the parameter declarations
or `train.py`.

### 3. Run with explicit overrides

```bash
cd /root/code/trainer
export MLFLOW_TRACKING_URI=http://localhost:5000
MLFLOW_EXPERIMENT_NAME=trainer mlflow run . -e train \
  -P n_estimators=200 -P max_depth=10 --env-manager=local
```

`.` selects the current project, `-e train` selects its entry point, and `-P`
overrides the named defaults. `--env-manager=local` uses the lab's existing
Python environment. The environment variables point MLflow at the existing
tracking server and `trainer` experiment.

### 4. Run with defaults

```bash
MLFLOW_EXPERIMENT_NAME=trainer mlflow run . -e train --env-manager=local
```

No `-P` options are supplied, so the project defaults apply:
`n_estimators=100` and `max_depth=5`. Run through MLflow Projects, not by calling
`train.py` directly: this tests the repaired parameter forwarding.

### 5. Verify the run history

Refresh the `trainer` experiment in **MLflow UI**. Confirm:

| Run | Status | n_estimators | max_depth |
| --- | --- | --- | --- |
| Original startup run | FAILED | Preserve existing values | Preserve existing values |
| Explicit overrides | FINISHED | 200 | 10 |
| Project defaults | FINISHED | 100 | 5 |

In this lab session, the final history has **four runs**, not three:

- The original startup failure, `legendary-jay-469`, remains present.
- `able-mole-114` is an extra successful direct `python train.py` execution
  with defaults (`100`, `5`). It was created when the YAML block was pasted
  into Bash: `python train.py` ran separately while the flag lines failed as
  shell commands. That invocation did not repair or test the MLflow Project.
- The two newer successful runs have Project sources and come from the
  explicit-override and default `mlflow run` invocations above.

The extra direct run can remain. The requirement is at least two finished
project runs, not exactly three runs in total.

[<img src="day28mlopsimage1.png" alt="MLflow trainer experiment run history retaining the failed startup run alongside successful runs." width="900">](day28mlopsimage1.png)

[<img src="day28mlopsimage2.png" alt="MLflow trainer run history showing four runs, including the extra direct trainer execution and two successful Project runs." width="900">](day28mlopsimage2.png)

Open each successful run and inspect its **Parameters**, including `test_size`
and `random_seed`, against the project declarations. Check the logged metrics
and model artifacts as well. In particular, verify `max_depth=10` in the
explicit run, not just the value shown in the launch command.

Do not delete the original failed run. Click the lab's **Verify** button after
confirming the history, and leave the project and server intact.

## Validation Evidence

The user confirmed the lab verification passed. The screenshots document the
four-run history: the preserved original failure, an extra direct trainer run,
and two finished Project runs. The run-list images do not show the parameter
values; the successful lab verification confirms the required end state,
including `n_estimators=200` and `max_depth=10` on the explicit run and
`n_estimators=100` on the default run. Day 28 is completed.

## References

- [MLflow Projects](https://mlflow.org/docs/latest/projects.html)
- [MLflow CLI](https://mlflow.org/docs/latest/cli.html)