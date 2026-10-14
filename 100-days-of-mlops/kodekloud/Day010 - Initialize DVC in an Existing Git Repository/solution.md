# Day 010: Initialize DVC in an Existing Git Repository

## Question

The xFusionCorp Industries ML team is implementing DVC to ensure that datasets
and model files are versioned independently from the codebase. Initialize DVC
within the existing Git repository located at `/root/code/fraud-detection/` and
record this initialization in Git.

A Git repository already exists at `/root/code/fraud-detection/` with an
initial commit.

Acceptance criteria:

- DVC is initialised inside that repository, so the standard `.dvc/` control
  directory and `.dvcignore` file exist alongside the existing Git working
  tree.
- Every file DVC produces during initialisation is recorded in a new Git commit
  with the message `Initialize DVC`.

> Once initialisation is complete, the **DVC** extension will detect the new
> `.dvc/` directory and surface the **DVC TRACKED** section in the EXPLORER
> panel together with a `DVC` indicator in the bottom status bar.

## Objective

Initialize DVC in the existing fraud-detection Git repository and commit the
generated DVC metadata as a single Git commit.

## Concepts

DVC stores its project configuration in `.dvc/` and uses `.dvcignore` to
exclude internal and generated files from DVC discovery. Git continues to
version the DVC configuration and the small `.dvc` pointer files that DVC later
creates, while DVC can store large datasets and model artifacts separately.

## Initialize DVC

Run the commands from the existing repository. Do not run `git init`, because
the exercise already provides a Git working tree with an initial commit.

```bash
cd /root/code/fraud-detection
git status --short
dvc init
```

`dvc init` creates the `.dvc/` control directory and `.dvcignore` file. Stage
every file created by this command, then make the required commit:

```bash
git add .dvc .dvcignore
git commit -m "Initialize DVC"
```

## Verify

```bash
test -d .dvc && echo ".dvc directory exists"
test -f .dvcignore && echo ".dvcignore file exists"
git show --stat --oneline -1
git status --short
```

Expected result:

- Both `.dvc/` and `.dvcignore` exist.
- The latest commit begins with `Initialize DVC` and lists the DVC-generated
  files.
- `git status --short` produces no output, confirming the generated files were
  committed.

## Validation Evidence

![Successful DVC initialization, required Git commit, and a clean Git working tree.](day-10-mlops.png)

The control-plane validation confirms `.dvc` and `.dvcignore` exist. Commit
`ef8038e` has the required `Initialize DVC` message and records
`.dvc/.gitignore`, `.dvc/config`, and `.dvcignore`. No output appears after
`git status --short`, confirming the repository is clean.

## References

- [DVC initialization documentation](https://dvc.org/doc/command-reference/init)
- [DVC get started guide](https://dvc.org/doc/start)