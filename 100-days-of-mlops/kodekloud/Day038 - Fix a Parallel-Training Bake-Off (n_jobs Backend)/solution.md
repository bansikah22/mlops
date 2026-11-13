# Day 038: Fix a Parallel-Training Bake-Off (n_jobs Backend)

## Question

The xFusionCorp Industries ML platform team is conducting a parallel-training bake-off for the fraud-detection model. The same estimator is to be trained twice: once on a single worker and once across all available CPUs. The MLflow Compare view will be utilized to highlight any differences in wall time. A draft script is located at `/root/code/fraud-detection/src/models/train_parallel.py`. Currently, executing this script yields nearly identical wall times for both the 'serial' and 'parallel' runs, resulting in the Compare view being unable to differentiate between the two configurations. Your task is to modify the script to ensure that the second run executes in genuine parallel mode. Additionally, each training run must log the actual number of workers utilized, and the observed parallelization speedup must be recorded.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `parallel-training` experiment.
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – A 5000-row synthetic binary-classification dataset (imbalanced roughly 70 / 30). Larger than the 200-row dataset used earlier in the section because the `n_jobs` speedup is only visible once there is enough work per tree.
- `src/models/train_parallel.py` – The bake-off script. Data loading, MLflow experiment setup, wall-time measurement, `metrics.training_time_seconds` logging, and model persistence to `models/model.pkl` are already wired; the corrections are confined to this file.
3. Run the script once against the scaffold as-is—`python src/models/train_parallel.py`—and note that both runs report near-identical wall times.
4. The end state must include:

