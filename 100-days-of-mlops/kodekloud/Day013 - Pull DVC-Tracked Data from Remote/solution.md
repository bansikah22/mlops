# Day 013: Pull DVC-Tracked Data from Remote

## Question

A new team member at xFusionCorp Industries has cloned the fraud-detection repository onto a fresh machine. Although the DVC remote is correctly configured to point to the team's SeaweedFS bucket, the `dvc pull` command is failing. Your task is to diagnose the cause of this failure, correct the configuration as needed, and successfully pull the dataset.

A cloned project exists at `/root/code/fraud-detection/` with DVC initialised and the `data/raw/transactions.csv.dvc` pointer file present, but the dataset itself is missing from disk and from the local DVC cache.

SeaweedFS is already running on the controlplane and the dataset has already been pushed to the **dvc-storage** bucket — open the **SeaweedFS Filer** button at the top of the lab and navigate to `/buckets/dvc-storage/` to confirm the object is there.

- **S3 endpoint:** `http://localhost:8333`
- **Credentials:** `weedadmin` / `weedadmin123`
Run `dvc pull` to see it fail, then inspect `.dvc/config` against the endpoint and credentials above.

Acceptance criteria:

- The `s3` remote in `.dvc/config` reaches SeaweedFS with the access key (`access_key_id`) `weedadmin` and the secret key (`secret_access_key`) `weedadmin123`.
- After the pull, `data/raw/transactions.csv` is present on disk and its content matches the hash recorded in the `.dvc` pointer.

## Objective

Diagnose the remote authentication failure, restore the supplied lab credentials,
and retrieve the exact dataset version described by the existing pointer.

## Tools and Flow

- **Git:** provides the cloned code and `transactions.csv.dvc` metadata, not
  the dataset contents.
- **DVC:** reads the pointer's content hash, downloads the corresponding object
  into the local cache, and checks it out as `data/raw/transactions.csv`.
- **DVC S3 backend:** authenticates to SeaweedFS using `access_key_id` and
  `secret_access_key` at the configured S3 endpoint.
- **SeaweedFS:** holds the existing dataset object in `dvc-storage`.
- **md5sum:** independently computes the restored CSV's MD5 checksum for
  comparison with the pointer's `md5` field.

```text
Git clone -> transactions.csv.dvc (expected hash)
    -> dvc pull -> SeaweedFS S3 API (localhost:8333)
    -> local DVC cache -> data/raw/transactions.csv
    -> compare dataset checksum with the pointer
```

Unlike Day 12's upload, this exercise downloads an already stored object. Do
not run `dvc add` to regenerate the pointer: it identifies the required dataset
version and must remain unchanged.

## Inspect the Failure

Run on the control-plane host:

```bash
cd /root/code/fraud-detection
dvc pull
dvc remote list
dvc config core.remote
dvc config remote.s3.url
dvc config remote.s3.endpointurl
```

[<img src="day-13-mlops-image-1.png" alt="DVC pull fails with Unable to locate credentials despite the correct default remote, bucket, and endpoint." width="900">](day-13-mlops-image-1.png)

The captured failure is `Unable to locate credentials`. The default remote,
bucket, and endpoint are correct, so the missing credentials explain why DVC
cannot download the existing object.

The first pull is expected to fail. Inspect `.dvc/config` in the lab editor
and compare its two credential fields with the supplied lab credentials.
The remote should already use `s3://dvc-storage` and
`http://localhost:8333`. Authentication errors support a credential mismatch;
connection or missing-object errors require checking the endpoint or bucket
instead.

Open **SeaweedFS Filer** and browse `/buckets/dvc-storage/` to confirm the
remote object exists. This distinguishes an authentication problem from an
empty bucket. Avoid displaying credentials in screenshots.

## Correct Credentials and Pull

The following values are the exercise's supplied lab credentials, not
production secrets. Modify the existing `s3` remote in `.dvc/config`:

```bash
cd /root/code/fraud-detection
dvc remote modify s3 access_key_id weedadmin
dvc remote modify s3 secret_access_key weedadmin123
dvc pull -r s3
```

[<img src="day-13-mlops-image-2.png" alt="Successful DVC pull restores data/raw/transactions.csv with one file fetched and one file added." width="900">](day-13-mlops-image-2.png)

After configuring the supplied lab credentials, DVC reports
`1 file fetched and 1 file added` and lists `data/raw/transactions.csv` as
added to the workspace. This screenshot includes the exercise's published
lab credentials; never include production credentials in documentation.

`-r s3` explicitly selects the required remote. With `s3` configured as the
default, plain `dvc pull` uses the same remote. A successful pull retrieves
the missing object and creates the working-copy dataset.

The acceptance criteria specifically require these credentials in
`.dvc/config`, so do not use `--local` for this lab. In production, use
environment variables, a credential provider, or local-only configuration
instead; never commit real credentials to Git. No Git commit is required by
this exercise.

## Verify the Dataset

```bash
test -f data/raw/transactions.csv && echo "dataset exists"
cat data/raw/transactions.csv.dvc
md5sum data/raw/transactions.csv
dvc status data/raw/transactions.csv.dvc
git diff -- data/raw/transactions.csv.dvc
```

[<img src="day-13-mlops-image-3.png" alt="Restored dataset exists, its MD5 matches the DVC pointer, and DVC reports data and pipelines are up to date." width="900">](day-13-mlops-image-3.png)

The pointer and restored CSV both have MD5
`555f037ee350464f52122d087f28e857`. The pointer records a size of 446 bytes,
DVC reports `Data and pipelines are up to date.`, and the pointer diff is
empty. This verifies the dataset was recovered without changing its version.

Check all of the following before submitting:

- The file-existence check prints `dataset exists`.
- The checksum printed by `md5sum` exactly matches the `md5:` value under
  `outs:` in the pointer. Compare the full hash, not the filename.
- `dvc status` reports that the dataset and pipeline are up to date.
- `git diff` prints nothing for the pointer, confirming it was not changed.

Do not delete the restored dataset or clear the DVC cache: the downloaded
file is the required lab result.

## Validation Evidence

The lab passed, as confirmed by the user. The screenshots above document the
missing-credentials diagnosis, successful pull, restored dataset, and matching
content hash. Both acceptance criteria are satisfied.

## References

- [DVC pull](https://dvc.org/doc/command-reference/pull)
- [DVC remote modify](https://dvc.org/doc/command-reference/remote/modify)
- [DVC S3 remote configuration](https://dvc.org/doc/user-guide/data-management/remote-storage/amazon-s3)
- [DVC pointer file format](https://dvc.org/doc/user-guide/project-structure/dvc-files)
- [DVC status](https://dvc.org/doc/command-reference/status)