# Day 022: Create and Organize MLflow Experiments

## Question

You are tasked with onboarding two new ML projects for the xFusionCorp Industries ML platform team. It is essential that each project is organized under its own MLflow experiment, rather than sharing the `Default` experiment. Proceed to register both experiments using the **MLflow UI**, ensuring that they are correctly tagged with the owning team.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard. One seeded experiment (`legacy-models`) is listed alongside the platform-created `Default`—both act as reference material and must not be modified.
2. Using the MLflow UI, register two new experiments with the experiment-level metadata below. The task is complete when both records satisfy every bullet.

- **`fraud-detection`**

- Experiment-level description is a non-empty string describing the project (any phrasing).
- Experiment-level tag: key `team`, value `ml-platform`.
- **`churn-prediction`**

- Experiment-level tag: key `team`, value `analytics`.

> The result can be confirmed in the **MLflow UI**: both new experiments appear in the left-hand list, with the description and tags visible on each experiment's page.

## Concepts

An MLflow experiment is a container for related runs. Experiment-level
descriptions and tags organize the project itself; they are different from
run-level parameters, metrics, and tags. Creating an experiment here does not
register a model in the MLflow Model Registry. The seeded `Default` and
`legacy-models` experiments are references and should remain unchanged.

## Follow the Steps

Use the lab's **MLflow UI** button for this task. The local `http://localhost:5000`
endpoint may return 403 because it bypasses the lab proxy.

### 1. Open the experiments list

Open **MLflow UI** at the top of the lab. Switch to **Model training**, then
click **Experiments** in the sidebar. Confirm `legacy-models` and `Default`
are present; leave both unchanged.

### 2. Create `fraud-detection`

1. Click **Create**. Enter `fraud-detection` as the experiment name, leave the
   optional artifact location unchanged, and click **Create**.
2. Click the `fraud-detection` row to open its Overview page. From the
   three-dot menu in the upper-right, choose **Edit description**.
3. Enter a non-empty description, for example
   `Production fraud-detection models, owned by the ML platform team.`, then
   save it.
4. Return to the Experiments table. Hover over the `fraud-detection` row's
   **Tags** cell, click the inline **+** control, and add key `team` with value
   `ml-platform`. Save the tag.

### 3. Create `churn-prediction`

1. Click **Create**, enter `churn-prediction`, leave the optional artifact
   location unchanged, and click **Create**. A description is not required.
2. In the Experiments table, hover over the `churn-prediction` row's **Tags**
   cell, click the inline **+** control, and add key `team` with value
   `analytics`. Save the tag.

Do not edit or delete `Default` or `legacy-models`, and do not create either
project as a run or registered model.

### 4. Verify in the UI

Open each newly created experiment from the list and confirm its name and
experiment-level metadata:

- `fraud-detection`: non-empty description and tag `team=ml-platform`.
- `churn-prediction`: tag `team=analytics`.
- The existing `Default` and `legacy-models` experiments remain untouched.

When both experiment pages show the expected information, click the lab's
**Verify** button. Keep the tracking server running.

[<img src="day-22-mlops-image3.png" alt="MLflow Experiments table showing fraud-detection with a description and team ml-platform tag, churn-prediction with team analytics, and the unchanged legacy-models and Default entries." width="900">](day-22-mlops-image3.png)

The table confirms both project experiments and their expected tags. The
`fraud-detection` description is visible in the Description column; the
existing reference experiments remain listed.

### 5. Optional read-only metadata check

The UI is the required workflow. To independently inspect the saved
experiment-level metadata from controlplane, run:

```bash
python3 -c "
from mlflow import MlflowClient
c = MlflowClient('http://localhost:5000')
for name in ('fraud-detection', 'churn-prediction'):
   experiment = c.get_experiment_by_name(name)
   print(name, 'tags:', dict(experiment.tags))
"
```

[<img src="day-22-mlops-image4.png" alt="Controlplane output confirming fraud-detection has team ml-platform and a non-empty description, and churn-prediction has team analytics." width="900">](day-22-mlops-image4.png)

MLflow stores an experiment description under the `mlflow.note.content` tag.
The displayed output confirms it is non-empty for `fraud-detection`.

## Validation Evidence

The user confirmed the lab verification passed. The UI screenshot shows both
new experiments with the expected team tags and a non-empty description for
`fraud-detection`. The read-only metadata check confirms the saved values.
`Default` and `legacy-models` remain unchanged. Day 22 is completed.

## References

- [MLflow experiments and runs](https://mlflow.org/docs/latest/tracking.html#organize-runs-in-experiments)
- [MLflow tracking API](https://mlflow.org/docs/latest/python_api/mlflow.client.html)