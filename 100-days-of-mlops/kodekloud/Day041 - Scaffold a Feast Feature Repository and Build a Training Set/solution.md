# Day 041: Scaffold a Feast Feature Repository and Build a Training Set

## Question

The xFusionCorp Industries ML platform team is adopting Feast as the feature store for their fraud-detection workflow. The first steps are to scaffold a working feature repository with the Feast CLI, apply the starter definitions to the local registry, build a point-in-time training set from the offline store, and confirm everything loads in the Feast UI. Your task is to initialise a feature repository under `/root/code/`, apply the registry, complete the pre-staged `build_training_set.py` so it generates a training set via `get_historical_features`, and verify the project in the Feast UI.

1. Feast is already installed in the lab image and the `feast` CLI is on `PATH`.
2. The target project layout:

- `/root/code/feature_repo/feature_repo/feature_store.yaml` – The `feast init` scaffold config (provider, registry, online/offline stores).
- `/root/code/feature_repo/feature_repo/data/registry.db` – Written by `feast apply` from the repo root.
- `/root/code/feature_repo/feature_repo/feature_definitions.py` – The starter feature definitions Feast ships with the scaffold (a `driver_hourly_stats` feature view over `data/driver_stats.parquet`).
- `/root/code/build_training_set.py` – Pre-staged. Reads `(driver_id, event_timestamp)` rows from the source and is meant to build a training set via `get_historical_features`; the retrieval call is left as a `# TODO`.
3. The end state must include:

- The `/root/code/feature_repo/feature_repo/` directory is populated with the `feast init` scaffold.
- `feature_store.yaml` parses as valid YAML and carries the `project`, `provider`, and `registry` keys.
- `data/registry.db` exists – `feast apply` completed without error.
- `build_training_set.py` calls `store.get_historical_features(entity_df=…, features=["driver_hourly_stats:conv_rate", "driver_hourly_stats:acc_rate", "driver_hourly_stats:avg_daily_trips"]).to_df()`, and running it writes `/root/code/training_set.parquet` carrying those joined feature columns (a point-in-time training set).
- The **Feast UI** button at the top of the lab opens a responsive dashboard that lists the scaffold's project.

> `feast ui` is a long-running process; run it in a second VS Code terminal (or append `&` to the command) so the shell remains usable. The UI loads the registry at start-up—start the UI after `feast apply` has written `registry.db`.

## Concepts

A Feast feature repository defines entities, data sources, feature views, and
feature services. The YAML configuration tells Feast which project and stores
to use. `feast apply` reads those definitions and updates the registry; it does
not itself build a training dataset or materialize feature values online.

For offline retrieval, an entity dataframe supplies join keys and the timestamp
at which each row needs its features. `get_historical_features` performs a
point-in-time join: it retrieves eligible feature values at or before each
entity timestamp, subject to the feature view's TTL. This avoids joining future
feature values into older training examples. `.to_df()` executes the retrieval
job and returns the joined dataframe for the scaffold's Parquet writer.

The UI displays registered definitions and their relationships. A responsive
UI and a successful training-set build are separate checks. This exercise uses
the starter driver features as supplied, not new fraud-specific definitions.

## Follow the Steps

Run these commands on **controlplane**, not in the local documentation repo.
Preserve the starter definitions and the existing training script's input and
output handling. These instructions are based on the reference; the actual lab
source and successful runtime results are recorded in Validation Evidence.

### 1. Check Feast and inspect the pre-staged script

```bash
cd /root/code
feast version
ls -la
cat -n build_training_set.py
```

Identify the `FeatureStore(repo_path=...)` configuration, the entity dataframe,
the TODO, and the existing Parquet write. The repository path must resolve to
`/root/code/feature_repo/feature_repo`, where `feature_store.yaml` will live.
Do not replace the entire script or guess the TODO's indentation.

### 2. Initialize the starter repository

If `/root/code/feature_repo` does not already exist, run:

```bash
cd /root/code
feast init feature_repo
```

