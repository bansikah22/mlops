# Day 026: Log a Model with a Signature and Validate Inputs

## Question

The xFusionCorp Industries deployment team requires that every model promoted to serving includes an input schema to ensure that malformed requests are rejected at the boundary, preventing the occurrence of silent errors. A logging script along with the necessary data and model has been pre-staged. Your task is to attach an MLflow model signature and an input example during the model logging process.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard.
2. The script `/root/code/log_with_signature.py` builds a small synthetic two-column training frame (`amount`, `num_txn`), fits a model, and computes its predictions — all already written. Attaching a signature is inherently a code step (there is no UI control for it), so the work is in the script. Two `# TODO` blocks remain inside the `mlflow.start_run()` context:

- **TODO 1:** Infer the model signature from the training inputs `X` and the model's predictions `preds`, and bind it to `signature`.
- **TODO 2:** Log the sklearn `model` under the artefact name `model` **with** the inferred `signature` and an `input_example` (pass `X`), so the logged model carries an enforced input schema.

3. Once both TODOs are completed and the script has been run, the end state must include:

- An experiment named `fraud-signature` with at least one run.
- The logged model carries a **signature** whose input schema is exactly the columns `amount` and `num_txn`.
- The schema is **enforced**: loading the model and predicting with a frame that omits a required column (e.g. `num_txn`) is rejected, while a correctly-shaped frame predicts successfully.

## Concepts

A model signature records the expected model inputs and outputs, including
column names and types. `mlflow.models.infer_signature(X, preds)` derives that
contract from example inputs and predictions. Passing the signature when
logging the model stores it with the artifact; passing `input_example=X`
documents a valid request and helps tools inspect the expected input format.

The UI shows the recorded schema. Runtime enforcement is demonstrated by
loading the model and predicting once with a valid frame and once with a
required column omitted. The malformed frame should raise an error instead
of silently producing a prediction.

## Follow the Steps

Run commands on **controlplane**. The tracking server is already running; do
not start another instance.

### 1. Check the server and inspect the scaffold

```bash
curl --fail http://localhost:5000/health
cat /root/code/log_with_signature.py
```

Open the script in the lab editor. Keep its existing tracking URI, data,
model-fitting code, predictions, and run context unchanged.

### 2. Infer the model signature

At TODO 1 inside the existing `with mlflow.start_run():` context, add:

```python
signature = infer_signature(X, preds)
```

The scaffold should already import `infer_signature` from `mlflow.models`.
This call infers named input columns and types from `X`, and the output schema
from `preds`.

### 3. Log the model with its signature and input example

At TODO 2 in the same run context, add:

```python
mlflow.sklearn.log_model(
    model,
    name="model",
    signature=signature,
    input_example=X,
)
```

The `name` identifies the model artifact in this MLflow version. The signature
stores the input/output contract, while `input_example` stores a valid sample
for that contract. Keep both TODOs inside the run context; do not replace them
with manual parameter or metric logging.

### 4. Run the script

```bash
python3 /root/code/log_with_signature.py
```

The script should report that the model was logged to the `fraud-signature`
experiment. Running it again creates another run.

[<img src="day-26-mlops-image2.png" alt="Controlplane terminal showing the model was logged to the fraud-signature experiment." width="900">](day-26-mlops-image2.png)

### 5. Inspect the logged signature in the UI

Open **MLflow UI**, switch to **Model training** if needed, then select
**Experiments** → `fraud-signature` → the newest run → **Artifacts**. Open the
logged model's `MLmodel` file and confirm its input signature contains exactly
`amount` and `num_txn`. The artifact directory should also include the
serialized estimator and input example.

The UI confirms the schema is recorded; it does not demonstrate prediction-
time validation. Use the next step for that check.

[<img src="day-26-mlops-image1.png" alt="MLflow MLmodel artifact showing the required amount double and num_txn long inputs, plus input example artifacts." width="900">](day-26-mlops-image1.png)

### 6. Verify runtime input enforcement

Run this read-only check on controlplane. It loads the newest logged model,
predicts with both required columns, then tries a frame missing `num_txn`:

```bash
python3 -c "
import mlflow
import pandas as pd
from mlflow import MlflowClient

mlflow.set_tracking_uri('http://localhost:5000')
client = MlflowClient()
experiment = client.get_experiment_by_name('fraud-signature')
run = client.search_runs(
    [experiment.experiment_id],
    order_by=['attributes.start_time DESC'],
    max_results=1,
)[0]
model = mlflow.pyfunc.load_model(f'runs:/{run.info.run_id}/model')
print('signature:', model.metadata.signature)
print('valid input ->', model.predict(pd.DataFrame({'amount': [10.0], 'num_txn': [2]})))
try:
    model.predict(pd.DataFrame({'amount': [10.0]}))
    print('missing num_txn -> NOT enforced')
except Exception as error:
    print('missing num_txn -> rejected:', type(error).__name__)
"
```

The valid frame should return a prediction. The frame missing `num_txn` should
raise an exception; if it predicts successfully, revisit the signature passed
to `log_model`.

[<img src="day-26-mlops-image3.png" alt="Controlplane check showing a valid input returns a prediction and input missing num_txn is rejected with MlflowException." width="900">](day-26-mlops-image3.png)

Click the lab's **Verify** button after the signature and enforcement checks.
Keep the tracking server and logged run in place.

## Validation Evidence

The screenshots show the script logging to `fraud-signature`, the `MLmodel`
signature with required `amount` and `num_txn` inputs, and runtime rejection of
a frame missing `num_txn`. The lab's **Verify** result remains pending.

## References

- [MLflow model signatures](https://mlflow.org/docs/latest/ml/model/signatures/)
- [MLflow `infer_signature` API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.models.html)
- [MLflow Models](https://mlflow.org/docs/latest/ml/models.html)