- At least two training runs exist in the `parallel-training` experiment, with `params.n_jobs` taking the values `1` and `-1`.
- Each training run carries `metrics.training_time_seconds`, recorded for both the single-worker (`n_jobs = 1`) and all-cores (`n_jobs = -1`) configurations.
- A `speedup-summary` run logs a `speedup` metric equal to the serial wall time divided by the parallel wall time. (The exact magnitude depends on the container's core count and load; on a 2-CPU box the all-cores run is typically faster.)
- A pickled model at `/root/code/fraud-detection/models/model.pkl`.

## Concepts

Many scikit-learn estimators take an `n_jobs` argument. `n_jobs=1` uses one
worker, and `n_jobs=-1` uses every available CPU. For a random forest the
independent trees are fitted in parallel, so with enough data per tree the
all-cores run takes less wall time.

A bake-off only means something if each run really uses its configured worker
count and logs the value it used. A hardcoded label such as `"all"` hides which
run was which. The result is summarised as a speedup:

$$
\text{speedup} = \frac{t_{\text{n\_jobs}=1}}{t_{\text{n\_jobs}=-1}}
$$

A value above 1 means the parallel run was faster. On a single-CPU container
the two times stay close, so check the core count before reading the result.

Unlike Day 37, this lab asks for at least two training runs, not exactly one.
Running the draft first only adds runs and does not break the end state.

## Follow the Steps

Run commands on **controlplane**. Edit only `src/models/train_parallel.py`.

### 1. Confirm the starting state

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
nproc
wc -l data/train.csv
cat -n src/models/train_parallel.py
```

The health check confirms MLflow is reachable, `nproc` shows how many CPUs
`n_jobs=-1` can use, and the CSV should have about 5001 lines (5000 rows plus
the header). Read the script to locate `N_JOBS_VALUES`, the `log_param` call
inside the training loop, the `times` dictionary, and the TODO at the end.

### 2. Run the draft script and observe the gap

```bash
cd /root/code/fraud-detection
python3 src/models/train_parallel.py
```

The script prints each run's `training_time_seconds`. In the recorded attempt
the container had 16 CPUs and the draft printed:

```text
[serial] n_jobs=1  training_time_seconds=0.516
[serial] n_jobs=1  training_time_seconds=0.491
```

Both runs are named `serial`, because the run name is `"serial"` whenever
`n_jobs == 1`, and both log `n_jobs = all`. The times are nearly the same
because both fits are single-threaded.

### 3. Find the two faults

- `N_JOBS_VALUES = [1, 1]` runs both configurations single-threaded. The second
  entry must be `-1`.
- `mlflow.log_param("n_jobs", "all")` logs a fixed string. The loop variable
  `n_jobs` is already in scope and should be logged instead.

### 4. Use every CPU for the parallel run

```python
N_JOBS_VALUES = [1, -1]
```

### 5. Log the real worker count

Inside the loop, keep the existing indentation and change the call to:

```python
mlflow.log_param("n_jobs", n_jobs)
```

#### Apply steps 4 and 5 with one script

The script changes a line only if it finds exactly one match, so it stops on a
different or already-fixed file instead of editing blindly:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import pathlib

p = pathlib.Path("src/models/train_parallel.py")
text = p.read_text()
for old, new in [
    ("N_JOBS_VALUES = [1, 1]", "N_JOBS_VALUES = [1, -1]"),
    ('mlflow.log_param("n_jobs", "all")', 'mlflow.log_param("n_jobs", n_jobs)'),
]:
    assert text.count(old) == 1, f"expected exactly one match for: {old}"
    text = text.replace(old, new)
p.write_text(text)
print("both edits applied")
EOF
grep -n 'N_JOBS_VALUES\|log_param' src/models/train_parallel.py
```

### 6. Log the speedup after the loop

The loop stores each run's wall time in `times`, keyed by `n_jobs`. At the TODO
after the loop, at the same indentation as the loop's `for` line, open one more
run and log serial time divided by parallel time:

```python
    with mlflow.start_run(run_name="speedup-summary"):
        mlflow.log_metric("speedup", times[1] / times[-1])
```

The loop is inside `main()`, so the block uses four spaces, like the `for`
line. It goes after the TODO comment and before `os.makedirs(...)`, so the model
is still saved afterwards. To insert it with a guarded script:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import pathlib

p = pathlib.Path("src/models/train_parallel.py")
text = p.read_text()
anchor = "    # mlflow.log_metric(...).\n"
assert text.count(anchor) == 1, "TODO anchor not found exactly once"
assert 'with mlflow.start_run(run_name="speedup-summary")' not in text, "speedup block already present"
text = text.replace(anchor, anchor
    + '    with mlflow.start_run(run_name="speedup-summary"):\n'
    + '        mlflow.log_metric("speedup", times[1] / times[-1])\n')
p.write_text(text)
print("speedup block inserted")
EOF
python3 -m py_compile src/models/train_parallel.py && echo compiles
sed -n '66,80p' src/models/train_parallel.py
```

### 7. Rerun the script

```bash
cd /root/code/fraud-detection
python3 src/models/train_parallel.py
ls -l models/model.pkl
```

The printed parallel time should now be lower than the serial time, depending
on the CPU count from step 1. The model file should exist.

### 8. Verify the runs

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
runs = mlflow.search_runs(experiment_names=["parallel-training"])
cols = ["tags.mlflow.runName", "params.n_jobs",
        "metrics.training_time_seconds", "metrics.speedup"]
print(runs[[c for c in cols if c in runs.columns]].to_string(index=False))
EOF
```

The recorded attempt printed:

```text
tags.mlflow.runName params.n_jobs  metrics.training_time_seconds  metrics.speedup
    speedup-summary          None                            NaN         1.641359
           parallel            -1                       0.319775              NaN
             serial             1                       0.524865              NaN
             serial           all                       0.490724              NaN
             serial           all                       0.515770              NaN
```

The newest `serial` and `parallel` runs should show `n_jobs` `1` and `-1`, each
with its own `training_time_seconds`. The draft runs from step 2 remain with
`n_jobs = all`, which the end state allows. The `speedup-summary` run's
`speedup` should equal the serial time divided by the parallel time.

In **MLflow UI** → `parallel-training`, select the latest `serial` and
`parallel` runs and click **Compare** to see the two configurations side by
side. Then click the lab's **Verify** button.

## Validation Evidence

On a 16-CPU container, the draft logged two `serial` runs with `n_jobs = all`
at 0.516 s and 0.491 s. After the two line fixes and the speedup block, one
rerun logged `serial` (`n_jobs = 1`, 0.524865 s), `parallel` (`n_jobs = -1`,
0.319775 s), and `speedup-summary` with `speedup = 1.641359`, which equals
0.524865 / 0.319775. `models/model.pkl` was written (37183849 bytes).

The user confirmed the lab verification passed. No screenshots were supplied;
the terminal output above is the recorded evidence. Day 38 is completed.

## References

- [scikit-learn parallelism](https://scikit-learn.org/stable/computing/parallelism.html)
- [RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [MLflow logging API](https://mlflow.org/docs/latest/python_api/mlflow.html)
