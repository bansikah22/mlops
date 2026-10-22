# Day 017: Run and Compare DVC Experiments

## Question

The xFusionCorp Industries MLOps team needs every model training run to be reproducible, automatically tracked, and easy to compare so a chosen configuration can be promoted into version control. The fraud-detection pipeline is parameterized by `max_depth`, currently set shallow enough to underfit. Using DVC experiments, run three tracked experiments over different `max_depth` values, compare their recorded `f1_score` on the held-out test set, and promote the best-scoring run so its parameters, metrics, and model become the tracked workspace state.

A project exists at `/root/code/fraud-detection/` with a parameterised DVC pipeline already in place. `params.yaml` declares `n_estimators: 100` and `max_depth: 4`, and the baseline pipeline has been run once. `src/models/train.py` reads both parameters, trains the model, and evaluates it on the held-out test set, writing the real `accuracy` and `f1_score` to `metrics.json`. Do not modify the Python files.

Acceptance criteria:

- Three DVC experiments have been run, each with a different value for `max_depth` across a reasonable range (for example `2`, `6`, and `12`); each experiment retrains the model and produces a fresh `metrics.json`.
- The experiment with the highest `f1_score` is applied to the workspace, so its `max_depth`, `metrics.json`, and `models/model.pkl` become the tracked state.

> The DVC extension's **EXPERIMENTS** view (open the DVC panel from the Activity Bar) lists every experiment alongside its parameters and metrics, which is a convenient way to compare runs at a glance.

## Objective

Run three reproducible training experiments that differ only in `max_depth`,
compare their held-out F1 scores, and apply the best-scoring run.

## Concepts

- **DVC experiment:** a reproducible pipeline run recorded separately from a
  regular Git commit, with its parameters, metrics, and output hashes.
- **Hyperparameter:** a training setting selected before fitting. Here,
  `max_depth` limits how deep each Random Forest tree can grow.
- **Underfitting and overfitting:** a shallow tree may miss useful patterns;
  a very deep tree can learn noise. Compare values rather than assuming more
  depth is always better.
- **F1 score:** the harmonic mean of precision and recall for the positive
  fraud class. It is useful when positive examples are less common than
  negative examples.
- **Apply/promote:** `dvc exp apply` copies a selected experiment's parameters,
  metrics, lockfile, and model output into the workspace. Git then commits the
  small text state; DVC keeps the model binary in its cache and remote.

## Follow the Steps

### 1. Check the baseline

On controlplane, inspect the starting parameter and metric:

```bash
cd /root/code/fraud-detection
cat params.yaml
dvc metrics show
```

The baseline has `max_depth: 4`. Do not edit `src/models/train.py` or vary
`n_estimators`; each experiment will override only `max_depth`.

### 2. Run three experiments

Use `dvc exp run --set-param` for each candidate. DVC assigns a generated
experiment name and records its parameters, metrics, and model output:

```bash
dvc exp run --set-param max_depth=2
dvc exp run --set-param max_depth=6
dvc exp run --set-param max_depth=12
```

Each command should execute `train`; `process_data` and `split_data` should be
skipped because their inputs did not change. Confirm each run is tracked:

```bash
dvc exp show
```

### 3. Compare F1 scores

In the experiment table, compare the `f1_score` column and note the generated
name of the highest-scoring run. The provided successful run was:

| Experiment | `max_depth` | Accuracy | F1 score |
| --- | ---: | ---: | ---: |
| `dried-rick` | 12 | 0.7500 | 0.6795 |
| `tepid-farl` | 6 | 0.7450 | 0.6483 |
| `naive-wool` | 2 | 0.6000 | 0.2453 |

The best F1 is `0.6795` for `dried-rick`. The DVC extension's **EXPERIMENTS**
view shows the same parameters and metrics. For grader troubleshooting, this
command prints the experiment registry as JSON:

```bash
dvc exp show --json
```

The registry should contain at least three experiments.

### 4. Apply the best experiment

Use the experiment name from the **leftmost** table column:

```bash
dvc exp apply dried-rick
```

Do not use the MD5/content hashes shown in data columns; `dvc exp apply`
expects an experiment name or Git revision. For example, a hash associated
with `data/processed/clean_transactions.csv` is not an experiment ID.

### 5. Verify and submit

Confirm the applied run is now the workspace state and that the experiment
registry is still present:

```bash
cat params.yaml
cat metrics.json

test -s models/model.pkl && echo "promoted model exists"
dvc exp show --json
```

The workspace should have `max_depth: 12`, `accuracy: 0.75`, `f1_score: 0.6795`,
a nonempty `models/model.pkl`, and an up-to-date DVC status. Confirm the JSON
still lists at least three experiments, then press the lab's **Verify**
button. Do not create a new Git commit before verification; the grader checks
that the experiment records are still available. A `dvc push` is not required
unless a remote has been configured and the model must be shared.
## Validation Evidence

The user confirmed the reference workflow passed. The winning run was
`dried-rick` (`max_depth: 12`, F1 `0.6795`), and the workspace showed
`accuracy: 0.75`, `f1_score: 0.6795`, and an existing model artifact. The
solution now follows the concise run, compare, apply, and verify sequence.

## References

- [DVC experiments](https://dvc.org/doc/user-guide/experiment-management)
- [DVC exp run](https://dvc.org/doc/command-reference/exp/run)
- [DVC exp show](https://dvc.org/doc/command-reference/exp/show)
- [DVC exp diff](https://dvc.org/doc/command-reference/exp/diff)
- [DVC exp apply](https://dvc.org/doc/command-reference/exp/apply)