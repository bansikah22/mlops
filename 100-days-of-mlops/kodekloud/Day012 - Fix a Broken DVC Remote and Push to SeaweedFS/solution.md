# Day 012: Fix a Broken DVC Remote and Push to SeaweedFS

## Question

The xFusionCorp Industries ML team uses SeaweedFS as the shared S3-compatible object store for DVC-tracked data. A `.dvc/config` already declares a remote called `s3` for the fraud-detection project, but `dvc push` currently fails. Correct the configuration and push the tracked data into the SeaweedFS bucket.

A project exists at `/root/code/fraud-detection/` with DVC initialised and `data/raw/transactions.csv` already tracked.

SeaweedFS is already running on the controlplane:

- **S3 endpoint:** `http://localhost:8333`
- **Filer UI:** open the **SeaweedFS Filer** button at the top of the lab (forwarded port 8888) – buckets are visible under `/buckets/`.
- **Credentials:** `weedadmin` / `weedadmin123` (already set in `.dvc/config`)
- **Bucket name:** `dvc-storage` (already created and visible in the Filer UI under `/buckets/dvc-storage`)
Run `dvc push` to see it fail, then inspect `.dvc/config` against the endpoint, bucket, and credentials above.

Acceptance criteria:

- The remote called `s3` points at the `dvc-storage` bucket using `s3://`, uses the correct SeaweedFS S3 endpoint URL, and is marked as the default remote.
- After the push, the **dvc-storage** bucket in the SeaweedFS Filer UI contains at least one object under the `files/md5/...` prefix.

## Objective

Repair the existing remote without recreating the bucket or retracking the CSV,
then upload the DVC cache to SeaweedFS.

## Tools and Flow

- **DVC:** reads the dataset pointer and uploads the corresponding cached data
  with `dvc push`. Remote configuration is managed with `dvc remote modify`.
- **S3 support:** DVC's S3 backend communicates with SeaweedFS using its
  S3-compatible API. No AWS account is needed for this local lab.
- **SeaweedFS:** stores the uploaded objects in the existing `dvc-storage`
  bucket. The Filer UI provides a separate way to inspect those objects.
- **Git:** tracks the pointer and shared remote settings, not the CSV contents.

The data flow is:

```text
transactions.csv.dvc -> local DVC cache -> dvc push
    -> SeaweedFS S3 API (localhost:8333)
    -> dvc-storage/files/md5/...
```

The remote URL `s3://dvc-storage` identifies the bucket. The separate
`endpointurl` setting identifies the server implementing the S3 API. Port
8888 is for the Filer UI, not for DVC uploads. Here, `localhost` refers to the
control-plane host where the commands run.

## Inspect the Failure

Run on the control-plane lab host:

```bash
cd /root/code/fraud-detection
dvc push
dvc remote list
dvc config core.remote
dvc config remote.s3.url
dvc config remote.s3.endpointurl
```

[<img src="day-12-mlops-image-1.png" alt="Initial DVC push failure with no default remote and an incorrect bucket URL." width="900">](day-12-mlops-image-1.png)

The captured run shows no default remote is selected and the bucket URL is
incorrectly set to `s3://dvc-wrong-bucket`.

The initial push is expected to fail. An unset configuration key can also
produce an error during inspection. Inspect `.dvc/config` in the lab editor
to compare its credentials with the supplied lab values; do not share secrets
in screenshots or commit new credentials.

## Repair and Push

Modify the existing remote and preserve its already configured credentials:

```bash
cd /root/code/fraud-detection
dvc remote modify s3 url s3://dvc-storage
dvc remote modify s3 endpointurl http://localhost:8333
dvc remote default s3
dvc push
```

[<img src="day-12-mlops-image2.png" alt="DVC remote configuration repair followed by one file successfully pushed." width="900">](day-12-mlops-image2.png)

The corrected configuration allows the upload to complete: `1 file pushed`.

There is no need to run `dvc init`, `dvc add`, or create a new bucket. This
exercise does not require a Git commit or any additional remote options.

In real projects, keep credentials in environment variables or local-only
configuration rather than the Git-tracked `.dvc/config`. The existing lab
credentials are left unchanged for this exercise.

## Verify

Check the effective settings and confirm the remote has the tracked data:

```bash
dvc config core.remote
dvc config remote.s3.url
dvc config remote.s3.endpointurl
dvc status --cloud
```

[<img src="day-12-mlops-image3.png" alt="Verified default remote, bucket URL, endpoint, and synchronized DVC cache." width="900">](day-12-mlops-image3.png)

The captured verification confirms: `Cache and remote 's3' are in sync.`

Expected settings:

```text
s3
s3://dvc-storage
http://localhost:8333
```

The push must exit successfully. If the object was already uploaded, DVC can
report that everything is up to date instead of transferring it again.
`dvc status --cloud` should report that the cache and remote are in sync.

Open **SeaweedFS Filer** at the top of the lab, then browse:

```text
/buckets/dvc-storage/files/md5/
```

Open a hash-prefix directory and confirm it contains at least one object.

[<img src="day-12-mlops-image4.png" alt="SeaweedFS Filer showing the uploaded object under dvc-storage/files/md5/82/." width="900">](day-12-mlops-image4.png)

The Filer UI shows a 218-byte object under
`/buckets/dvc-storage/files/md5/82/`. This confirms the uploaded data is stored
under the required `files/md5/...` prefix, satisfying the second acceptance
criterion. DVC stores data by content hash, so the object need not be named
`transactions.csv`.

Together, these captures verify both the corrected remote configuration and
the successful upload to the required SeaweedFS bucket.

Do not delete the bucket or remote objects: they are the required lab result.

## References

- [DVC S3 remotes](https://dvc.org/doc/user-guide/data-management/remote-storage/amazon-s3)
- [DVC remote modify](https://dvc.org/doc/command-reference/remote/modify)
- [DVC remote default](https://dvc.org/doc/command-reference/remote/default)
- [DVC push](https://dvc.org/doc/command-reference/push)
- [DVC status](https://dvc.org/doc/command-reference/status)
- [SeaweedFS](https://github.com/seaweedfs/seaweedfs)