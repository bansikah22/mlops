# Day 027: Load Model from Registry with Custom Preprocessing

## Question

The deployment team at xFusionCorp Industries requires the implementation of a batch-prediction wrapper for the registered `fraud-detector` champion model. This wrapper must incorporate a custom preprocessing step before the model can be accessed by downstream services. A skeleton for the pyfunc wrapper has already been created. Your task is to develop the preprocessing step and integrate the necessary MLflow plumbing to load the champion model and execute the batch prediction.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to view the dashboard; the **Models** tab shows `fraud-detector` registered with a `champion` alias on version 1.
2. In `/root/code/predict_with_preprocessing.py`, the `ScaledPredictor` constructor and its pyfunc `.predict()` signature are provided, as are the `MODEL_URI` / `INPUT_CSV` / `OUTPUT_CSV` constants (the constants and the class and method signatures must NOT change). Three `# TODO` blocks remain:

- **TODO 1:** Inside `ScaledPredictor.predict()`, scale the input array with the wrapper's per-column mean and std, then return the inner model's predictions on the scaled array.
- **TODO 2:** Load the `champion` version of `fraud-detector` from MLflow's Model Registry into a variable named `inner_model`. `MODEL_URI` is already set to `models:/fraud-detector@champion`.
- **TODO 3:** Run the batch prediction over the pre-staged inputs, attach the predictions as a new `prediction` column on the `inputs` DataFrame, and write the result to `OUTPUT_CSV` (`/root/code/predictions.csv`) with `index=False`.
3. Once all three TODOs are completed and the script has been run, the end state must include:

- A file at `/root/code/predictions.csv` with a header row.
- A `prediction` column in that CSV.
- The number of prediction rows equal to the number of input rows in `/root/code/data/inputs.csv` (ten).

## Concepts

An MLflow pyfunc `PythonModel` wraps custom prediction logic behind a common
interface. This wrapper standardizes each feature by subtracting its stored
column mean and dividing by its stored standard deviation, then delegates to
the loaded model. The registry URI resolves the `champion` alias instead of
hard-coding a version. This lab processes synthetic inputs; it does not train
or promote a model, and does not log the wrapper as a new artifact.

## Follow the Steps

Run commands on **controlplane**. Keep the server running and preserve the
scaffold's constants, constructor, class, and method signatures.

### 1. Inspect the scaffold and registry

```bash
curl --fail http://localhost:5000/health
cat /root/code/predict_with_preprocessing.py
head -5 /root/code/data/inputs.csv
```

[<img src="day27mlopsimage1.png" alt="Controlplane terminal showing the input CSV with feature_a and feature_b columns." width="900">](day27mlopsimage1.png)

In **MLflow UI**, switch to **Model training** if necessary and open the
registry's `fraud-detector` model. Confirm `champion` points to version 1 in
this lab. Do not change the alias.

### 2. TODO 1: Scale and delegate

Inside `ScaledPredictor.predict()`, after the existing conversion
`X = np.asarray(model_input, dtype=float)`, replace the TODO/placeholder with:

```python
        scaled = (X - self.mean) / self.std
        return self.model.predict(scaled)
```

Keep these lines indented inside the method. Use the stored per-column
statistics; leave the scaffold's mean/std calculation unchanged. Remove any
placeholder return that would prevent these lines from executing.

### 3. TODO 2: Load the registry champion

Replace the model-loading TODO/placeholder with:

```python
inner_model = mlflow.pyfunc.load_model(MODEL_URI)
```

`MODEL_URI` already contains `models:/fraud-detector@champion`. Keep the existing
tracking URI and predictor construction. Do not reset `inner_model` to `None`
after loading it.

### 4. TODO 3: Predict and write the batch

After the scaffold constructs `predictor`, replace the final TODO with:

```python
inputs["prediction"] = predictor.predict(None, inputs.values)
inputs.to_csv(OUTPUT_CSV, index=False)
```

The direct wrapper call passes `None` for the pyfunc context and the original
input values as features. It applies scaling before prediction. `index=False`
avoids an extra DataFrame index column; the CSV header is retained by default.

### 5. Run and verify the output

```bash
python3 /root/code/predict_with_preprocessing.py
head -5 /root/code/predictions.csv
wc -l /root/code/predictions.csv
```

[<img src="day27mlopsimage2.png" alt="Controlplane output showing feature_a, feature_b, and prediction in the output CSV, with 11 lines including the header." width="900">](day27mlopsimage2.png)

Expect the original input columns plus `prediction`, and 11 lines for this
lab: one header and ten data rows. For a CSV-aware check, run:

```bash
python3 -c "
import pandas as pd
inputs = pd.read_csv('/root/code/data/inputs.csv')
outputs = pd.read_csv('/root/code/predictions.csv')
assert 'prediction' in outputs.columns, 'Missing prediction column'
assert len(outputs) == len(inputs) == 10, 'Incorrect prediction row count'
assert outputs['prediction'].notna().all(), 'Missing predictions'
print('Verified: prediction column and 10 prediction rows')
"
```

Click the lab's **Verify** button after these checks. Keep the output CSV and
server in place.

## Validation Evidence

The screenshots show the input columns and output CSV with a `prediction`
column and 11 lines (one header plus ten data rows). The user-provided pandas
check confirmed ten non-empty predictions, matching the ten input rows. The
screenshots do not independently show the registry alias or preprocessing
code. The user confirmed the lab verification passed. Day 27 is completed.

## References

- [MLflow pyfunc and PythonModel](https://mlflow.org/docs/latest/python_api/mlflow.pyfunc.html)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
- [pandas DataFrame.to_csv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html)