# Model Card

## Intended Use

This is a learning artifact demonstrating an MLOps workflow. It is intended for
local development, testing, and education only.

## Out of Scope

It must not be used for diagnosis, treatment, triage, screening, or decisions
that affect people. It has not undergone clinical validation, fairness review,
or regulatory assessment.

## Model

The baseline is a `RandomForestClassifier` with a reproducible train/test split
and random seed. The training command writes its test metrics to
`artifacts/latest/metadata.json`; those metrics are specific to the supplied
dataset and are not claims of real-world clinical performance.

## Limitations and Risks

The training data may be small, dated, incomplete, and unrepresentative. Model
performance can vary by population, measurement practice, and data quality.
Probability scores are not calibrated clinical risk estimates. Zero values and
missingness require a domain-reviewed preprocessing policy before any serious
evaluation.