# Day 011: Track a Dataset with DVC

## Question

A teammate has added the transactions dataset to the xFusionCorp Industries
fraud-detection repository. However, it was committed directly to Git rather
than being tracked with DVC. Your task is to align the repository with the team
standard, ensuring that every dataset under the `data/` directory is tracked by
DVC instead of Git.

A project exists at `/root/code/fraud-detection/` with DVC already initialised.
The dataset `data/raw/transactions.csv` is currently tracked by Git, and the
team standard requires DVC to own it instead.

Acceptance criteria:

- Git no longer tracks the dataset, but the file remains on disk.
- The dataset is tracked by DVC instead: a `.dvc` pointer file exists and
  `data/raw/.gitignore` excludes the dataset itself.
- The new `.dvc` pointer and `.gitignore` are recorded in a Git commit with the
  message `Track transactions dataset with DVC`.

> Once tracking is moved to DVC, the **DVC TRACKED** section in the EXPLORER
> panel will list the dataset, confirming the extension recognises it as a
> DVC-managed file.

## Objective

Remove the dataset from Git's index without deleting it locally, add it to DVC,
and commit the DVC metadata to Git.

## Concepts

Git stores a dataset directly in repository history. DVC replaces that large
file with a small pointer file containing metadata and a content hash. The
dataset remains in the working directory and DVC's cache, while Git tracks the
pointer file and `.gitignore` rule required to reproduce the dataset state.

`git rm --cached` removes only Git's index entry; it does not delete the local
file. This is necessary before moving an already Git-tracked file to DVC.

## Move the Dataset to DVC

Run the following commands inside the existing repository. Do not use plain
`git rm`, because it would delete the working-copy dataset.

```bash
cd /root/code/fraud-detection
git rm --cached data/raw/transactions.csv
dvc add data/raw/transactions.csv
```

The `dvc add` command keeps `transactions.csv` on disk, creates the pointer
file `data/raw/transactions.csv.dvc`, and adds `transactions.csv` to
`data/raw/.gitignore`.

Stage the removal from Git together with the DVC metadata, then create the
required commit:

```bash
git add data/raw/transactions.csv.dvc data/raw/.gitignore
git commit -m "Track transactions dataset with DVC"
```

## Verify

```bash
test -f data/raw/transactions.csv && echo "dataset remains on disk"
test -f data/raw/transactions.csv.dvc && echo "DVC pointer exists"
grep -Fx 'transactions.csv' data/raw/.gitignore
git ls-files --error-unmatch data/raw/transactions.csv || echo "dataset is not tracked by Git"
git show --stat --oneline -1
git status --short
```

Expected result:

- `transactions.csv` remains on disk but `git ls-files` reports that Git no
  longer tracks it.
- `transactions.csv.dvc` and `data/raw/.gitignore` exist.
- The latest Git commit is `Track transactions dataset with DVC`.
- `git status --short` produces no output, confirming all DVC metadata is
  committed.

## Validation Evidence

Validated successfully on the control-plane lab. The dataset remained on disk,
Git stopped tracking `data/raw/transactions.csv`, and DVC generated and
committed `data/raw/transactions.csv.dvc` with `data/raw/.gitignore` using the
required commit message.

## References

- [DVC add command](https://dvc.org/doc/command-reference/add)
- [DVC get started guide](https://dvc.org/doc/start)