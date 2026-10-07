# Day 004: Add a .gitignore and Untrack Committed Artifacts

## Question

The xFusionCorp Industries fraud-detection repository was committed without a `.gitignore` file. As a result, Python caches, a trained model file, a virtual environment, notebook checkpoints, and a local secrets file have all been included in version control. Your task is to create a `.gitignore` file and appropriately stop tracking the artifacts that should not be included in Git.

The Git repository is at `/root/code/fraud-detection/`. Standard Python / ML artifacts were committed before any `.gitignore` existed, so ignoring them is not enough — a `.gitignore` never untracks files Git already tracks.

The end state must satisfy the following:

- a `.gitignore` at the repository root excludes the standard Python / ML artifacts:
- Python bytecode caches — `__pycache__/` and `*.pyc`;
- virtual environments — `venv/`;
- Jupyter checkpoints — `.ipynb_checkpoints/`;
- trained model files — `*.pkl`;
- local environment files — `.env`;
- those artifacts are removed from Git's index (while remaining on disk) and the cleanup is committed;
- the project sources remain tracked: everything under `src/fraud_detection/`, `README.md`, and `requirements.txt`.

## Objective

Define repository ignore rules, remove already committed local artifacts from
Git's index without deleting them from disk, and commit the cleanup.

## Concepts

`.gitignore` affects files Git has not started tracking. To stop tracking a
file that is already committed while preserving the local copy, use
`git rm --cached`. The `--cached` flag removes the index entry only; it does
not remove the working-tree file.

## Inspect the Current Repository

```bash
cd /root/code/fraud-detection
git status --short
git ls-files
```

## Solution

Create the root `.gitignore` with the required Python and ML artifacts:

```bash
cd /root/code/fraud-detection
cat > .gitignore <<'EOF'
__pycache__/
*.pyc
venv/
.ipynb_checkpoints/
*.pkl
.env
EOF
```

Remove matching files from the Git index only. Quoting the wildcard patterns
lets Git match tracked files rather than allowing the shell to expand them:

```bash
git rm -r --cached --ignore-unmatch __pycache__ venv .ipynb_checkpoints
git rm --cached --ignore-unmatch '*.pyc' '*.pkl' .env
```

Commit the `.gitignore` and index cleanup:

```bash
git add .gitignore
git add -u
git commit -m "chore: ignore local Python and ML artifacts"
```

## Verify

Confirm the unwanted artifacts are no longer tracked:

```bash
git ls-files | grep -E '(^|/)(__pycache__/|venv/|\.ipynb_checkpoints/|\.env$)|\.pyc$|\.pkl$' \
	&& echo 'Unexpected tracked artifact found' \
	|| echo 'No ignored artifacts are tracked'
```

Confirm required source files remain tracked:

```bash
git ls-files src/fraud_detection README.md requirements.txt
```

Confirm a local ignored artifact still exists when the lab provides one:

```bash
find . -path './.git' -prune -o \( -name '*.pkl' -o -name '.env' \) -print
git status --short
```

Expected results:

- The tracked-files check reports `No ignored artifacts are tracked`.
- `src/fraud_detection/`, `README.md`, and `requirements.txt` remain listed by
	Git.
- Ignored model, environment, cache, or virtual-environment files remain on
	disk but are absent from `git status`.
- The cleanup commit is present in `git log -1 --oneline`.

## Completion Notes

After validation, add terminal output or screenshot evidence, update Day 004
in the parent index to `Completed`, and commit the learning documentation.

## References

- [Git documentation: gitignore](https://git-scm.com/docs/gitignore)
- [Git documentation: git rm](https://git-scm.com/docs/git-rm)
