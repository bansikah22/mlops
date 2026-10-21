# DVC Fraud-Detection Mini-Project Plan

## Project Goal

Build a small, deterministic fraud-detection workflow that demonstrates how
DVC tracks data, reproduces pipelines, reacts to parameter changes, exposes
metrics, and shares artifacts through a remote. Keep the project isolated at
`learning/dvc/fraud-detection-mini-project/`; do not modify the existing
KodeKloud labs or projects.

This directory lives inside the MLOps monorepo. The monorepo remains the Git
repository; do not run `git init` here. Initialize DVC in the project
subdirectory with `dvc init --subdir`, and run Git commits from the monorepo
working tree.

The project will use synthetic transactions only. It is for learning pipeline
and data-versioning behavior, not for real fraud detection or production use.

## Learning Outcomes

By the end, we should be able to explain:

- What Git stores versus what DVC stores, and how a `.dvc` pointer identifies
  content in the DVC cache.
- How `dvc.yaml` dependencies and outputs form a pipeline and how
  `dvc.lock` records a reproduced state.
- How declared parameters selectively invalidate stages.
- How metrics differ from regular outputs and how they are viewed or compared.
- How a DVC remote supports push, pull, and reproduction on a clean clone.
- Which commands change files, Git state, the DVC cache, or the remote.

## Planned Project Structure

```text
fraud-detection-mini-project/
├── .dvc/
├── .dvcignore
├── .gitignore
├── README.md
├── dvc.yaml
├── dvc.lock
├── params.yaml
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── transactions.csv.dvc
│   └── processed/
├── models/
├── metrics.json
└── src/
    ├── data/
    │   ├── generate_data.py
    │   ├── process_data.py
    │   └── split_data.py
    └── models/
        └── train.py
```

Generated files such as the raw CSV, processed CSVs, trained model, and
`dvc.lock` appear as their stages are built. The raw CSV is tracked by DVC via
its pointer file; code, configuration, metrics, and DVC metadata are tracked
by Git.

## Milestones

Each milestone will be implemented and checked before moving on. The session
notes will record commands run, important output, files changed, and what the
result teaches about DVC.

### 1. Create an Isolated Environment

Create the mini-project directory and a Python virtual environment. Check
Python, Git, and DVC versions before installing dependencies.

```bash
mkdir -p learning/dvc/fraud-detection-mini-project
cd learning/dvc/fraud-detection-mini-project
python3 --version
git --version
command -v dvc || true
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
dvc --version
```

Add a `requirements.txt` that documents the libraries used by the scripts,
then install it. Planned libraries are DVC, NumPy, pandas, scikit-learn,
PyYAML, and joblib. Record their purpose in the project README. If the local
Python version cannot install a dependency, select a compatible interpreter
for this isolated environment rather than changing a course project.

**Check:** the virtual environment is active, `dvc --version` works, and the
libraries import from that environment.

### 2. Initialize DVC in the Project Subdirectory

Create the project `.gitignore`, then initialize DVC in this subdirectory of
the existing monorepo Git repository:

```bash
dvc init --subdir
git status --short
```

Inspect `.dvc/`, `.dvcignore`, and `.gitignore`. Stage and commit the initial
DVC metadata and project setup from the monorepo root. Do not create a nested
`.git` directory.

**Learn:** `.dvc/` is project configuration; `.dvcignore` controls DVC
discovery; Git remains responsible for versioning the project metadata.

### 3. Generate and Track Synthetic Raw Data

Implement `src/data/generate_data.py` to create a small, deterministic
transactions CSV using a fixed random seed. Include a transaction identifier,
merchant, category, amount, and binary fraud label. Run the generator, inspect
the CSV, and add the data to DVC:

```bash
python3 src/data/generate_data.py
head data/raw/transactions.csv
dvc add data/raw/transactions.csv
git status --short
```

Commit the generator, DVC pointer, and generated ignore rule to Git, not the
raw CSV itself.

**Check:** the CSV remains on disk, Git tracks
`data/raw/transactions.csv.dvc`, and `git ls-files` does not list the CSV.

### 4. Build the Processing and Split Stages

Implement `process_data.py` to remove duplicate or incomplete rows and write
`data/processed/clean_transactions.csv`. Implement `split_data.py` to create
reproducible train and test CSVs. Do not hand-edit generated outputs.

Add `process_data` and `split_data` to `dvc.yaml`, declaring each script and
input as dependencies and each generated CSV as an output. Use `python3` in
both commands.

```bash
source .venv/bin/activate
dvc dag
dvc repro
dvc status
```

Activate the project environment before `dvc repro`: stage commands run
`python3` through `PATH`, so invoking the DVC executable by absolute path
alone does not guarantee that child commands use the project interpreter.

