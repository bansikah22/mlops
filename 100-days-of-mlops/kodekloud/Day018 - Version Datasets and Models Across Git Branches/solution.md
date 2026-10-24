# Day 018: Version Datasets and Models Across Git Branches

## Question

The xFusionCorp Industries MLOps team versions datasets and models on separate Git branches so it can reproduce and roll between versions cleanly. Tag the current state as `v1.0`, create a `v2-improved` branch built on a newer dataset (which retrains the model), and confirm that switching back restores the original data and model.

A project exists at `/root/code/fraud-detection/` with a working DVC pipeline (it processes the data and trains a model) and the baseline `data/raw/transactions.csv` already tracked.

An improved dataset has been pre-staged at `/root/code/fraud-detection/data/raw/transactions_v2.csv` and is visible in the file explorer. Do not delete this file.

Acceptance criteria:

- On the main branch, the current state is tagged `v1.0`.
- A branch named `v2-improved` holds the v2 state: the tracked dataset carries the contents of the v2 file (re-tracked with DVC), the pipeline has been re-run so `models/model.pkl` is retrained and versioned alongside the dataset, and the changes are committed.
- Back on the main branch, the v1 dataset and model are restored on disk, matching the hashes recorded by the `v1.0` tag.

> The DVC extension's **DVC TRACKED** section in the EXPLORER panel reflects the tracked dataset and model for the branch you currently have checked out. To compare the exact hashes recorded on each branch, use `git show <ref>:dvc.lock` or `dvc status`.

## Concepts

Git versions the dataset pointer and `dvc.lock`, which records the trained
model's hash. A tag or branch captures this metadata alongside the code.
Switching Git branches restores the metadata; `dvc checkout` restores the
matching dataset and model from DVC's cache.

## Follow the Steps

Run these commands on **controlplane**. Preserve `transactions_v2.csv`.

### 1. Inspect and tag the baseline

```bash
cd /root/code/fraud-detection
git branch --show-current
git status --short
dvc status
sha256sum data/raw/transactions.csv models/model.pkl
git tag v1.0
```

Start on `main` with the baseline metadata committed and DVC up to date.
Keep the two printed checksums for comparison after restoring v1.

### 2. Create and build the v2 branch

```bash
git checkout -b v2-improved
cp data/raw/transactions_v2.csv data/raw/transactions.csv
dvc add data/raw/transactions.csv
dvc repro
```

`cp` preserves the supplied v2 file. `dvc add` updates the dataset pointer;
`dvc repro` reruns the affected stages, including training, and records the
new model hash in `dvc.lock`.

### 3. Commit the v2 state

```bash
git status --short
git add data/raw/transactions.csv.dvc dvc.lock
git add -u
git diff --cached --stat
git commit -m "Update dataset to v2 and retrain model"
```

Review the staged files. `git add -u` includes changed tracked reports, if
present, without adding an untracked v2 CSV. Do not commit the model binary
or datasets directly to Git.

### 4. Return to main and restore v1

```bash
git checkout main
dvc checkout
```

Git restores the v1 pointer and lockfile; DVC restores the corresponding CSV
and model. Do not retrain to restore an existing version.

### 5. Verify

```bash
sha256sum data/raw/transactions.csv models/model.pkl
dvc status
git tag -l v1.0
git branch
test -f data/raw/transactions_v2.csv && echo "v2 source preserved"
git show v1.0:dvc.lock
git show v2-improved:dvc.lock
```

Both restored checksums must match step 1. Confirm DVC is up to date, `main`
is checked out, `v1.0` and `v2-improved` exist, and the v2 source is preserved.
Leave this state in place and click **Verify**. No remote push is required.

## Validation Evidence

The user confirmed successful lab verification: the baseline was tagged
`v1.0`, the updated dataset and retrained model were committed on
`v2-improved`, and the original dataset and model were restored on `main`.

## References

- [DVC data and model versioning](https://dvc.org/doc/use-cases/versioning-data-and-models)
- [DVC checkout](https://dvc.org/doc/command-reference/checkout)
- [DVC add](https://dvc.org/doc/command-reference/add)
- [DVC repro](https://dvc.org/doc/command-reference/repro)