If a template choice is presented, use the local starter template. If the
directory already exists, inspect it rather than deleting or overwriting it.
The outer directory is the generated project; the inner directory is the Feast
repository used by subsequent commands.

### 3. Apply the definitions from the inner repository

```bash
cd /root/code/feature_repo/feature_repo
cat feature_store.yaml
cat -n feature_definitions.py
feast apply
```

Stop on any apply error and inspect it before starting the UI. After apply
completes successfully, check the files and parse the configuration:

```bash
cd /root/code/feature_repo/feature_repo
ls -l data/registry.db data/driver_stats.parquet
python3 - <<'EOF'
from pathlib import Path

import yaml

config = yaml.safe_load(Path("feature_store.yaml").read_text())
assert isinstance(config, dict), "Expected a YAML mapping"
assert {"project", "provider", "registry"} <= config.keys()
assert Path("feature_definitions.py").is_file()
assert Path("data/registry.db").is_file()
print("Project:", config["project"])
print("Provider:", config["provider"])
print("Registry:", config["registry"])
EOF
```

File existence alone is not proof of a successful apply; retain the command's
successful output as well.

### 4. Complete historical feature retrieval

In `/root/code/build_training_set.py`, replace the TODO or placeholder assignment
with the following call, using the surrounding scope's indentation:

```python
training_df = store.get_historical_features(
    entity_df=entity_df,
    features=[
        "driver_hourly_stats:conv_rate",
        "driver_hourly_stats:acc_rate",
        "driver_hourly_stats:avg_daily_trips",
    ],
).to_df()
```

Keep the existing `store` setup, entity rows, timestamps, and output write. The
result must feed the Parquet writer; leaving a later placeholder assignment
would discard the joined features. Do not replace historical retrieval with a
plain dataframe merge or an online lookup.

The inspected Feast `0.63.0` lab script has the unindented placeholder
`training_df = entity_df` on line 31. After initializing and applying the
repository, this guarded command replaces only that line and checks syntax
before writing. It is an alternative to the manual edit above; skip it if you
already replaced the placeholder:

```bash
cd /root/code
python3 - <<'EOF'
from pathlib import Path

path = Path("build_training_set.py")
text = path.read_text()
old = "\ntraining_df = entity_df\n"
new = '''
training_df = store.get_historical_features(
    entity_df=entity_df,
    features=[
        "driver_hourly_stats:conv_rate",
        "driver_hourly_stats:acc_rate",
        "driver_hourly_stats:avg_daily_trips",
    ],
).to_df()
'''
if text.count(old) != 1:
    raise SystemExit("Expected one original placeholder; no changes written")
updated = text.replace(old, new, 1)
compile(updated, str(path), "exec")
path.write_text(updated)
print("Historical retrieval edit applied")
EOF
```

The command stops without writing if the placeholder is absent or was already
replaced. Do not run the unmodified script as a validation step: its placeholder
can produce a Parquet file without any joined features.

### 5. Build and inspect the training set

```bash
cd /root/code
python3 -m py_compile build_training_set.py &&
python3 build_training_set.py
```

After a successful run, inspect the output:

```bash
cd /root/code
python3 - <<'EOF'
from pathlib import Path

import pandas as pd

path = Path("training_set.parquet")
assert path.is_file(), "Training set missing"
training = pd.read_parquet(path)
required = {"driver_id", "event_timestamp", "conv_rate", "acc_rate", "avg_daily_trips"}
assert required <= set(training.columns), f"Missing columns: {required - set(training.columns)}"
assert not training.empty, "Training set is empty"
print("Rows:", len(training))
print("Columns:", training.columns.tolist())
print(training.head().to_string(index=False))
print("Feature null counts:")
print(training[["conv_rate", "acc_rate", "avg_daily_trips"]].isna().sum())
EOF
```

These checks confirm a readable output and the requested schema, not a full
audit of point-in-time correctness. That behavior relies on using Feast's
historical retrieval with the scaffold's entity timestamps and feature-view
definitions. Missing feature values can reflect the absence of an eligible
historical match; inspect unexpected nulls rather than filling them blindly.

