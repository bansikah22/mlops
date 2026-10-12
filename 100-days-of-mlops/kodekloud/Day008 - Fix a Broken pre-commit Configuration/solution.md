# Day 008: Fix a Broken pre-commit Configuration

## Question

The xFusionCorp Industries ML team promotes code quality for every commit by utilizing `pre-commit`. A draft `.pre-commit-config.yaml` file is located in the git repository at `/root/code/fraud-detection/`. However, this configuration does not align with the team's standards, resulting in a failure when executing `pre-commit run --all-files`. Revise the configuration to ensure compliance with the team's requirements.

A git repository already exists at `/root/code/fraud-detection/` with `.pre-commit-config.yaml` and `process.py` already tracked. `pre-commit` is installed system-wide. From the project directory, run `pre-commit run --all-files` to see how the current configuration fails.

The end state must satisfy the following:

- the configuration declares these five hooks so that `pre-commit run --all-files` executes every one of them:
- `trailing-whitespace`, `end-of-file-fixer`, and `check-yaml` - All three sourced from the `pre-commit/pre-commit-hooks` repository, pinned to a current release;
- `ruff` - Sourced from the `astral-sh/ruff-pre-commit` repository, pinned to a current release;
- `black` - Sourced from the `psf/black-pre-commit-mirror` repository, pinned to a current release;
- every repository entry in the configuration includes a `rev:` field;
- the hooks are registered with git and run cleanly against the tracked files.

> **Tip:** `pre-commit autoupdate` queries each referenced repository and rewrites the `rev:` pins to the latest released tag. This is the standard way to discover current versions without looking them up by hand.

## Objective

Repair the pre-commit configuration, install it as the repository's commit
hook, and make all tracked files comply with the configured quality checks.

## Concepts

`pre-commit` runs small, version-pinned tools before a commit is accepted.
This keeps formatting and basic repository checks consistent across developer
machines and CI. A `rev:` pin makes the hook behavior reproducible; without
it, `pre-commit` cannot resolve a deterministic hook environment.

The hooks have distinct responsibilities:

| Hook | Purpose |
| --- | --- |
| `trailing-whitespace` | Removes whitespace at the end of lines. |
| `end-of-file-fixer` | Ensures a file ends with exactly one newline. |
| `check-yaml` | Parses YAML files to catch invalid syntax. |
| `ruff` | Lints Python code for common correctness and style issues. |
| `black` | Formats Python code consistently. |

## Inspect the Failure

```bash
cd /root/code/fraud-detection
cat .pre-commit-config.yaml
pre-commit run --all-files
```

The draft has three problems: it uses stale pins, points Ruff at its retired
repository, requests the nonstandard `ruff-lint` hook ID, and omits the Black
repository revision. `process.py` also has trailing whitespace, so the fixed
configuration will initially modify that tracked file.

## Correct the Configuration

Replace `.pre-commit-config.yaml` with the following. These are valid current
release pins at the time of this exercise; run `pre-commit autoupdate` afterward
to refresh them when the upstream projects release new versions.

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.0
    hooks:
      - id: ruff

  - repo: https://github.com/psf/black-pre-commit-mirror
    rev: 26.10.1
    hooks:
      - id: black
```

Write it from the terminal if preferred:

```bash
cat > .pre-commit-config.yaml <<'EOF'
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.0
    hooks:
      - id: ruff

  - repo: https://github.com/psf/black-pre-commit-mirror
    rev: 26.10.1
    hooks:
      - id: black
EOF
```

## Register and Run the Hooks

Refresh pins from upstream, install the Git hook, then run the full set against
all tracked files:

```bash
pre-commit autoupdate
pre-commit install
pre-commit run --all-files
```

The first all-files run may report changes because `trailing-whitespace`,
`end-of-file-fixer`, Ruff, or Black fixed a tracked file. Review those changes,
then run the command again:

```bash
git diff --check
git diff -- process.py .pre-commit-config.yaml
pre-commit run --all-files
```

The second run must pass all five hooks. Installing the hook means future
`git commit` commands invoke the configured checks automatically.

## Verify

```bash
grep -n 'rev:' .pre-commit-config.yaml
git config --get core.hooksPath
pre-commit run --all-files
git status --short
```

Expected result:

- Three `rev:` fields appear, one per hook repository.
- The hook runner reports all five hook names as `Passed`.
- `process.py` no longer ends its `return` line with trailing spaces.
- The Git hook is installed under the repository's `.git/hooks/` directory.

## Validation Evidence

The configuration was refreshed, registered with Git, and run against all
tracked files on the KodeKloud control-plane host. All five hooks initialized
correctly. The first run found and repaired the deliberate trailing whitespace
in `process.py`, which is the expected auto-fix behavior:

```text
[https://github.com/pre-commit/pre-commit-hooks] already up to date!
[https://github.com/astral-sh/ruff-pre-commit] already up to date!
[https://github.com/psf/black-pre-commit-mirror] already up to date!
pre-commit installed at .git/hooks/pre-commit
trim trailing whitespace.................................................Failed
- hook id: trailing-whitespace
- files were modified by this hook

Fixing process.py

fix end of files.........................................................Passed
check yaml...............................................................Passed
ruff (legacy alias)......................................................Passed
black....................................................................Passed
```

Run `pre-commit run --all-files` one more time after this repair. The final
evidence must show all five hooks as `Passed`.

## Completion Notes

After validation, capture the successful hook output as evidence, update Day
008 in the parent index to `Completed`, and commit the corrected configuration
and formatting change.

## References

- [pre-commit: configuration](https://pre-commit.com/#plugins)
- [pre-commit: autoupdating hooks](https://pre-commit.com/#pre-commit-autoupdate)
- [Ruff pre-commit integration](https://docs.astral.sh/ruff/integrations/#pre-commit)
- [Black pre-commit integration](https://black.readthedocs.io/en/stable/integrations/source_version_control.html)