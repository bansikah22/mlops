# Employee Attrition Pipeline Plan

This is an original learning project inspired by the local-development sequence
in `mlops-for-devops`. It does not copy the reference repository's code or
documentation.

## Goal

Build and operate an employee attrition prediction service while learning how
the data, model, artifact, delivery, and runtime layers connect.

## Milestones

| Milestone | Outcome | Status |
| --- | --- | --- |
| 1. Local training pipeline | Validated data, feature preparation, deterministic training, metrics, persisted model, and tests | Complete |
| 2. Prediction interface | CLI and HTTP prediction contract that loads the saved artifact | Complete |
| 3. Container delivery | Docker image, non-root runtime, and smoke test | Complete |
| 4. CI quality gate | Automated tests and image/build checks on pull requests | Complete |
| 5. Kubernetes serving | Deployment, service, configuration, and operational checks | Complete |
| 6. Observability | Prediction logging, drift signals, and runbook | Planned |

## Milestone 1 Learning Flow

```mermaid
flowchart LR
    A[Local employee records] --> B[Validate schema]
    B --> C[Scale numeric and encode categorical features]
    C --> D[Train Random Forest]
    D --> E[Evaluate metrics]
    E --> F[Persist model and metrics]
    F --> G[Tests verify contract and artifacts]
```

## Definition of Done for Each Milestone

Each milestone must include implementation notes, exact run commands,
automated validation, an explanation of key libraries, and a brief operations
view explaining how it would behave in a real environment.

## Milestone 5 Learning Flow

```mermaid
flowchart LR
    A[Docker image with model artifact] --> B[kind image store]
    B --> C[Kubernetes Deployment]
    C --> D[Two FastAPI pods]
    D --> E[ClusterIP Service]
    E --> F[Prediction client]
    D --> G[Readiness and liveness probes]
```

The local workflow builds the image, loads it into the selected kind cluster,
applies the manifests, waits for the Deployment to become available, and sends
health and prediction requests through the Service.