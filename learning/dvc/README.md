# DVC Learning Roadmap

## Goal

Build a practical understanding of how DVC versions data and models alongside
Git, makes machine-learning pipelines reproducible, and supports experiment
comparison. This roadmap defines the topics to master before documenting the
hands-on mini-project as a separate, command-by-command walkthrough.

## Topics to Master

| Topic | What to understand | Commands and files to practice |
| --- | --- | --- |
| DVC and Git foundations | What belongs in Git versus DVC; pointers, content hashes, local cache, and why large artifacts are handled separately | `dvc --version`, `git status`, `.dvc/`, `.dvcignore` |
| Initialize a DVC project | Add DVC to an existing Git repository and understand the generated metadata | `dvc init`, `git status`, `.dvc/config` |
| Track data and models | Create a DVC pointer, keep the artifact out of Git, and understand the generated ignore rule | `dvc add`, `git add`, `git commit`, `.dvc` pointer files |
| DVC cache and workspace state | Understand cache versus working-copy files, detect missing or changed data, and restore tracked files | `dvc status`, `dvc checkout`, `dvc fetch` |
| Configure remote storage | Configure a default remote, use S3-compatible storage, and keep credentials secure | `dvc remote add`, `dvc remote modify`, `dvc remote default`, `.dvc/config` |
| Share data with a remote | Upload and retrieve DVC-tracked data and verify the remote contents | `dvc push`, `dvc pull`, `dvc status --cloud` |
| Define reproducible pipelines | Model stages with commands, dependencies, outputs, and stage relationships | `dvc.yaml`, `dvc repro`, `dvc dag`, `dvc.lock` |
| Track parameters | Declare parameters as stage inputs so only affected stages rerun when values change | `params.yaml`, `params:` in `dvc.yaml`, `dvc params diff` |
| Track metrics | Register small JSON or YAML metrics separately from regular outputs; choose whether metrics are cached | `metrics:` in `dvc.yaml`, `dvc metrics show`, `dvc metrics diff` |
| Run and compare experiments | Change parameters safely, run experiments, inspect results, and compare metrics and outputs | `dvc exp run`, `dvc exp show`, `dvc exp diff` |
| Visualize results | Inspect model performance or data with tracked plots | `plots:` in `dvc.yaml`, `dvc plots show`, `dvc plots diff` |
| Collaborate and troubleshoot | Share Git metadata and remote data, diagnose missing dependencies or credentials, and keep repository state understandable | `git log`, `dvc status`, `dvc repro`, `dvc doctor` |

## Learning Order

Progress from project initialization and local data tracking to remote storage.
Then build pipelines, add parameters and metrics, and finish with experiment
comparison and visualization. Each topic should include a small command
exercise and an explanation of what DVC changed in the working tree, cache,
lockfile, or remote.

Commands that can remove cached or remote data, such as `dvc gc`, are not part
of the initial workflow. Learn their scope and recovery implications before
using them.

## Mini-Project Preview

The follow-up project will assemble these topics into a small fraud-detection
workflow:

- Version the raw dataset with DVC while keeping the code and pointer files in
  Git.
- Process and split data through a reproducible DVC pipeline.
- Train a model using a parameter file and save the model artifact.
- Register evaluation metrics and inspect them through DVC.
- Store and retrieve data from a shared remote, then reproduce the workflow
  from repository metadata and remote artifacts.

The ordered milestones, commands, expected checks, and architecture are in the
[DVC mini-project plan](mini-project-plan.md). We will implement and validate
the project one milestone at a time. The project guide will explain the roles
of libraries used by the scripts, such as pandas, scikit-learn, PyYAML, and
joblib.

## References

- [DVC documentation](https://dvc.org/doc)
- [DVC command reference](https://dvc.org/doc/command-reference)
- [DVC get started](https://dvc.org/doc/start)