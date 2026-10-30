# Day 025: Register, Version, and Manage Model Lifecycle

## Question

The xFusionCorp Industries ML platform team requires the promotion of two trained candidates using the **MLflow Model Registry**. This will enable the operations team to monitor which model version is currently serving production traffic effectively. Both runs are already available in the `fraud-detection` experiment. Your task is to register both runs as versions of a new `fraud-detector` model, provide a model-level description, and assign the aliases `challenger` and `champion`, utilizing the MLflow UI.

1. The MLflow tracking server is already running on port `5000` and two runs are pre-populated in the `fraud-detection` experiment: a `baseline` run (`n_estimators=100`, `max_depth=5`, `f1_score=0.80`) and an `improved` run (`n_estimators=200`, `max_depth=10`, `f1_score=0.89`). Both runs can be opened via the **MLflow UI** button → `fraud-detection` experiment.
2. Using the MLflow UI, reach the end state below. The order (baseline first, improved second) matters because MLflow assigns version numbers sequentially within a registered model.

- A registered model named **`fraud-detector`** exists in the Model Registry.
- The registered model carries a non-empty description that references the word `fraud` (any phrasing; for example `Fraud detection model for xFusionCorp transactions`).
- **Version 1** of `fraud-detector` is the baseline run and carries the alias **`challenger`**.
- **Version 2** of `fraud-detector` is the improved run and carries the alias **`champion`**.

> The result can be confirmed by opening **Model registry** → **fraud-detector** in the MLflow UI. Two versions are listed, the description is shown at the top of the model page, and the alias column (or the Aliases field on each version) indicates `challenger` on v1 and `champion` on v2.

## Concepts

Registering a logged model creates a registered model in MLflow's catalogue.
Each registration of another model under that name creates a sequential
version linked to its source run. Aliases are movable labels attached to a
version; here `challenger` labels v1 and `champion` labels v2. They are not
model stages and do not change the model files or metrics. Registering the
baseline first is essential because it must become version 1.

## Follow the Steps

Use the lab's **MLflow UI** button. No model training or server restart is
needed. Switch to **Model training** if the UI opens in GenAI mode.

### 1. Confirm the source models

Open **Experiments** → `fraud-detection`. Confirm the `baseline` and `improved`
runs are present. Open the experiment's **Models** tab and identify each
logged-model entry by its **Source run**. Both logged models may have the same
name (`model`); use the source run, not the logged-model name, to choose the
correct candidate.

[<img src="day-25-mlops-image1.png" alt="MLflow fraud-detection run list showing the improved and baseline source runs." width="900">](day-25-mlops-image1.png)

Open the **Models** tab to select the logged model associated with each source
run. The two entries share the logged-model name `model`, so use the **Source
run** column to distinguish them.

[<img src="day-25-mlops-image2.png" alt="MLflow Models tab showing logged models from improved and baseline, with F1 scores 0.89 and 0.80 respectively." width="900">](day-25-mlops-image2.png)

### 2. Register baseline as version 1

1. In the **Models** tab, open the logged-model entry whose **Source run** is
   `baseline`.
2. Click **Register model**.
3. Choose **Create New Model** and enter `fraud-detector`.
4. Click **Register**. Confirm that the baseline becomes version 1.

[<img src="day-25-mlops-image3.png" alt="Register model dialog for the baseline logged model, set to create a new registered model named fraud-detector." width="900">](day-25-mlops-image3.png)

### 3. Register improved as version 2

1. Return to the `fraud-detection` experiment's **Models** tab.
2. Open the logged-model entry whose **Source run** is `improved`, then click
   **Register model**.
3. Choose **Select Existing Model** and select `fraud-detector`.
4. Click **Register**. Confirm that the improved run becomes version 2.

Do not register the improved run first; version numbers are assigned in order.

[<img src="day-25-mlops-image6.png" alt="MLflow Models tab showing the improved run registered as fraud-detector version 2 and the baseline run as version 1, with their F1 scores." width="900">](day-25-mlops-image6.png)

### 4. Set the model description

Open **Model registry** → `fraud-detector`. Edit the model-level
**Description** field and save a non-empty description containing the word
`fraud`, for example `Fraud detection model for xFusionCorp transactions`.

[<img src="day-25-mlops-image4.png" alt="fraud-detector registry page with the fraud detection description entered and versions 2 and 1 listed." width="900">](day-25-mlops-image4.png)

### 5. Assign version aliases

Open version 1, edit its **Aliases** field, and add `challenger`. Save the
change. Then open version 2, add the alias `champion` in its **Aliases** field,
and save. These are version aliases, not run tags or experiment tags.

[<img src="day-25-mlops-image5.png" alt="Version 1 alias editor with challenger entered before saving." width="900">](day-25-mlops-image5.png)

### 6. Verify in the Model Registry

On the `fraud-detector` model page, confirm:

- The model-level description is non-empty and contains `fraud`.
- Version 1 points to the `baseline` run and has alias `challenger`.
- Version 2 points to the `improved` run and has alias `champion`.

Click the lab's **Verify** button after checking both versions. Keep the
tracking server and registered model in place.

### Optional read-only metadata check

The UI is the required workflow. From controlplane, this command can
independently check the model description and alias-to-version mapping:

```bash
python3 -c "
from mlflow import MlflowClient
c = MlflowClient('http://localhost:5000')
model = c.get_registered_model('fraud-detector')
print('description:', model.description)
for alias in ('challenger', 'champion'):
    version = c.get_model_version_by_alias('fraud-detector', alias)
    print(f'{alias} -> version {version.version}, run {version.run_id}')
"
```

Expected mapping: `challenger` → version `1` from `baseline`, and `champion` →
version `2` from `improved`.

[<img src="day-25-mlops-image7.png" alt="Read-only MLflow client output showing the fraud description, challenger mapped to version 1, and champion mapped to version 2." width="900">](day-25-mlops-image7.png)

## Validation Evidence

The screenshots show the baseline and improved source runs, registration of
the candidates as versions 1 and 2, the model-level description, and the
version 1 alias editor. The read-only metadata check confirms the saved fraud
description and alias mapping: `challenger` to v1 and `champion` to v2. The
user confirmed successful lab verification. Day 25 is completed.

## References

- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [MLflow Model Registry API](https://mlflow.org/docs/latest/python_api/mlflow.client.html)