"""Step 5: Evaluate Classifier Performance.

Scores already-fitted pipelines on the test data. Evaluation only ever calls
``predict``: the test rows never reach ``fit``, so they cannot change the
scaler, the models or any hyperparameter.

Step 5 is the overall (pooled 2017-2021) evaluation. The per-year view is
Step 6.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

from src.metrics import CONFUSION_NAMES, METRIC_NAMES, compute_metrics, confusion_counts

logger = logging.getLogger(__name__)

# Column order of the Step 5 overall table.
OVERALL_COLUMNS = ("classifier", "n_rows", *METRIC_NAMES, *CONFUSION_NAMES)


def evaluate_overall(
    models: Mapping[str, Pipeline],
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> pd.DataFrame:
    """Score each fitted pipeline on all test rows together.

    Args:
        models: fitted pipelines keyed by classifier name (from Step 4).
        X_test: test features (all test years pooled).
        y_test: test labels (0 = benign, 1 = malware).

    Returns:
        One row per classifier with the columns ``classifier``, ``n_rows``,
        ``accuracy``, ``precision``, ``recall``, ``f1``, ``tn``, ``fp``,
        ``fn``, ``tp``.

    Raises:
        ValueError: if ``models`` is empty or ``X_test`` and ``y_test`` have
            different lengths.
    """
    if not models:
        raise ValueError("models must not be empty")
    if len(X_test) != len(y_test):
        raise ValueError(f"X_test has {len(X_test)} rows but y_test has {len(y_test)}")

    rows = []
    for name, pipeline in models.items():
        # Predict only (no fit): the scaler applies the training-year means
        # and standard deviations to the test rows.
        y_pred = pipeline.predict(X_test)
        rows.append({
            "classifier": name,
            "n_rows": int(len(y_test)),
            **compute_metrics(y_test, y_pred),
            **confusion_counts(y_test, y_pred),
        })
    return pd.DataFrame(rows, columns=list(OVERALL_COLUMNS))


def save_table(df: pd.DataFrame, path: Path) -> None:
    """Write ``df`` to ``path`` as CSV (no index), creating the parent folder."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Saved %s", path)
