"""Step 5: Evaluate Classifier Performance.

Scores already-fitted pipelines on the test data. Evaluation only ever calls
``predict``: the test rows never reach ``fit``, so they cannot change the
scaler, the models or any hyperparameter.

Step 5 is the overall (pooled 2017-2021) evaluation (``evaluate_overall``).
Step 6 is the per-year view (``evaluate_per_year``, ``accuracy_by_year_table``
and ``plot_accuracy_by_year``): the same frozen pipelines score each test
year on its own, which shows how performance changes as the data drifts.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

from src.config import YEAR_COLUMN
from src.metrics import CONFUSION_NAMES, METRIC_NAMES, compute_metrics, confusion_counts
from src.preprocessing import split_features_target

logger = logging.getLogger(__name__)

# Column order of the Step 5 overall table.
OVERALL_COLUMNS = ("classifier", "n_rows", *METRIC_NAMES, *CONFUSION_NAMES)

# Column order of the Step 6 per-year table (long format: one row per
# classifier and year).
PER_YEAR_COLUMNS = ("classifier", "year", "n_rows", *METRIC_NAMES, *CONFUSION_NAMES)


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


def evaluate_per_year(
    models: Mapping[str, Pipeline],
    test_df: pd.DataFrame,
) -> pd.DataFrame:
    """Score each fitted pipeline on every year in ``test_df`` separately.

    Every year present in the ``year`` column of ``test_df`` gets its own
    row; the caller decides which years are passed in (``main`` passes only
    the test years 2017-2021).

    Args:
        models: fitted pipelines keyed by classifier name (from Step 4).
        test_df: rows to score, with the feature columns, ``label`` and
            ``year`` (e.g. the Step 3 ``test_df``).

    Returns:
        A long table with one row per (classifier, year), sorted by
        classifier (in ``models`` order) and then year, with the columns
        ``classifier``, ``year``, ``n_rows``, ``accuracy``, ``precision``,
        ``recall``, ``f1``, ``tn``, ``fp``, ``fn``, ``tp``.

    Raises:
        ValueError: if ``models`` is empty, ``test_df`` has no ``year``
            column or no rows, or from ``split_features_target``.
    """
    if not models:
        raise ValueError("models must not be empty")
    if YEAR_COLUMN not in test_df.columns:
        raise ValueError(f"test_df has no {YEAR_COLUMN!r} column")
    if test_df.empty:
        raise ValueError("test_df must not be empty")

    # Build X/y once per year (not once per classifier), then let every
    # classifier predict on that year's rows only.
    per_year_inputs = {
        int(year): split_features_target(year_df)
        for year, year_df in test_df.groupby(YEAR_COLUMN, sort=True)
    }

    rows = []
    for name, pipeline in models.items():
        for year, (X_year, y_year) in per_year_inputs.items():
            # Predict only (no fit): the pipeline keeps the scaler and model
            # fitted on the training years.
            y_pred = pipeline.predict(X_year)
            rows.append({
                "classifier": name,
                "year": year,
                "n_rows": int(len(y_year)),
                **compute_metrics(y_year, y_pred),
                **confusion_counts(y_year, y_pred),
            })
    return pd.DataFrame(rows, columns=list(PER_YEAR_COLUMNS))


def accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame:
    """Reshape the long per-year table into accuracy by year.

    Args:
        per_year: output of ``evaluate_per_year``.

    Returns:
        A wide table with one row per year (index ``year``, ascending) and
        one column per classifier (in the order they first appear), holding
        the accuracy.

    Raises:
        ValueError: if a needed column is missing or a (year, classifier)
            pair appears more than once.
    """
    missing = [c for c in ("classifier", "year", "accuracy") if c not in per_year.columns]
    if missing:
        raise ValueError(f"per_year is missing column(s) {missing}")
    if per_year.duplicated(["classifier", "year"]).any():
        raise ValueError("per_year has duplicate (classifier, year) rows")

    table = per_year.pivot(index="year", columns="classifier", values="accuracy")
    # Keep the classifier order of the input instead of pivot's sorted order.
    table = table[list(pd.unique(per_year["classifier"]))].sort_index()
    table.columns.name = None
    return table


# Fixed series colors and markers for the accuracy-by-year figure, assigned
# in classifier order (never cycled). The markers differ too, so the lines
# can be told apart without color (colorblind readers, grayscale print).
_SERIES_COLORS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100")
_SERIES_MARKERS = ("o", "s", "^", "D")


def plot_accuracy_by_year(table: pd.DataFrame, path: Path, title: str) -> None:
    """Save a line chart of accuracy per test year, one line per classifier.

    Args:
        table: output of ``accuracy_by_year_table`` (index = year, one
            column per classifier).
        path: where to write the PNG (the parent folder is created).
        title: figure title.

    Uses an explicit ``Figure`` with the Agg canvas instead of ``pyplot`` (as
    Step 2's heatmap does), so no display is needed and the global
    matplotlib backend is not changed.

    Raises:
        ValueError: if ``table`` is empty or has more classifiers than the
            fixed palette (4).
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    if table.empty:
        raise ValueError("table must not be empty")
    if table.shape[1] > len(_SERIES_COLORS):
        raise ValueError(
            f"at most {len(_SERIES_COLORS)} classifiers can be plotted, "
            f"got {table.shape[1]}"
        )

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    years = [int(y) for y in table.index]

    fig = Figure(figsize=(7, 4.5))
    FigureCanvasAgg(fig)
    ax = fig.add_subplot()
    # The one classifier per edge year whose label goes above its point: the
    # first column with the highest accuracy, so tied points do not all get
    # the "above" offset and overlap (review comment 4).
    top_name = {x: table.loc[x].astype(float).idxmax() for x in (years[0], years[-1])}
    for i, name in enumerate(table.columns):
        values = table[name].to_numpy(dtype=float)
        ax.plot(
            years, values, color=_SERIES_COLORS[i], marker=_SERIES_MARKERS[i],
            linewidth=2, markersize=7, label=name,
        )
        # Direct labels on the first and last year only (not on every point):
        # above the point for the best classifier in that year, beside it
        # (outside the lines: left of the first year, right of the last) for
        # the others. A label below the point could sit on the 0.5 line when
        # drift pushes accuracy toward 0.5 (review comment 4).
        for x in (years[0], years[-1]):
            v = float(table.loc[x, name])
            if name == top_name[x]:
                offset, ha = (0, 9), "center"
            elif x == years[0]:
                offset, ha = (-9, -3), "right"
            else:
                offset, ha = (9, -3), "left"
            ax.annotate(
                f"{v:.3f}", (x, v), textcoords="offset points",
                xytext=offset, ha=ha, fontsize=8, color="#333333",
            )
    # Reference line: a classifier that always predicts one class scores 0.5
    # on these balanced years. Its text sits at the left end, below the line,
    # away from the last-year labels where accuracy drops toward 0.5.
    ax.axhline(0.5, color="#999999", linewidth=1, linestyle="--")
    ax.text(years[0], 0.49, "always one class (0.5)", fontsize=8,
            color="#666666", ha="left", va="top")
    ax.set_xticks(years, labels=[str(y) for y in years])
    # Room on both sides for the labels beside the first and last points.
    ax.set_xlim(years[0] - 0.6, years[-1] + 0.6)
    ax.set_xlabel("Test year")
    ax.set_ylabel("Accuracy")
    # The floor is 0.45, or lower if an accuracy is below 0.48, so no point
    # is ever cut off (review comment 4).
    lowest = float(table.astype(float).min().min())
    ax.set_ylim(min(0.45, lowest - 0.03), 1.02)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    logger.info("Saved %s", path)


def save_table(df: pd.DataFrame, path: Path) -> None:
    """Write ``df`` to ``path`` as CSV (no index), creating the parent folder."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Saved %s", path)
