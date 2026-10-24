# Day 019: Complete a Production DVC Pipeline with SeaweedFS Remote

## Question

Complete the xFusionCorp Industries fraud-detection production DVC pipeline. Three stages are already wired in `dvc.yaml`, two remain, and the pipeline must finish as a reproducible, SeaweedFS-backed, v1.0-tagged release.

A project exists at `/root/code/ml-pipeline/` with Git and DVC initialised. The `params.yaml` is in place and the `.dvc/config` is pre-configured to push to the SeaweedFS bucket `dvc-storage` at `http://localhost:8333`.

The `ingest`, `validate`, and `preprocess` stages are already declared in `dvc.yaml`, but one of them is misconfigured and prevents `dvc repro` from completing — run `dvc repro` to see it fail. The two scripts for the remaining stages are pre-staged at `/root/code/ml-pipeline/scripts-staging/train.py` and `scripts-staging/evaluate.py`, and belong in `scripts/`.

Acceptance criteria:

- The misconfigured existing stage is corrected so `dvc repro` can complete.
- Two further stages are declared in `dvc.yaml`:
- `train` – Depends on the preprocessed dataset and `scripts/train.py`; reads `n_estimators`, `max_depth`, `test_size`, and `random_seed` from `params.yaml`; outputs `models/model.pkl` and `data/processed/test_split.csv`; declares `metrics.json` as a DVC metric with `cache: false`.
- `evaluate` – Depends on `models/model.pkl`, `data/processed/test_split.csv`, and `scripts/evaluate.py`; outputs `reports/evaluation.json` declared with `cache: false`.
- The full pipeline has been reproduced, the cache pushed to the SeaweedFS remote, and the current state tagged `v1.0`.
- Every change is committed to Git so the release is fully captured.

> Open the **SeaweedFS Filer** button at the top of the lab and navigate to `/buckets/dvc-storage/` to confirm that the bucket holds the pushed artefacts under the `files/md5/...` layout.

## Concepts

DVC runs stages in dependency order and records artifact hashes in `dvc.lock`.
SeaweedFS provides S3-compatible storage for cached datasets and models.
Non-cached metrics/reports stay Git-versionable. Tagging the final Git commit
names the release containing the pipeline, scripts, parameters, and hashes.

## Follow the Steps

Run these commands on **controlplane**, inside the supplied lab repository.

### 1. Inspect the failure

```bash
cd /root/code/ml-pipeline
dvc repro
cat dvc.yaml
cat scripts/preprocess.py
```

The expected failure is that `data/processed/cleaned.csv` does not exist.
The script actually writes `data/processed/clean.csv`. In `dvc.yaml`, correct
the `preprocess` stage's output to `data/processed/clean.csv`. Preserve its
other settings and the existing stages.

### 2. Copy the remaining scripts

```bash
cp scripts-staging/train.py scripts/train.py
cp scripts-staging/evaluate.py scripts/evaluate.py
```

Use the provided scripts unchanged; the pipeline configuration is the work
required here.

### 3. Declare train and evaluate

Run each command separately. `dvc stage add` writes the stage definition to
`dvc.yaml`; it does not execute the training or evaluation yet.

```bash
dvc stage add -n train -d data/processed/clean.csv -d scripts/train.py -p n_estimators,max_depth,test_size,random_seed -o models/model.pkl -o data/processed/test_split.csv -M metrics.json python3 scripts/train.py
```

```bash
dvc stage add -n evaluate -d models/model.pkl -d data/processed/test_split.csv -d scripts/evaluate.py -O reports/evaluation.json python3 scripts/evaluate.py
```

`-d` declares dependencies; `-p` tracks parameters. `-o` creates cached
outputs, `-M` declares a metric with `cache: false`, and `-O` declares a
regular output with `cache: false`. Check both new stages in `dvc.yaml`.

### 4. Reproduce and push

```bash
dvc repro
dvc dag
dvc metrics show
cat reports/evaluation.json
dvc push
dvc status --cloud
```

Confirm the pipeline completes and the cache push succeeds. The DAG should
show `ingest`, `validate`, `preprocess`, `train`, and `evaluate` connected by
their dependencies. Open **SeaweedFS Filer** and check for objects under
`/buckets/dvc-storage/files/md5/`.

### 5. Commit and tag the release

```bash
git status --short
git add .
git diff --cached --stat
git commit -m "Complete production DVC pipeline"
git tag v1.0
```

Review the staged changes before committing. DVC's ignore rules should exclude
cached artifacts, while the scripts, pipeline/lockfile, parameters, metrics,
reports, and ignore files are captured. Tag **after** the final commit so
`v1.0` refers to the completed release. Do not overwrite an existing tag.

### 6. Verify

```bash
dvc status
dvc metrics show
dvc status --cloud
test -s models/model.pkl && echo "model exists"
test -s data/processed/test_split.csv && echo "test split exists"
test -s reports/evaluation.json && echo "evaluation report exists"
git status --short
git log -1 --oneline
git rev-parse HEAD
git rev-parse v1.0
```

The pipeline and remote should be in sync, the Git working tree should be
clean, and the two commit hashes must match. Confirm the bucket objects in
the Filer UI, then click **Verify**. Keep the artifacts and tag in place.

## Validation Evidence

The supplied controlplane output confirms:

- After correcting `cleaned.csv` to `clean.csv`, preprocessing, training, and
	evaluation completed; unchanged ingestion and validation stages were skipped.
- Accuracy and F1 were both `1.0`. Evaluation also reported precision and
	recall of `1.0` on four test samples. These small lab results are not evidence
	of production model quality.
- `dvc push` uploaded three files, and remote `s3` was in sync afterward.
- Commit `aa34255` (`Complete production DVC pipeline`) captured seven changed
	files, and `git status --short` produced no output.
- `HEAD` and `v1.0` both resolved to
	`aa342557de69f2f865f2e1dd84e8dbdf1dabdf62`.

The user confirmed that the lab's **Verify** check passed successfully.

## References

- [DVC stage add](https://dvc.org/doc/command-reference/stage/add)
- [DVC repro](https://dvc.org/doc/command-reference/repro)
- [DVC push](https://dvc.org/doc/command-reference/push)
- [DVC S3-compatible remotes](https://dvc.org/doc/user-guide/data-management/remote-storage/amazon-s3)