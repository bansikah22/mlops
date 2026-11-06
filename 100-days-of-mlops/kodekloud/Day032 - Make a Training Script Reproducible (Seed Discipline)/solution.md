# Day 032: Make a Training Script Reproducible (Seed Discipline)

## Question

The xFusionCorp Industries ML platform team's audit pipeline relies on run-to-run reproducibility, meaning that identical code and data must yield identical metrics. Currently, the fraud-detection trainer located at `/root/code/fraud-detection/src/models/train.py` does not uphold this guarantee, as consecutive runs on the same dataset produce varying accuracy and F1 values. Your objective is to modify the trainer to ensure it is deterministic, enabling the successful execution of the `check_determinism.sh` probe.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `fraud-detection-repro` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A pre-generated 200-row synthetic binary classification dataset. The same file is read by both runs.
- `src/models/train.py` – The trainer (non-deterministic on purpose). This is the only file that needs to change.
- `check_determinism.sh` – Executable probe that runs the trainer three times, writes `reports/metrics_run_1.json`, `reports/metrics_run_2.json`, and `reports/metrics_run_3.json`, and `diff`s each adjacent pair. Exits `0` only when all three JSON files are byte-identical.
- `models/` – Where each run persists its serialised model.
- `reports/` – Where each run writes its metrics JSON.
3. Run `./check_determinism.sh` against the scaffold as-is to see it fail and diff the runs that diverge.
4. The end state must include:

- `check_determinism.sh` exits with status `0`.
- At least two runs exist in the `fraud-detection-repro` experiment, named `repro-run-1` and `repro-run-2`, with identical `metrics.accuracy` and `metrics.f1_score` values (to at least six decimal places).
- All three probe runs produce byte-identical metrics JSON files at `reports/metrics_run_1.json`, `reports/metrics_run_2.json`, and `reports/metrics_run_3.json` – Covering `accuracy`, `f1_score`, and the model's `feature_importances`.

> Only `train.py` needs to change. The probe, the dataset, and the MLflow wiring are all correct and must not be modified.

## Concepts

A run is reproducible when the same code and data give the same output. The
usual enemy is unseeded randomness: scikit-learn draws from a random stream
whenever it shuffles, samples, or picks features. Passing `random_state` pins
each stream. In this trainer two operations are random:

- `train_test_split` shuffles rows into train and test sets.
- `RandomForestClassifier` bootstraps rows and samples features per split.

Seeding only one leaves the other drifting, so every random call needs a seed.
The value `42` is a convention; any fixed integer works.

## Follow the Steps

Run commands on **controlplane**. The only change is adding `random_state=42`
to two calls in `train.py`; leave the probe, dataset, and MLflow wiring
unchanged.

### 1. Confirm the server and observe the failure

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
./check_determinism.sh
```

The probe runs the trainer three times and diffs adjacent metrics files. It
should end with a failure message and diffs in `accuracy`, `f1_score`, and
`feature_importances`. Note that this failing probe also creates runs in
`fraud-detection-repro`.

If the probe instead stops at the first run with
`UntrustedTypesFoundException`, see Troubleshooting below.

### 2. Find every random call

```bash
cat src/models/train.py
```

Look for `train_test_split(...)` and `RandomForestClassifier(...)`, neither
of which pins `random_state`. Also check for any other randomized call, such
as shuffling or sampling, and seed it the same way.

### 3. Add `random_state` to both calls

The two unseeded calls in `src/models/train.py` are:

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y
)

model = RandomForestClassifier(n_estimators=100, max_depth=5)
```

Add `random_state=42` to both with these commands:

```bash
cd /root/code/fraud-detection
sed -i \
  -e 's/test_size=0.2, stratify=y$/test_size=0.2, stratify=y, random_state=42/' \
  -e 's/RandomForestClassifier(n_estimators=100, max_depth=5)/RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)/' \
  src/models/train.py
grep -n 'random_state' src/models/train.py
```

The `grep` should print exactly two lines, one for each call. Nothing else in
the file changes. Editing the two lines by hand gives the same result.

### 4. Re-run the probe

```bash
cd /root/code/fraud-detection
./check_determinism.sh
echo "exit=$?"
```

Expect a success message and `exit=0`.

### 5. Verify in the MLflow UI

Open **MLflow UI** → **Model training** → **Experiments** →
`fraud-detection-repro`. Find the newest `repro-run-1`, `repro-run-2`, and
`repro-run-3` runs and confirm their `accuracy` and `f1_score` match to six
decimal places. Earlier runs from the failing probe differ and may also carry
these names; compare the most recent three.

Click the lab's **Verify** button after the probe passes.

## Troubleshooting: skops `UntrustedTypesFoundException`

On one lab session the probe stopped at `repro-run-1` and printed
`FAIL: first run errored out` with:

```text
UntrustedTypesFoundException: Untrusted types found in the file: ['sklearn.tree._tree.Tree'].
```

It is raised inside `mlflow.sklearn.log_model`, before any metrics are compared,
so seeding does not cause or cure it. With scikit-learn `1.9.1` and skops
`0.16.0` (the lab's versions) it reproduces locally for any RandomForest: skops
flags only `sklearn.tree._tree.Tree` and loads the model once that type is
trusted. Each failed attempt leaves another failed `repro-run-1` in the
experiment.

The seeds were applied identically in every attempt. The probe passed on a
retry with a fresh lab session using **only** the two `random_state=42`
changes, so the error was environmental. Do not add `skops_trusted_types` or
other changes to `log_model` as a workaround; that was not needed and was not
tested with MLflow. If it recurs, start a fresh lab session and re-apply step 3.

## Validation Evidence

The user confirmed the final lab verification passed with only the two
`random_state=42` changes. After applying them, the `grep` showed seeds on the
split and the estimator, and the probe ran against the seeded `train.py`. No
passing probe output, run IDs, or screenshots were supplied, so this record
relies on that confirmation. Day 32 is completed.

## References

- [scikit-learn: controlling randomness](https://scikit-learn.org/stable/common_pitfalls.html#controlling-randomness)
- [train_test_split](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)
- [RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
