# Day 005: Fix a Broken ML Workflow Makefile

## Question

The xFusionCorp Industries Machine Learning team utilizes a Makefile to streamline essential tasks such as data processing, training, testing, and cleanup. A preliminary `Makefile` can be found at `/root/code/fraud-detection/Makefile`, but the execution of `make all` does not yield successful completion. Ensure that the Makefile is aligned with the team's standards.

A Makefile lives in `/root/code/fraud-detection/`. Run `make all` from the project directory to see how it currently fails.

The end state must satisfy the following:

- the Makefile declares these six targets and behaviour:
- `setup` – Creates a virtual environment at `mlops-venv/` and installs dependencies from `requirements.txt`;
- `data` – Runs `python3 src/data/process_data.py`;
- `train` – Runs `python3 src/models/train.py`;
- `test` – Runs `pytest tests/`;
- `clean` – Recursively removes every `__pycache__` directory, removes `.pytest_cache`, and clears the contents of `models/`;
- `all` – Runs `setup`, `data`, `train`, and `test` in that order;
- all six target names are declared as `.PHONY` so that Make never confuses them with files of the same name;
- `make all` completes without error.
Makefile recipes must be indented with a real tab character, not spaces. Make rejects any recipe that is not tab-indented.

## Objective

Repair the ML workflow Makefile so its targets use the required commands,
declare phony behavior, execute in the expected order, and clean generated
files safely.

## Concepts

Make targets describe named tasks and their dependencies. `.PHONY` prevents a
file with the same name as a task from causing Make to skip the recipe.
Recipes must begin with a literal tab. The `all` target depends on the four
workflow stages, so Make runs them from left to right when none can be skipped.

## Inspect the Current Makefile

```bash
cd /root/code/fraud-detection
cat -vet Makefile
make all
```

`cat -vet` shows recipe tabs as `^I`, which helps diagnose space-indentation
errors.

## Observed Problem

The supplied Makefile has these defects:

- `data` is indented with spaces instead of a recipe tab, so Make stops with a
	`missing separator` error.
- `all` depends on `setup train test`, omitting the required `data` stage.
- The targets are not declared `.PHONY`.
- `clean` removes only the root `__pycache__` directory and does not remove
	nested caches, `.pytest_cache`, or the contents of `models/`.

## Solution

Replace the Makefile with the following. The lines under each target begin with
a real tab character:

```makefile
.PHONY: setup data train test clean all

setup:
	python3 -m venv mlops-venv
	mlops-venv/bin/python -m pip install --upgrade pip
	mlops-venv/bin/python -m pip install -r requirements.txt

data:
	python3 src/data/process_data.py

train:
	python3 src/models/train.py

test:
	pytest tests/

clean:
	find . -type d -name '__pycache__' -prune -exec rm -rf {} +
	rm -rf .pytest_cache
	find models -mindepth 1 -maxdepth 1 -exec rm -rf {} +

all: setup data train test
```

Write it from the terminal with a quoted heredoc, then run the complete
workflow:

```bash
cd /root/code/fraud-detection
cat > Makefile <<'EOF'
.PHONY: setup data train test clean all

setup:
	python3 -m venv mlops-venv
	mlops-venv/bin/python -m pip install --upgrade pip
	mlops-venv/bin/python -m pip install -r requirements.txt

data:
	python3 src/data/process_data.py

train:
	python3 src/models/train.py

test:
	pytest tests/

clean:
	find . -type d -name '__pycache__' -prune -exec rm -rf {} +
	rm -rf .pytest_cache
	find models -mindepth 1 -maxdepth 1 -exec rm -rf {} +

all: setup data train test
EOF

make all
```

## Verify

Confirm all six targets are declared phony and every recipe begins with a tab:

```bash
grep '^\.PHONY: setup data train test clean all$' Makefile
cat -vet Makefile
```

Run the cleanup target and confirm caches and model-directory contents are
removed:

```bash
make clean
find . -type d -name '__pycache__'
test ! -e .pytest_cache
find models -mindepth 1 -maxdepth 1 -print
```

Run the full workflow again after cleanup:

```bash
make all
```

Expected results:

- `cat -vet Makefile` shows `^I` at the beginning of every recipe line.
- `make clean` removes all `__pycache__` directories, `.pytest_cache`, and all
  contents under `models/`.
- `make all` executes setup, data processing, training, and tests successfully
  in that order.

## Completion Notes

After validation, add terminal output or screenshot evidence, update Day 005
in the parent index to `Completed`, and commit the learning documentation.

## References

- [GNU Make manual: phony targets](https://www.gnu.org/software/make/manual/html_node/Phony-Targets.html)
- [GNU Make manual: recipe syntax](https://www.gnu.org/software/make/manual/html_node/Recipes.html)