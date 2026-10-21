# DVC Fraud-Detection Mini-Project

## Problem and Solution

### The Problem

Financial fraud detection is the task of identifying transactions that may be
unauthorized or deceptive. Real systems learn from reviewed transactions and
must handle changing fraud tactics, severe class imbalance, false alarms, and
strict privacy and latency requirements.

This learning project does **not** use real customer data or identify real
fraud. Its generator creates synthetic transactions with a deliberately simple
labeling rule: a transaction over 160 or in the `electronics` category gets
an 18% probability of a positive `is_fraud` label; other transactions get a
2% probability. This creates a repeatable, imperfect target for practicing
classification and data processing. The positive labels are generated
examples, not verified fraud cases.

### The Solution

The pipeline cleans the synthetic CSV, splits it reproducibly, and trains a
Random Forest to predict the generated `is_fraud` label from transaction
amount and category. It reports accuracy and F1 on the held-out test data.
Accuracy can look strong when most rows are non-fraudulent, so F1 is included
to make performance on the less common positive class visible. Neither score
should be interpreted as evidence of real-world fraud-detection quality.

The project's main learning problem is reproducibility: Git versions code and
small metadata, while DVC versions datasets and model artifacts and connects
the steps into a pipeline that can be rerun and inspected.

## Goal

Learn DVC by building a small, reproducible fraud-detection workflow with
synthetic data. This is a guided learning project, not a production model.

The project is located inside the MLOps monorepo at
`learning/dvc/fraud-detection-mini-project/`. The monorepo is its Git
repository; do not run `git init` here. DVC will be initialized in this
subdirectory with `dvc init --subdir`.

## Planned Architecture

```text
deterministic synthetic transactions
    -> DVC-tracked raw CSV
    -> process and split stages
    -> train a Random Forest model
    -> report accuracy and F1 metrics
    -> push/pull DVC data through a remote
```
Git will version scripts, configuration, DVC pointers, pipeline metadata,
lockfiles, and metrics. DVC will manage the raw dataset, processed data, and
model artifact through its cache and configured remote.

### Data Versioning Flow

```mermaid
flowchart LR
    CSV["transactions.csv"] -->|"dvc add: hash and store"| Cache["Local DVC cache"]
    CSV -->|"dvc add: write pointer"| Pointer["transactions.csv.dvc"]
    Pointer -->|"git commit"| Git["Git repository"]
    Cache -->|"dvc push"| Remote["DVC remote"]
    Remote -->|"dvc pull"| Cache
    Cache -->|"checkout"| Restored["transactions.csv on disk"]
```

The CSV content is kept in DVC storage; Git commits the small pointer file.
The pointer contains a content hash and size so DVC can locate and verify the
matching object in its cache or remote.

### Pipeline Flow

```mermaid
flowchart LR
    Raw["data/raw/transactions.csv"] --> Process["process_data stage"]
    ProcessCode["process_data.py"] --> Process
    Process --> Clean["clean_transactions.csv"]
    Clean --> Split["split_data stage"]
    SplitCode["split_data.py"] --> Split
    Split --> Train["train.csv"]
    Split --> Test["test.csv"]
    Train --> Fit["train stage"]
    Params["params.yaml"] --> Fit
    TrainCode["train.py"] --> Fit
    Fit --> Model["models/model.pkl"]
    Fit --> Metrics["metrics.json"]
```

The dependencies form a DAG. `process_data` must finish before `split_data`
because its cleaned CSV is a dependency of the split stage. Training depends
on the train split, its script, and its declared parameters. DVC uses this
graph to determine order and decide which stages need to run again.

## DVC Terms

| Term | Meaning in this project |
| --- | --- |
| DAG | Directed acyclic graph: the dependency graph of stages. Arrows point from an input or upstream stage to the work that needs it; cycles are not allowed. |
| Stage | One reproducible command in `dvc.yaml`, with declared dependencies, parameters, and outputs or metrics. |
| Dependency (`deps`) | An input file or script whose changes can make a stage stale and trigger a rerun. |
| Output (`outs`) | A generated artifact managed by DVC, usually stored in its cache and represented to Git by metadata when needed. |
| Metric (`metrics`) | A small human-readable result such as accuracy or F1; it is displayed and compared separately from ordinary outputs. |
| Parameter (`params`) | A named value, usually in `params.yaml`, that DVC watches to decide whether a stage needs to rerun. |
| Pointer | A small `.dvc` file containing metadata, including a content hash and size, for a separately stored data file. |
| Cache | DVC's local content-addressed store of data and outputs. Identical content can be reused without storing another copy. |
| Remote | A configured storage location for sharing DVC cache objects between machines or collaborators. |
| Lockfile | `dvc.lock`, generated by `dvc repro`, recording the resolved dependencies, parameters, and outputs for a pipeline run. |
| Default remote | The remote DVC selects when a command such as `dvc push` or `dvc pull` does not name one explicitly. |

