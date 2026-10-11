# Day 007: Test and Package the Fraud-Detection Module

## Question

The xFusionCorp Industries deployment team requires the fraud-detection module to be validated through unit tests and to be packaged as an installable Python distribution. The module's source code and a draft `pyproject.toml` file can be found at `/root/code/fraud-detection/`. Your task is to create unit tests for the module, rectify the packaging configuration, and build a compliant wheel.

The project at `/root/code/fraud-detection/` contains the module source under `src/fraud_detection/` — a `predict()` function that flags a transaction as fraud when its amount (the first feature value) exceeds `100`. The source is complete; you do not need to modify it. `pytest` and `build` are already installed. Use `python3` rather than `python`.

The end state must satisfy the following:

- **Unit tests:** `tests/test_predict.py` contains at least two tests that import `predict` from `fraud_detection` and assert on its output — one fraudulent row (amount > 100, expect `1`) and one legitimate row (amount <= 100, expect `0`); `pytest` run from the project directory passes.
- **Packaging configuration:** the corrected `pyproject.toml` satisfies every one of the following:
- a `[build-system]` section with `requires = ["setuptools>=61.0", "wheel"]` and `build-backend = "setuptools.build_meta"`;
- `name` is `fraud_detection`;
- `version` is `0.1.0`;
- `requires-python` is `>=3.10`;
- `dependencies` is `["scikit-learn", "pandas", "numpy"]`;
- pytest can import the package from `src/` — declare `[tool.pytest.ini_options]` with `pythonpath = ["src"]`.
- **Built artifact:** building the package produces a wheel named `fraud_detection-0.1.0-*.whl` under `dist/`.

## Objective

Test the prediction boundary, configure a standards-compliant Python package,
and build a wheel from the source layout.

## Concepts

- A **unit test** isolates one behavior. Here, the boundary is `100`: amounts
  above it are fraudulent; amounts equal to or below it are legitimate.
- A **src layout** keeps importable code under `src/`. Pytest needs
  `pythonpath = ["src"]` to import the package directly during tests.
- A **wheel** is the installable distribution produced by a Python build
  backend. Setuptools discovers the package under `src/` before building it.

## Inspect the Existing Project

```bash
cd /root/code/fraud-detection
find src/fraud_detection -maxdepth 2 -type f -print
cat src/fraud_detection/__init__.py
cat pyproject.toml
```

Do not modify the source module. Only add tests and repair packaging metadata.

## Add Unit Tests

Create the test directory and `tests/test_predict.py`:

```bash
mkdir -p tests
cat > tests/test_predict.py <<'EOF'
from fraud_detection import predict


def test_predict_flags_amount_above_threshold():
  assert predict([[101.0]]) == [1]


def test_predict_accepts_amount_at_threshold():
  assert predict([[100.0]]) == [0]
EOF
```

The function accepts an iterable of feature rows and returns one label per row.
The first feature is the transaction amount. The tests cover both sides of the
threshold without changing the completed implementation.

## Correct the Packaging Configuration

Replace `pyproject.toml` with this configuration:

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "fraud_detection"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["scikit-learn", "pandas", "numpy"]

[tool.pytest.ini_options]
pythonpath = ["src"]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
```

The final two Setuptools sections declare where the `fraud_detection` package
lives so it is included in the wheel.

Write the configuration from the terminal if preferred:

```bash
cat > pyproject.toml <<'EOF'
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "fraud_detection"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["scikit-learn", "pandas", "numpy"]

[tool.pytest.ini_options]
pythonpath = ["src"]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
EOF
```

## Test and Build

Run the tests, clear stale build output, then build both source and wheel
distributions using `python3`:

```bash
pytest
rm -rf dist build src/fraud_detection.egg-info
python3 -m build
```

## Verify

Confirm the tests pass and the required wheel is present:

```bash
pytest
ls -lh dist/
find dist -maxdepth 1 -type f -name 'fraud_detection-0.1.0-*.whl' -print
```

Expected results:

- Pytest reports two passing prediction tests.
- `dist/` contains `fraud_detection-0.1.0-*.whl`.

Optionally inspect the wheel contents to verify the package was included:

```bash
python3 -m zipfile -l dist/fraud_detection-0.1.0-*.whl
```

## Validation Evidence

The unit tests passed and the package build produced the required wheel:

![Day 7 test and package validation output](day-7-mlops.png)

## Completion Notes

After validation, add terminal output or screenshot evidence, change Day 007 in
the parent index to `Completed`, and commit the learning documentation.

## References

- [Python Packaging User Guide: src layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Setuptools package discovery](https://setuptools.pypa.io/en/latest/userguide/package_discovery.html)
- [Pytest configuration](https://docs.pytest.org/en/stable/reference/customize.html)
- [Python build frontend](https://build.pypa.io/)