"""Step 2: Handle Data Drift.

Measures feature drift across the years with the two-sample
Kolmogorov-Smirnov (KS) test (``scipy.stats.ks_2samp``):

- ``ks_drift``: KS test of every feature between two groups of years.
- ``drift_matrix``: year x year matrices of the mean KS statistic and of the
  share of features whose KS p-value is below ``alpha``.
- ``top_drifting_features``: the features that drift most between the
  reference (training) years and each later year.
- ``plot_drift_heatmap``: optional figure of a year x year matrix.

Leakage guard 7 (PLAN.md, R14): these results are for analysis and reporting
only. They read every year, including the test years, so they must never be
used to select, drop or weight features or to choose models. Only
``src/main.py`` imports this module.
"""

from __future__ import annotations

import logging
import warnings
from collections.abc import Sequence
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

from src.config import YEAR_COLUMN
from src.data_loading import get_feature_columns

logger = logging.getLogger(__name__)

KS_COLUMNS = ["feature", "ks_statistic", "p_value"]
TOP_COLUMNS = [
    "compare_year",
    "feature",
    "ks_statistic",
    "p_value",
    "mean_reference",
    "mean_compare",
]


def _year_rows(df: pd.DataFrame, years: Sequence[int], features: list[str]) -> np.ndarray:
    """Return the feature values of the rows whose year is in ``years``.

    Raises:
        ValueError: if ``years`` is empty or no row has one of those years.
    """
    years = [int(y) for y in years]
    if not years:
        raise ValueError("An empty list of years was given")
    mask = df[YEAR_COLUMN].isin(years).to_numpy()
    if not mask.any():
        raise ValueError(f"No rows found for years {years}")
    return df.loc[mask, features].to_numpy()


def _ks_arrays(a: np.ndarray, b: np.ndarray, features: list[str]) -> pd.DataFrame:
    """Run the KS test column by column on two 2-D arrays (rows x features).

    Columns that are constant **and equal** in both samples (for these count
    features, mostly API calls that are never used, i.e. all zero) cannot
    drift: they get statistic 0.0 and p-value 1.0 without calling scipy.
    Every other column is tested with ``scipy.stats.ks_2samp`` (default
    two-sided test and ``method="auto"``).
    """
    n_features = len(features)
    stats = np.zeros(n_features, dtype=np.float64)
    pvals = np.ones(n_features, dtype=np.float64)

    # 1. Find the columns that are constant and equal in both samples.
    a_min, a_max = a.min(axis=0), a.max(axis=0)
    b_min, b_max = b.min(axis=0), b.max(axis=0)
    constant_equal = (a_min == a_max) & (b_min == b_max) & (a_min == b_min)
    to_test = np.flatnonzero(~constant_equal)

    # 2. Run the KS test on the remaining columns. scipy vectorizes over
    #    axis=0, giving the same result as one call per column. For mid-size
    #    samples, method="auto" tries the exact p-value first and falls back
    #    to the asymptotic one with a RuntimeWarning; that fallback is
    #    expected here, so the warning is silenced.
    if to_test.size:
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore", message=".*Exact calculation unsuccessful.*",
                category=RuntimeWarning,
            )
            result = ks_2samp(a[:, to_test], b[:, to_test], axis=0)
        stats[to_test] = np.atleast_1d(result.statistic)
        pvals[to_test] = np.atleast_1d(result.pvalue)

    return pd.DataFrame({"feature": features, "ks_statistic": stats, "p_value": pvals})


def _sort_by_statistic(table: pd.DataFrame) -> pd.DataFrame:
    """Sort by KS statistic (descending), ties broken by feature name."""
    return table.sort_values(
        ["ks_statistic", "feature"], ascending=[False, True], kind="mergesort"
    ).reset_index(drop=True)


def ks_drift(
    df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]
) -> pd.DataFrame:
    """Two-sample KS test of every feature between ``years_a`` and ``years_b``.

    Metadata columns (``label``, ``year``, ``source_file``) and ``apkname``
    are never tested.

    Returns:
        Columns ``feature``, ``ks_statistic``, ``p_value``, sorted by
        ``ks_statistic`` (descending).

    Raises:
        ValueError: if either list of years is empty or has no rows.
    """
    features = get_feature_columns(df)
    a = _year_rows(df, years_a, features)
    b = _year_rows(df, years_b, features)
    return _sort_by_statistic(_ks_arrays(a, b, features))