Git and DVC complement each other: Git versions code and lightweight
reproducibility metadata; DVC identifies and transfers larger data artifacts.
The DVC cache is local working storage, while the remote is the shareable copy.

## Learning Guide

Follow [`../mini-project-plan.md`](../mini-project-plan.md) in order. Each
milestone will record the command, its purpose, the observed result, the files
changed, and the DVC concept demonstrated.

## Milestone 1: Environment

The roadmap uses a project-local virtual environment. From this directory:

```bash
python3 --version
git --version
command -v dvc || true
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
dvc --version
```

The dependencies are isolated from the rest of the MLOps workspace. The
`.gitignore` excludes the virtual environment and Python-generated files.

Milestone 1 is verified locally:

```text
Python 3.14.7
DVC 3.67.1
NumPy 2.5.4
pandas 2.3.3
scikit-learn 1.9.1
PyYAML 6.0.3
joblib 1.6.0
Python libraries import successfully
```

Commands used to set up and verify this environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
dvc --version
python -c 'import joblib, numpy, pandas, sklearn, yaml'
```

Activate `.venv` before running `dvc repro`. DVC stage commands execute
`python3` through the shell's `PATH`; invoking `.venv/bin/dvc` without
activating the environment can make a stage use system Python and fail to
import project libraries.

## Tools and Libraries

| Tool | What it is / does | Why we use it here | Alternatives and trade-offs |
| --- | --- | --- | --- |
| Git | Version control for source, configuration, and small text metadata. | Shares scripts, DVC pointers, pipeline definitions, lockfiles, and metrics without storing the raw CSV or model binary directly in normal Git history. | Other version-control systems exist, but this repository uses Git. Git LFS can store large files, but it does not define this DVC pipeline. |
| DVC | Data Version Control: tracks content hashes, caches data and model outputs, defines stages, and communicates with remotes. | Makes large artifacts and their dependencies reproducible alongside Git-managed code. | Git LFS is simpler for large files but lacks DVC's pipeline/parameter model. lakeFS provides data-lake versioning; MLflow focuses more on experiment tracking and model lifecycle. These tools solve overlapping but different needs. |
| Python 3 and `venv` | Python runs the stage scripts; `venv` creates an isolated package environment. | Prevents DVC and ML libraries from changing or conflicting with system Python and other projects. | Conda or `uv` can manage environments and packages. We use built-in `venv` to keep the first setup transparent. |
| pip | Python package installer. | Installs the versions listed in `requirements.txt` into `.venv`. | Conda, `uv`, and Poetry also manage dependencies; pip is the standard low-friction option for this project. |
| Mermaid | Text syntax that Markdown renderers can turn into diagrams. | Keeps architecture diagrams reviewable and versioned with the documentation. | Draw.io or other visual diagramming tools are useful for more complex layouts but store diagrams as separate graphical assets. |

### Python Libraries

| Library | What it is / does | Why we use it here | Alternatives and trade-offs |
| --- | --- | --- | --- |
| NumPy | Numerical arrays and random-number generation. | Generates synthetic amounts, categories, and labels from a fixed seed. | Python's `random` module works for simple randomness; NumPy is convenient for vectorized arrays and reproducible sampling. |
| pandas | DataFrame-based tabular data manipulation and CSV I/O. | Cleans duplicate/missing rows, prepares features, and reads/writes each CSV stage. | Python's `csv` module is lighter for simple row processing; Polars is another fast DataFrame library. pandas is familiar and sufficient for this small dataset. |
| scikit-learn | Classical machine-learning models, preprocessing, splitting, and evaluation. | Provides `RandomForestClassifier`, `train_test_split`, and accuracy/F1 metrics with a consistent API. | XGBoost/LightGBM are alternatives for boosted trees; PyTorch is useful for neural networks. A Random Forest keeps this small tabular example approachable. |
| PyYAML | Loads YAML documents into Python objects. | Reads `n_estimators` from `params.yaml` so the model setting is not hard-coded. | JSON or TOML can store configuration; YAML matches DVC's common parameter-file workflow and is readable for this example. |
| joblib | Serializes Python objects, including NumPy-heavy estimators. | Saves the fitted scikit-learn model as `models/model.pkl`. | `pickle` is built in but has similar trust/version constraints; formats such as ONNX can improve cross-runtime portability but require conversion and may not support every model operation. |

Alternatives are not automatically interchangeable: choose based on dataset
size, runtime, portability, team experience, and the feature you need to learn.

Each stage script uses only the library work it needs. DVC itself is a
command-line tool and Python package; it orchestrates the scripts rather than
replacing their data or model logic.

## Project Structure: File-by-File

Some files are generated by DVC or the pipeline and should not be edited
manually. Files for future milestones are identified in the lifecycle column.

| Path | Purpose | Versioning / lifecycle |
| --- | --- | --- |
| `README.md` | Project goal, architecture, libraries, commands, verification, and learning notes. | Git-tracked and updated throughout the project. |
| `.gitignore` | Excludes `.venv`, Python caches, and other local-only files. | Git-tracked; does not replace DVC's per-data ignore rules. |
| `requirements.txt` | Lists DVC and the Python libraries needed by scripts. | Git-tracked; used by pip to recreate the environment. |
| `.dvc/config` | Shared DVC project settings and portable remote configuration. | Git-tracked; do not put machine-specific paths or real credentials here. |
| `.dvc/config.local` | Machine-specific DVC settings, such as this local remote path. | Ignored by DVC's internal Git rules; not shared or committed. |
| `.dvc/.gitignore` | Excludes DVC's internal temporary and cache data from Git. | Generated by `dvc init`; Git-tracked. |
| `.dvcignore` | Patterns DVC should skip while discovering project files. | Generated by `dvc init`; Git-tracked. |
| `.dvc/cache/` | Local content-addressed copies of data and cached stage outputs. | DVC-managed and ignored by Git; rebuildable or fetchable from a remote. |
| `dvc.yaml` | Stage commands, dependencies, parameters, outputs, and metrics. | Git-tracked; authored by us. |
| `dvc.lock` | Exact resolved state from the last pipeline reproduction. | Generated by DVC and Git-tracked; never hand-edit. |
| `params.yaml` | Model hyperparameters such as `n_estimators`. | Git-tracked; DVC watches declared values to detect when training is stale. |
| `data/raw/transactions.csv` | Deterministic synthetic source dataset. | Kept on disk and in the DVC cache/remote; ignored by Git after `dvc add`. |
| `data/raw/transactions.csv.dvc` | Pointer describing the raw CSV's content hash and size. | Generated by `dvc add`; Git-tracked. |
| `data/raw/.gitignore` | Excludes the raw CSV so it is not committed directly to Git. | Generated by `dvc add`; Git-tracked. |
| `src/data/generate_data.py` | Creates the deterministic synthetic source CSV. | Git-tracked source code. |
| `src/data/process_data.py` | Removes duplicate and incomplete records and writes the clean CSV. | Git-tracked; declared as a DVC stage dependency. |
| `src/data/split_data.py` | Creates repeatable train and test datasets. | Git-tracked; declared as a DVC stage dependency. |
| `data/processed/clean_transactions.csv` | Cleaned dataset passed to the split stage. | Generated DVC output; not hand-edited. |
| `data/processed/train.csv`, `test.csv` | Training and holdout datasets. | Generated DVC outputs; consumed by training/evaluation. |
| `src/models/train.py` | Loads train/test data and parameters, trains/evaluates the classifier, and writes model and metrics. | Git-tracked source code; declared as the train-stage dependency. |
| `models/model.pkl` | Serialized trained classifier. | Generated DVC output; stored in DVC cache and remote, not directly in Git. |
| `metrics.json` | Small evaluation summary such as accuracy and F1. | Registered DVC metric with `cache: false`; Git can track and compare its values. |
| `.venv/` | Local virtual environment containing installed tools and libraries. | Ignored by Git; recreate from `requirements.txt`. |

In the monorepo root `.gitignore`, narrow exceptions expose this project's
`data/` and `src/data/` directories to Git. DVC's own
`data/raw/.gitignore` then excludes only the large raw CSV, leaving its pointer
and source scripts available for Git tracking.

## Commands: What They Do

| Command | What it does | Why / what to inspect |
| --- | --- | --- |
| `python3 -m venv .venv` | Creates an isolated Python environment in `.venv`. | Keeps dependencies local to this learning project. |
| `source .venv/bin/activate` | Adds the environment's executables to the current shell's `PATH`. | Ensures DVC's `python3` stage commands find pandas and scikit-learn in `.venv`. |
| `python -m pip install -r requirements.txt` | Installs the listed packages into the active environment. | Recreates DVC and script dependencies; use `python -m pip` to bind pip to the selected interpreter. |
| `.venv/bin/dvc init --subdir` | Initializes DVC in this folder while reusing the parent monorepo's Git repository. | Creates `.dvc/`, `.dvcignore`, and Git metadata without creating a nested `.git`. |
| `.venv/bin/python src/data/generate_data.py` | Runs the deterministic synthetic-data generator. | Writes `data/raw/transactions.csv`; the fixed seed makes the result repeatable. |
| `.venv/bin/dvc add data/raw/transactions.csv` | Hashes the CSV, stores content in the local DVC cache, writes a `.dvc` pointer, and updates a local `.gitignore`. | Keeps the file on disk while Git tracks the small pointer rather than the raw CSV. |
| `head data/raw/transactions.csv` | Prints the first lines of the CSV. | A quick inspection for headers and sample records; it does not change data. |
| `git check-ignore -v <path>` | Shows whether and which rule ignores a path. | Confirm the raw CSV is ignored and the pointer is not. |
| `dvc dag` | Prints the pipeline dependency graph. | Shows the stage order implied by dependencies. |
| `dvc repro` | Runs stale stages in dependency order and updates `dvc.lock`. | Reproduces outputs; a later unchanged run should skip stages. |
| `dvc status` | Compares workspace dependencies/outputs with the last lockfile state. | Confirms whether stages are up to date; it does not run them. |
| `dvc remote list` | Lists configured remotes and identifies the default. | Confirms which remote `dvc push` and `dvc pull` will use. |
| `dvc remote add --local --default learning-local <path>` | Writes a default remote to `.dvc/config.local`. | Keeps this machine-specific absolute path out of Git-tracked `.dvc/config`. |
| `dvc push` / `dvc pull` | Uploads or downloads DVC cache objects. | Shares or restores datasets and model outputs through the remote. |
| `dvc status --cloud` | Compares local cached data with the configured remote. | Confirms the cache and remote contain the same required objects. |
| `python3 src/models/train.py` | Prepares features, fits the model, evaluates it, and writes artifacts. | This is the command DVC invokes for the `train` stage when dependencies or parameters change. |
| `dvc metrics show` | Reads registered metric files and displays their values. | Makes accuracy and F1 easy to inspect after training. |
| `dvc remote add --local --default learning-local <path>` | Adds a default remote only to `.dvc/config.local`. | Keeps this machine-specific absolute path out of committed `.dvc/config`. |
| `dvc push` / `dvc pull` | Uploads or retrieves DVC cache objects to/from the selected remote. | Shares large data and model artifacts while Git shares their pointers and pipeline metadata. |
| `dvc status --cloud` | Compares local DVC cache content with the configured remote. | Verifies that required objects exist in both locations. |

Commands beginning with `.venv/bin/` address the environment explicitly.
After activation, the shorter `dvc` and `python3` commands should resolve to
the same environment; `which python3` can confirm the selected executable.

The parameterized training stage, model, metrics, and local remote are now
implemented. The remaining milestones are clean-clone recovery and experiment
comparison.

## Milestone 2: Initialize DVC

From this project directory, DVC was initialized inside the existing MLOps
Git repository:

```bash
.venv/bin/dvc init --subdir
```

DVC reported `Initialized DVC repository.` The command generated and staged:

- `.dvc/config` stores shared settings and portable remote configuration; it
    starts empty before a remote is added.
- `.dvc/.gitignore` for DVC's internal temporary files.
- `.dvcignore` with the starter guidance for DVC file-discovery exclusions.

Both `git rev-parse --show-toplevel` from this directory and from the
monorepo root resolve to the MLOps repository root. No nested `.git` directory
was created. DVC initially staged its generated metadata; those files were
reviewed and included in the mini-project checkpoint commit.

## Milestone 3: Generate and Track Raw Data

The fixed-seed generator was run twice; the CSV checksum was identical across
runs. It creates 1,200 synthetic transactions, adds 8 duplicate rows, and
sets 10 amounts to missing so the processing step can demonstrate cleanup.

```bash
.venv/bin/python src/data/generate_data.py
.venv/bin/python src/data/generate_data.py
head data/raw/transactions.csv
.venv/bin/dvc add data/raw/transactions.csv
```

The observed dataset summary was:

```text
rows=1208 duplicates=8 missing_amount=10 fraud_rows=71
```

DVC created `data/raw/transactions.csv.dvc` with MD5
`3dca1b854c4793c6e49948e0195054b4` and size `47573`, and created
`data/raw/.gitignore` containing `/transactions.csv`. The CSV remains on disk;
Git ignores it while the `.dvc` pointer remains visible for Git tracking.

The monorepo's root `.gitignore` has a general `data/` rule, so this project
has narrow exceptions for its `data/` subtree and `src/data/` scripts. These
make the pointer and source files visible without broadly unignoring other
data directories. The DVC-generated ignore entry continues to exclude just
this project's raw CSV.

Verification commands:

```bash
test -f data/raw/transactions.csv
test -f data/raw/transactions.csv.dvc
cat data/raw/transactions.csv.dvc
cat data/raw/.gitignore
git check-ignore -v data/raw/transactions.csv
git check-ignore -v data/raw/transactions.csv.dvc || echo "DVC pointer is visible to Git"
```

The raw CSV should be reported as ignored. The pointer command should produce
no ignore-rule match and print `DVC pointer is visible to Git`; `git check-ignore`
returns nonzero for this expected, non-ignored case. DVC's `md5` pointer value
is its content identifier and is not the same checksum algorithm as
`shasum -a 256`.

## Milestone 4: Reproduce Processing and Split Stages

The pipeline defines `process_data` followed by `split_data`. Activate the
project environment before reproducing so the stage commands' `python3`
resolves to this project's interpreter:

```bash
source .venv/bin/activate
dvc dag
dvc repro
dvc status
```

On the first successful run, DVC skipped the unchanged raw-data pointer,
processed the transactions, and split the clean data:

```text
Processed 1208 rows; retained 1191 clean rows
Train: 952 rows, test: 239 rows
Data and pipelines are up to date.
```

The run generated `dvc.lock`, `data/processed/clean_transactions.csv`,
`data/processed/train.csv`, and `data/processed/test.csv`. The graph showed
`data/raw/transactions.csv.dvc` feeding `process_data`, then `split_data`.

A second `dvc repro` demonstrated change detection:

```text
'data/raw/transactions.csv.dvc' didn't change, skipping
Stage 'process_data' didn't change, skipping
Stage 'split_data' didn't change, skipping
Data and pipelines are up to date.
```

The first attempt used `.venv/bin/dvc repro` without activating `.venv`.
DVC ran `python3` from system `PATH`, where pandas was unavailable, and
`process_data` failed with `ModuleNotFoundError: No module named 'pandas'`.
Activating `.venv` before `dvc repro` fixed the issue; no Python code or data
needed changing.

## Milestone 5: Train a Parameterized Model

### What the Training Stage Learns

The input label is `is_fraud`. The trainer removes `transaction_id` because
it is an identifier, removes `merchant` to keep this first model focused on
simple numeric and category features, and removes `is_fraud` from the inputs
because it is the answer the model is learning to predict. The remaining
features are `amount` and the transaction `category`.

`pd.get_dummies` converts the text category into separate numeric indicator
columns. Since a category may appear in the train split but not the test
split, the test columns are aligned to the training columns before prediction.

### Add the Parameter and Train Stage

`params.yaml` starts with:

```yaml
n_estimators: 100
```

`n_estimators` is the number of decision trees in the Random Forest. More trees
can make predictions more stable but increase training time and model size. It
is a parameter rather than a Python constant so DVC can detect its change.

The `train` stage in `dvc.yaml` uses `python3 src/models/train.py`, depends on
both train and test CSVs plus the training script, declares `n_estimators`
under `params`, saves `models/model.pkl` as a regular DVC output, and registers
`metrics.json` under `metrics` with `cache: false`.

```bash
source .venv/bin/activate
cat params.yaml
dvc repro
dvc metrics show
dvc status
```

The first training run reported:

```text
Trained RandomForestClassifier with n_estimators=100
Evaluation metrics: {'accuracy': 0.9038, 'f1_score': 0.2581}
```

`accuracy` is the proportion of predictions that match the labels. `f1_score`
balances precision and recall for the positive class. The cleaned data has 57
positive rows among 1,191 total, so a high accuracy can coexist with a much
lower F1. That is why we report both. The scores describe this synthetic
exercise only; they are not a real-world model-quality claim.

`dvc metrics show` displayed both values, `dvc status` reported that data and
pipelines were up to date, and `models/model.pkl` was created. `metrics.json`
has `cache: false`, making it a small Git-versionable report rather than a
DVC-cached large artifact. The model remains a DVC-managed output.

### Demonstrate Parameter-Driven Retraining

Change the one-line `params.yaml` value to 200, save it, then rerun:

```bash
printf 'n_estimators: 200\n' > params.yaml
dvc repro
```

DVC skipped `process_data` and `split_data`, and reran only `train`. The
training output confirmed `n_estimators=200`; `dvc.lock` recorded 200. The
reported metrics remained `accuracy: 0.9038` and `f1_score: 0.2581` on this
run, demonstrating that a parameter can change and retraining can occur
without necessarily changing rounded metrics.

Restore the planned baseline value and reproduce it from DVC's cache:

```bash
printf 'n_estimators: 100\n' > params.yaml
dvc repro
dvc status
```

DVC checked out the cached 100-tree model instead of retraining, restored
`n_estimators: 100` to `dvc.lock`, and reported the pipeline up to date. The
project is left at this baseline for the next milestone.

## Milestone 7: Configure and Push to a Local Remote

A DVC **remote** is storage for sharing cache objects; it is separate from
both Git and DVC's local cache. For this first exercise, the remote is a local
directory outside the repository. Its absolute path is machine-specific, so
the remote is configured in `.dvc/config.local` rather than the shared,
Git-tracked `.dvc/config`.

```bash
source .venv/bin/activate
mkdir -p "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc remote add --local --default learning-local \
    "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc remote list
