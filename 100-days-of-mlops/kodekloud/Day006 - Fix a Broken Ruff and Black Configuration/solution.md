# Day 006: Fix a Broken Ruff and Black Configuration

## Question

The xFusionCorp Industries ML team enforces code quality standards using `ruff` and `black` for every pull request. The current project located at `/root/code/fraud-detection/` is failing both tools. Apply the necessary modifications to ensure it passes the checks for both `ruff` and `black`.

The project at `/root/code/fraud-detection/` contains a `pyproject.toml` and sample sources under `src/`. `ruff` and `black` are already installed. From the project directory, run `ruff check src/` and `black --check src/` to see how they currently fail.

The end state must satisfy the following:

- `ruff` and `black` are both configured with a line length of `120`.
- `ruff` lint rule selection includes `E`, `F`, `W`, and `I`.
- Running `ruff check src/` from the project directory exits with status `0`.
- Running `black --check src/` from the project directory exits with status `0`.

## Objective

Configure Ruff and Black consistently, then correct the source files until the
lint and formatting checks both pass.

## Concepts

- **Black** is an opinionated formatter. `black --check` reports files that
  would change but does not modify them.
- **Ruff** is a fast linter. `E`, `F`, `W`, and `I` enable pycodestyle errors,
  Pyflakes findings, pycodestyle warnings, and import-sorting checks.
- Both tools read their project settings from `pyproject.toml`, keeping local
  development and pull-request checks consistent.

## Inspect the Current Failures

```bash
cd /root/code/fraud-detection
cat pyproject.toml
ruff check src/
black --check src/
```

The initial failures identify whether the configuration, source formatting, or
both need repair.

## Configure the Tools

Edit `pyproject.toml` so it contains these settings. Keep unrelated project
metadata intact.

```toml
[tool.black]
line-length = 120

[tool.ruff]
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "W", "I"]
```

The `line-length` values must match. Ruff's `select` setting belongs under
`[tool.ruff.lint]` in current Ruff configuration.

## Repair the Sources

Ask Ruff to apply safe fixes, then let Black format the source directory:

```bash
ruff check src/ --fix
black src/
```

Review any remaining Ruff findings and fix them manually. Typical repairs
include removing unused imports, arranging imports into the required order, and
breaking overlong expressions where necessary.

Run the checks again:

```bash
ruff check src/
black --check src/
```

Both commands must exit with status `0`.

## Verify

Confirm the required configuration is present:

```bash
grep -A1 '^\[tool.black\]' pyproject.toml
grep -A1 '^\[tool.ruff\]$' pyproject.toml
grep -A1 '^\[tool.ruff.lint\]' pyproject.toml
```

Expected configuration:

```text
line-length = 120
select = ["E", "F", "W", "I"]
```

Then run the final checks:

```bash
ruff check src/
black --check src/
```

Expected result:

```text
All checks passed!
All done! ... files would be left unchanged.
```

## Validation Evidence

The lab completed successfully after Ruff fixed the unused import and Black
reformatted the source. The final Ruff and Black checks both passed:

![Day 6 Ruff and Black validation output](day-6-mlops.png)

## Completion Notes

After validation, add terminal output or screenshot evidence, change Day 006 in
the parent index to `Completed`, and commit the learning documentation.

## References

- [Ruff configuration](https://docs.astral.sh/ruff/configuration/)
- [Ruff rule selection](https://docs.astral.sh/ruff/linter/)
- [Black configuration](https://black.readthedocs.io/en/stable/usage_and_configuration/the_basics.html)