def drift_matrix(
    df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Year x year drift matrices over every pair of ``years``.

    For each pair of years, every feature is KS-tested (one year's rows
    against the other's). Two summaries are kept:

    - the **mean KS statistic** over all features, and
    - the **share of features with p < alpha**.

    Constant-and-equal features count as statistic 0 / not significant.

    Returns:
        ``(mean_ks, share_significant)``: both symmetric, indexed and
        columned by year, with a 0.0 diagonal.
    """
    years = [int(y) for y in years]
    features = get_feature_columns(df)

    # 1. Extract each year's feature values once, instead of once per pair.
    per_year = {year: _year_rows(df, [year], features) for year in years}

    mean_ks = pd.DataFrame(0.0, index=years, columns=years)
    share_sig = pd.DataFrame(0.0, index=years, columns=years)
    for matrix in (mean_ks, share_sig):
        matrix.index.name = YEAR_COLUMN
        matrix.columns.name = YEAR_COLUMN

    # 2. KS-test every pair once and fill both halves (the test is symmetric).
    for year_a, year_b in combinations(years, 2):
        table = _ks_arrays(per_year[year_a], per_year[year_b], features)
        mean_stat = float(table["ks_statistic"].mean())
        share = float((table["p_value"] < alpha).mean())
        mean_ks.loc[year_a, year_b] = mean_ks.loc[year_b, year_a] = mean_stat
        share_sig.loc[year_a, year_b] = share_sig.loc[year_b, year_a] = share
        logger.info(
            "KS %d vs %d: mean statistic %.4f, share p<%.2f %.3f",
            year_a, year_b, mean_stat, alpha, share,
        )
    return mean_ks, share_sig


def top_drifting_features(
    df: pd.DataFrame,
    reference_years: Sequence[int],
    compare_years: Sequence[int],
    n: int = 20,
) -> pd.DataFrame:
    """The ``n`` most-drifting features between the reference years and each compare year.

    The rows of all ``reference_years`` (pooled, e.g. the training years
    2014-2016) are KS-tested against the rows of each compare year on its own.

    Returns:
        Columns ``compare_year``, ``feature``, ``ks_statistic``, ``p_value``,
        ``mean_reference``, ``mean_compare``; at most ``n`` rows per compare
        year, sorted by ``ks_statistic`` (descending) within each year.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    features = get_feature_columns(df)

    # 1. The pooled reference sample and its per-feature means.
    reference = _year_rows(df, reference_years, features)
    reference_means = pd.Series(reference.mean(axis=0), index=features)

    parts = []
    for year in compare_years:
        # 2. KS-test the reference against this one year and keep the top n.
        compare = _year_rows(df, [year], features)
        table = _sort_by_statistic(_ks_arrays(reference, compare, features)).head(n)
        compare_means = pd.Series(compare.mean(axis=0), index=features)

        # 3. Add the mean count in each sample, to show the direction of drift.
        table.insert(0, "compare_year", int(year))
        table["mean_reference"] = reference_means.loc[table["feature"]].to_numpy()
        table["mean_compare"] = compare_means.loc[table["feature"]].to_numpy()
        parts.append(table)
        logger.info(
            "Top drifting feature vs %d: %s (KS %.4f)",
            year, table["feature"].iloc[0], table["ks_statistic"].iloc[0],
        )

    if not parts:
        return pd.DataFrame(columns=TOP_COLUMNS)
    return pd.concat(parts, ignore_index=True)[TOP_COLUMNS]


def plot_drift_heatmap(matrix: pd.DataFrame, path: Path, title: str) -> None:
    """Save a heatmap of a year x year drift matrix as a PNG at ``path``.

    matplotlib is imported here (not at module import time) and uses the
    non-interactive ``Agg`` backend, so no display is needed.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    values = matrix.to_numpy(dtype=float)
    labels = [str(y) for y in matrix.index]

    fig, ax = plt.subplots(figsize=(7, 6))
    image = ax.imshow(values, cmap="viridis")
    ax.set_xticks(range(len(labels)), labels=labels)
    ax.set_yticks(range(len(labels)), labels=labels)
    # Write each value in its cell; dark text on light cells, light on dark.
    threshold = values.max() / 2 if values.size else 0
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            ax.text(
                j, i, f"{values[i, j]:.3f}", ha="center", va="center", fontsize=8,
                color="black" if values[i, j] > threshold else "white",
            )
    fig.colorbar(image, ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
