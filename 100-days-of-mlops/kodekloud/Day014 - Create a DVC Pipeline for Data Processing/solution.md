# Day 014: Create a DVC Pipeline for Data Processing

## Question

The xFusionCorp Industries ML team utilizes DVC pipelines to ensure the reproducibility of data processing. The fraud-detection project has the processing scripts and raw data in place but does not yet define a pipeline. Define a two-stage DVC pipeline so the data processing runs reproducibly from start to finish with `dvc repro`.

A project exists at `/root/code/fraud-detection/` with DVC initialised. The scripts are at `src/data/process_data.py` and `src/data/split_data.py`, and the raw input is at `data/raw/transactions.csv`. Do not modify the Python files or the input data.

Acceptance criteria:

- A `dvc.yaml` defines two stages:
- `process_data` – runs `python3 src/data/process_data.py`; depends on `data/raw/transactions.csv` and `src/data/process_data.py`; produces `data/processed/clean_transactions.csv`.
- `split_data` – runs `python3 src/data/split_data.py`; depends on `data/processed/clean_transactions.csv` (the upstream stage's output, so DVC chains the stages) and `src/data/split_data.py`; produces `data/processed/train.csv` and `data/processed/test.csv`.
- The pipeline has been reproduced so both stages execute in order and `dvc.lock` is written, and `dvc status` reports no stale stages.

> Use `python3` (not `python`) in the stage commands. Once the pipeline is valid, `dvc dag` prints the dependency graph showing how the two stages chain together.

## Objective

Define and execute the existing data-processing scripts through DVC without
changing either script or the raw dataset.

## Tools and Flow

- **DVC:** uses the `stages`, `cmd`, `deps`, and `outs` fields in `dvc.yaml`
  to determine execution order and detect changes.
- **Python 3:** executes the supplied processing and splitting scripts. Their
  existing libraries and processing logic are left unchanged.
- **dvc.lock:** records the reproduced stage commands and dependency/output
  hashes. DVC generates this file; do not write it by hand.

```text
data/raw/transactions.csv + src/data/process_data.py
    -> process_data
    -> data/processed/clean_transactions.csv + src/data/split_data.py
    -> split_data
    -> data/processed/train.csv + data/processed/test.csv
```

The shared `clean_transactions.csv` path connects the two stages. Listing
the stages in order is not enough: the downstream dependency tells DVC to
run processing before splitting. Including each script as a dependency also
allows DVC to detect changes to processing code.

## Define the Pipeline

On controlplane, open `/root/code/fraud-detection/` and create `dvc.yaml` at
the repository root with exactly this content:

```yaml
stages:
  process_data:
    cmd: python3 src/data/process_data.py
    deps:
      - data/raw/transactions.csv
      - src/data/process_data.py
    outs:
      - data/processed/clean_transactions.csv
  split_data:
    cmd: python3 src/data/split_data.py
    deps:
      - data/processed/clean_transactions.csv
      - src/data/split_data.py
    outs:
      - data/processed/train.csv
      - data/processed/test.csv
```

Use spaces for YAML indentation, not tabs. Do not change the scripts or
input file, rerun `dvc init`, or add the entire `data/processed/` directory
as an output: each stage must own only its listed output files.

## Reproduce the Pipeline

Run from the repository root so the relative paths resolve correctly:

```bash
cd /root/code/fraud-detection
dvc repro
```

The first reproduction should run `process_data`, followed by `split_data`,
and generate `dvc.lock`. Defining `dvc.yaml` alone does not execute the
pipeline or satisfy the reproduction requirement.

## Verify

```bash
test -f dvc.lock && echo "lockfile exists"
test -f data/processed/clean_transactions.csv && echo "clean dataset exists"
test -f data/processed/train.csv && echo "training dataset exists"
test -f data/processed/test.csv && echo "test dataset exists"
dvc dag
dvc status
git diff -- src/data/process_data.py src/data/split_data.py data/raw/transactions.csv
```

[<img src="day-14-mlops.png" alt="DVC pipeline stages, lockfile, dependency graph, and up-to-date status." width="900">](day-14-mlops.png)

The screenshot confirms `dvc.yaml` and `dvc.lock` exist, the DAG contains
`process_data` followed by `split_data`, and DVC reports `Data and pipelines
are up to date.` The Python scripts and raw input were not modified.

Confirm the following:

- All four file checks print their confirmation messages.
- `dvc dag` shows `process_data` feeding `split_data`; an existing raw-data
  pointer stage may also appear in the graph.
- `dvc status` reports `Data and pipelines are up to date.` with no stale
  stages.
- The Git diff for the scripts and raw dataset is empty.

An optional second `dvc repro` should skip unchanged stages rather than
running them again. This demonstrates DVC's change detection.

Do not remove the outputs or `dvc.lock` after verification. No Git commit or
remote push is required by the stated acceptance criteria.

## Validation Evidence

The control-plane validation passed. The screenshot above records the
reproduced pipeline, generated lockfile, expected stage dependency graph, and
clean DVC status.

## References

- [DVC pipeline files](https://dvc.org/doc/user-guide/project-structure/dvcyaml-files)
- [DVC repro](https://dvc.org/doc/command-reference/repro)
- [DVC dag](https://dvc.org/doc/command-reference/dag)
- [DVC status](https://dvc.org/doc/command-reference/status)