dvc push
dvc status --cloud
```

DVC selected `learning-local` as the default, pushed five objects, and
reported `Cache and remote 'learning-local' are in sync.` The remote directory
contained five objects. No credentials are needed for this local remote.

`--local` writes the remote settings to `.dvc/config.local`, which DVC's own
ignore rules keep out of Git. This avoids committing a path specific to this
machine. The configured remote path is local to this computer; a clone needs
the remote configured again before `dvc pull`. For team use, the next step is
a shared S3-compatible object store with credentials supplied securely.

## Milestone 8: Verify a Clean Clone

Because the project lives inside the MLOps monorepo, clone the monorepo and
then enter the DVC project subdirectory. A fresh clone does not contain the
ignored virtual environment, DVC cache, raw CSV, or model binary.

```bash
clone_dir="$(mktemp -d /tmp/mlops-dvc-clone.XXXXXX)"
git clone git@github.com:bansikah22/mlops.git "$clone_dir"
cd "$clone_dir/learning/dvc/fraud-detection-mini-project"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
dvc remote add --local --default learning-local \
    "$HOME/.cache/dvc/fraud-detection-mini-project"
dvc pull
dvc status --cloud
dvc repro
dvc status
```

The clone reconfigured the local-only remote because `.dvc/config.local` is
intentionally not committed. `dvc pull` reported `5 files fetched and 5 files
added`, restoring the raw CSV, processed datasets, and model. The remote was
in sync. `dvc repro` then skipped the raw pointer and all three stages, and
`dvc status` reported `Data and pipelines are up to date.`

This demonstrates the split of responsibilities: Git supplies scripts,
configuration, pointers, lockfile, and metrics; the DVC remote supplies the
large files. The local remote works only on this computer; a real teammate
needs an accessible shared remote. The temporary clone used for this check was
removed after validation. After verifying the clone, return outside its
directory and remove only the temporary clone created above:

```bash
cd /
rm -rf "$clone_dir"
```