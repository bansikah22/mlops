# Day 023: Search, Compare, and Triage MLflow Runs

## Question

A data scientist at xFusionCorp Industries has completed ten runs in the `fraud-detection` MLflow experiment. Your objective is to triage these runs within the **MLflow UI**. Begin by utilizing the search functionality to narrow down the results. Subsequently, compare the candidates side by side and identify the single best candidate to tag as shortlisted. Additionally, flag any runs that are clearly underperforming for removal.

1. The MLflow tracking server is already running on port `5000`, and the `fraud-detection` experiment has been pre-populated with ten runs (each carrying `n_estimators`, `max_depth`, `accuracy`, and `f1_score`). The runs can be viewed via the **MLflow UI** button → `fraud-detection` experiment.
2. Work through the MLflow UI's **Search** bar (to filter runs with the `metrics.*` query syntax) and its **Compare** view (to inspect the contenders side by side) to reach the triage end state below. The end state is what is tested—the path taken through the UI is not.

- **Shortlist the best candidate.** Among all runs where `metrics.f1_score > 0.85`, the single run with the highest `f1_score` must carry a run-level tag: key `review-status`, value `shortlisted`.
- **Reject the under-performers.** Every run where `metrics.f1_score < 0.75` must carry a run-level tag: key `review-status`, value `rejected`.
3. The other runs (those in the 0.75 ≤ f1 ≤ 0.85 band, and the second-best shortlisting candidate) must carry no `review-status` tag at all.

## Concepts

Search narrows the run list using metric comparisons. Compare shows selected
runs' parameters and metrics side by side. F1 combines precision and recall;
this exercise ranks synthetic runs by F1, not accuracy. A run-level tag records
a review decision on an individual run, unlike Day 22's experiment-level tags.

## Follow the Steps

Use the lab's **MLflow UI** button. No model training or server restart is
needed. Rejecting means adding a tag here, not deleting a run.

### 1. Open and filter the runs

Switch to **Model training**, select **Experiments**, and open
`fraud-detection`. Open **Training runs** if the experiment lands on Overview.
Confirm there are ten seeded runs before applying a filter.

In the run-list **Search** bar, enter and submit:

```text
metrics.f1_score > 0.85
```

The reference dataset has five qualifying runs. Sort the `f1_score` column
descending so the highest score is first. Use the actual scores in your lab,
not run names or creation times, to identify the best candidate.

### 2. Compare the candidates

Select the filtered runs using the row checkboxes, then click **Compare**.
Inspect `f1_score` in the side-by-side metrics table or parallel-coordinates
plot. The reference dataset's highest F1 is `0.95`. Note that run's name or ID,
then return to the run list.

Only the highest-F1 run should be shortlisted, even if several exceed `0.85`.
The other candidates must remain without a `review-status` tag.

### 3. Shortlist the winner

Open the winning run's detail page. In its **Tags** panel, use **Add tag**:

- Key: `review-status`
- Value: `shortlisted`

Save, then return to the experiment's run list. Do not add this tag to the
experiment itself or to all filtered runs.

Confirm the saved shortlist using this search:

```text
tags.`review-status` = 'shortlisted'
```

[<img src="image.png" alt="MLflow search for shortlisted runs returning only inquisitive-ant-628 with F1 0.95 and accuracy 0.94." width="900">](image.png)

The screenshot shows only `inquisitive-ant-628`, with F1 `0.95`, matching the
highest-scoring candidate in this lab.

### 4. Reject every low-F1 run

Replace the search filter with:

```text
metrics.f1_score < 0.75
```

The reference dataset returns two runs with F1 `0.72` and `0.70`. Open each
matching run and add the following run-level tag in its **Tags** panel:

- Key: `review-status`
- Value: `rejected`

Save each tag. If your UI offers a bulk-tag action, selecting only these
filtered rows and applying the same tag is equivalent. Do not click Delete.

Confirm the saved rejections using this search:

```text
tags.`review-status` = 'rejected'
```

[<img src="image1.png" alt="MLflow search for rejected runs returning agreeable-crane-434 with F1 0.70 and valuable-pig-119 with F1 0.72." width="900">](image1.png)

The screenshot shows `agreeable-crane-434` (F1 `0.70`) and `valuable-pig-119`
(F1 `0.72`), both below the rejection threshold.

### 5. Verify the complete run list

Clear the search filter and confirm all ten runs remain. Inspect their tags:

| Run selection | Required `review-status` |
| --- | --- |
| Highest F1 among runs above `0.85` (reference: `0.95`) | `shortlisted` |
| Every F1 below `0.75` (reference: `0.72`, `0.70`) | `rejected` |
| Every other run, including other candidates above `0.85` | No tag |

For the reference dataset, that means one shortlisted run, two rejected runs,
and seven runs without `review-status`. Scores exactly `0.75` or `0.85` are
not selected by either strict filter. If you accidentally tagged another run,
remove its `review-status` tag entirely; an empty value is not the same as
an absent tag.

Click the lab's **Verify** button after checking the complete list. Keep the
server and all ten runs intact.

## Validation Evidence

The supplied tag-search screenshots show one shortlisted run with F1 `0.95`
and two rejected runs with F1 `0.70` and `0.72`. They do not show the Compare
view or the full unfiltered run list. The user confirmed successful lab
verification. Day 23 is completed.

## References

- [MLflow tracking](https://mlflow.org/docs/latest/tracking.html)
- [MLflow run search syntax](https://mlflow.org/docs/latest/search-runs.html)
- [MLflow client API](https://mlflow.org/docs/latest/python_api/mlflow.client.html)