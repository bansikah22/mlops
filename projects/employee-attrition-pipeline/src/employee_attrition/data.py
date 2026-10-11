"""Create deterministic, representative employee records for local learning."""

from __future__ import annotations

import pandas as pd


FEATURE_COLUMNS = ["age", "monthly_income", "years_at_company", "overtime", "job_level"]
TARGET_COLUMN = "attrition"


def load_sample_data() -> pd.DataFrame:
    """Return a small labeled dataset that runs without a network dependency."""
    return pd.DataFrame(
        [
            (25, 3200, 1, "Yes", 1, 1),
            (28, 3800, 2, "Yes", 1, 1),
            (31, 4500, 3, "No", 2, 0),
            (35, 6200, 7, "No", 3, 0),
            (42, 8800, 12, "No", 4, 0),
            (46, 10200, 15, "No", 4, 0),
            (29, 4100, 2, "Yes", 1, 1),
            (33, 5700, 5, "No", 2, 0),
            (39, 7400, 9, "No", 3, 0),
            (27, 3500, 1, "Yes", 1, 1),
            (37, 6900, 8, "Yes", 3, 0),
            (51, 12400, 20, "No", 5, 0),
        ],
        columns=[*FEATURE_COLUMNS, TARGET_COLUMN],
    )