# Data Contract

## Purpose

Training input is a UTF-8 CSV with a header and the exact columns below. The
target is `Outcome`; every other field is a numeric feature.

| Column | Type | Description |
| --- | --- | --- |
| `Pregnancies` | integer | Number of pregnancies |
| `Glucose` | numeric | Plasma glucose concentration |
| `BloodPressure` | numeric | Diastolic blood pressure |
| `SkinThickness` | numeric | Triceps skin-fold thickness |
| `Insulin` | numeric | Two-hour serum insulin |
| `BMI` | numeric | Body mass index |
| `DiabetesPedigreeFunction` | numeric | Diabetes pedigree function |
| `Age` | integer | Age in years |
| `Outcome` | integer | Binary target: `0` or `1` |

## Source and Governance

The baseline source is the [Pima Indians Diabetes dataset on OpenML, data ID
37](https://www.openml.org/d/37). Retrieve it with:

```bash
python -m diabetes_risk.fetch_data
```

The command maps OpenML's abbreviated fields and target labels to this contract,
writes `data/raw/openml-37-diabetes.csv`, and records source URL, OpenML version,
retrieval timestamp, output path, row count, and columns in
`data/raw/openml-37-manifest.json`. Both outputs are ignored by Git. Do not add
patient data or data containing direct identifiers.

## Validation Rules

The training command rejects missing, extra, non-numeric, or null values and
requires both target classes. It does not infer clinical correctness. Zeros may
be valid values in this dataset format, so any domain-specific imputation must
be documented, versioned, and evaluated as a separate preprocessing decision.