### 6. Start the Feast UI in a second terminal

Only after `feast apply` succeeds, open another VS Code terminal on controlplane:

```bash
cd /root/code/feature_repo/feature_repo
feast ui --host 0.0.0.0 --port 8888
```

Leave this terminal running. The lab's **Feast UI** button uses port `8888`;
do not move the service to an arbitrary port. If it is already occupied,
inspect the existing service before starting another or stopping anything.

Once the server reports it is ready, use the first terminal to check HTTP:

```bash
curl --fail --silent --show-error -o /dev/null -w '%{http_code}\n' http://localhost:8888/
```

A successful HTTP response checks reachability, not whether the dashboard's
project data loaded. If definitions are reapplied after starting the UI,
restart your UI process so it reloads the registry.

### 7. Verify in the dashboard and lab

Open **Feast UI** at the top of the lab. Confirm the dashboard responds and
lists the project named in `feature_store.yaml` (expected `feature_repo`).
Inspect the `driver_hourly_stats` feature view and its `conv_rate`, `acc_rate`,
and `avg_daily_trips` features. Starter-object counts can vary by Feast version;
do not change valid definitions merely to match a screenshot's counts.

Click the lab's **Verify** button. Useful evidence includes the dashboard with
the project visible, successful `feast apply` output, and the training-set
columns and sample rows. Keep the UI running and retain the registry and
Parquet output until grading completes. No cleanup is required for the end
state; stop your foreground UI with Ctrl+C only when it is no longer needed.

## Validation Evidence

The initial lab output reported Feast SDK `0.63.0`. The `/root/code` listing
contained the pre-staged script and README, with no `feature_repo` directory yet.
The script points `FeatureStore` at the required inner repository path, takes
the first 10 `(driver_id, event_timestamp)` rows from `driver_stats.parquet`,
and resets their index. Line 31 initially assigned `training_df = entity_df`; the
existing writer targets `/root/code/training_set.parquet`.

After scaffolding, `feast apply` completed for project `feature_repo`, creating
the driver entity, two feature views, two on-demand feature views, three feature
services, and the two SQLite online-store tables. The entity-value-type
deprecation and experimental on-demand-view warnings did not block apply.
The YAML parsed successfully and reported:

```text
Project: feature_repo
Provider: local
Registry: data/registry.db
```

The registry existed at the required path (13153 bytes), alongside the source
Parquet file (54758 bytes). The generated YAML did not explicitly declare an
`offline_store` key; no extra key was needed for the successful retrieval.

The user made the retrieval edit manually. The captured source shows the exact
three-feature `store.get_historical_features(...).to_df()` call feeding the
existing Parquet writer, so the alternative guarded edit was not needed.
Compilation and execution succeeded:

```text
wrote /root/code/training_set.parquet: 10 rows, columns: ['driver_id', 'event_timestamp', 'conv_rate', 'acc_rate', 'avg_daily_trips']
```

This confirms the writer ran with 10 joined rows and the requested schema.
An independent `pd.read_parquet` read-back showed 10 rows for driver `1005`,
with hourly UTC timestamps from `2026-11-01 14:00:00+00:00` through
`2026-11-01 23:00:00+00:00`. All five columns had zero null values:

```text
driver_id          0
event_timestamp    0
conv_rate          0
acc_rate           0
avg_daily_trips    0
```

The HTTP check at `http://localhost:8888/` returned `200`, confirming the UI
endpoint is reachable. This does not by itself confirm that the dashboard
loaded the project. The user subsequently confirmed the lab verification passed.
The terminal output above and the user-confirmed pass are the recorded evidence;
no dashboard screenshot was inspected. Day 41 is completed.

## References

- [Feast quickstart](https://docs.feast.dev/getting-started/quickstart)
- [Feast concepts](https://docs.feast.dev/getting-started/concepts)
- [Feast CLI commands](https://docs.feast.dev/reference/feast-cli-commands)
- [Feast feature retrieval](https://docs.feast.dev/getting-started/concepts/feature-retrieval)