**Check:** the graph chains processing into splitting, outputs exist, and the
lockfile records their hashes.

### 5. Train a Model with Declared Parameters

Implement `train.py` to load the training CSV, read `n_estimators` from
`params.yaml`, train a scikit-learn Random Forest with a fixed seed, and save
`models/model.pkl` using joblib. Declare the training script and training
data as dependencies, `n_estimators` under `params`, and the model under
`outs`.

```bash
dvc repro
cat dvc.lock
dvc status
```

Change only `n_estimators`, then run `dvc repro` again. Confirm upstream data
stages are skipped and only training reruns. Restore the baseline value before
continuing if the planned default is 100.

**Learn:** parameter declarations let DVC identify the stage affected by a
configuration change.

### 6. Register and Inspect Metrics

Have `train.py` write a small `metrics.json` containing `accuracy` and
`f1_score`. Register `metrics.json` under `metrics` in the train stage with
`cache: false`; keep `models/model.pkl` under regular `outs`.

```bash
dvc repro
dvc metrics show
dvc status
```

**Check:** both metric keys and values are displayed and the pipeline is
up to date. Explain why the metric JSON is stored with Git while the model
artifact is cached by DVC.

### 7. Configure a Local Learning Remote

For the first remote exercise, use a local directory outside the mini-project
and outside the main Git repository. Configure it as the default remote in
local-only config so its machine-specific absolute path is not committed:

```bash
mkdir -p "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc remote add --local --default learning-local \
  "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc remote list
dvc push
dvc status --cloud
```

The local-only remote is stored in `.dvc/config.local`, which is not shared
with a clone. Reconfigure the same path in the clone before pulling. Do not
use real credentials. A later optional extension can replace this with a
shared S3-compatible remote.

**Check:** DVC uploads the cache objects and reports the remote synchronized.

### 8. Verify a Clean Clone

First commit the completed mini-project files from the monorepo root so the
clone contains the pointer files, `dvc.yaml`, `dvc.lock`, parameters, metrics,
scripts, and requirements. Then clone the **monorepo**; this DVC project is a
subdirectory, not a standalone Git repository:

```bash
git clone <monorepo-url> /tmp/mlops-dvc-clone
cd /tmp/mlops-dvc-clone/learning/dvc/fraud-detection-mini-project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
dvc remote add --local --default learning-local \
  "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc pull
dvc repro
dvc status
```

Replace `<monorepo-url>` with the Git URL for this MLOps repository. The local
remote configuration is intentionally not in Git, so add it again in the
clone. Here it points to the original project's local remote directory on the
same computer. A real teammate needs a shared remote and securely configured
access instead of this machine-local path.

**Check:** tracked data and outputs can be restored from Git metadata and the
DVC remote without copying generated files by hand. `dvc repro` should find
the stages current, and `dvc status` should report everything up to date.
Remove only the exact temporary clone directory when finished.

### 9. Compare Metric History and Experiments

Commit a baseline with its pipeline definition, lockfile, parameters, and
metrics. Make a controlled parameter change, reproduce, and compare the new
run. Practice both Git-revision metrics comparison and DVC experiment
commands:

```bash
dvc metrics diff <baseline-commit> <experiment-commit>
dvc exp run -S n_estimators=200
dvc exp show
dvc exp diff
```

Substitute actual commit hashes for placeholders. If the metric values are
identical, explain that an empty metrics diff does not prove the model or
parameter was unchanged; inspect the parameter and lockfile differences too.

**Check:** distinguish a Git commit comparison from a DVC experiment run and
describe what is saved by each.

### 10. Document and Clean Up Safely

Complete the project README with architecture, libraries and their roles,
setup, command history, expected outputs, verification, and troubleshooting.
Review what is safe to delete. Do not run `dvc gc` until its effect on shared
cache objects and collaborators is understood. Remove only temporary clone
directories and virtual environments created for this exercise.

## Command Log Format

For every milestone, record:

| Item | What to record |
| --- | --- |
| Command | Exact command as run, including the working directory when relevant |
| Purpose | What DVC or Git is expected to do |
| Result | Important output, exit status, or error and how it was resolved |
| Files | Files created or changed, including cache, pointer, lock, or metric files |
| Learning | What the result demonstrates about DVC behavior |

## Completion Criteria

- A clean clone can retrieve the DVC-tracked raw data and reproduce all stages.
- Changing a declared parameter reruns only the affected downstream stage.
- DVC reports metrics and the metrics are included in Git history.
- The configured remote can receive and return DVC data.
- The project README explains the architecture, commands, libraries, and
  verification results well enough to present the project to another person.