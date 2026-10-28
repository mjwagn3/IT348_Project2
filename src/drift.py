"""Step 2: Handle Data Drift.

Measures feature drift across the years with the two-sample
Kolmogorov-Smirnov (KS) test (``scipy.stats.ks_2samp``):

- ``ks_drift``: KS test of every feature between two groups of years.
- ``drift_pairs``: one row of drift summaries per pair of years (sample
  sizes, features tested, mean KS over all / tested features, share p < alpha).
- ``drift_matrix``: year x year matrices of the mean KS statistic and of the
  share of features whose KS p-value is below ``alpha``.
- ``top_drifting_features``: the features that drift most between the
  reference (training) years and each later year.
- ``tested_feature_mask``: which features are actually KS-tested for a pair
  of samples (i.e. not constant-and-equal in both).
- ``plot_drift_heatmap``: optional figure of a year x year matrix.

The **KS statistic** (the effect size, 0 = same distribution, 1 = no
overlap) is the main drift measure. The share of features with p < alpha is
secondary: it is **uncorrected** for the ~1,848 tests per pair (about 5% of
the tested features are expected below 0.05 with no drift at all), it grows
with the sample size, and KS p-values are conservative for these discrete,
heavily tied counts. Compare cells only when the sample sizes are equal
(``max_rows_per_year``).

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

from src.config import (
    ID_COLUMN,
    LABEL_COLUMN,
    META_COLUMNS,
    RANDOM_STATE,
    YEAR_COLUMN,
)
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
PAIR_COLUMNS = [
    "year_a",
    "year_b",
    "n_rows_a",
    "n_rows_b",
    "n_features_tested",
    "mean_ks_all",
    "mean_ks_tested",
    "share_p_below_alpha",
]

# The default ``method`` of the public functions is scipy's own default
# ("auto": exact p-values when both samples have <= 10,000 rows), so their
# results equal a plain ``ks_2samp`` call. The pipeline (``src/main.py``)
# passes PIPELINE_KS_METHOD instead: the asymptotic p-value is fast, needs no
# warning suppression, and the exact p-value is not exact for tied, discrete
# counts anyway (review R3).
DEFAULT_KS_METHOD = "auto"
PIPELINE_KS_METHOD = "asymp"

# A KS statistic above 0.1 means the two empirical CDFs differ by more than
# 10 percentage points somewhere, e.g. 10% more apps use the API call at all.
# With 3,000+ rows per side this is far above the sampling noise floor
# (about 1/sqrt(n) ~ 0.02-0.03), so it marks a feature with a practically
# large shift, not just a statistically significant one (review R7).
LARGE_KS_THRESHOLD = 0.1

# Columns that must never be KS-tested (leakage guard 5): the metadata added
# during loading plus the apkname identifier.
_FORBIDDEN_COLUMNS = frozenset({*META_COLUMNS, ID_COLUMN})


# --- Input checks ------------------------------------------------------------
def _checked_features(df: pd.DataFrame) -> list[str]:
    """Return the feature columns of ``df`` after explicit leakage checks.

    Raises:
        ValueError: if a metadata column or ``apkname`` would be tested, or
            if ``df`` has no feature columns at all.
    """
    features = get_feature_columns(df)
    # Guard 5 (review R5): never test label/year/source_file/apkname, even if
    # get_feature_columns were changed or a raw frame were passed in.
    forbidden = sorted(_FORBIDDEN_COLUMNS.intersection(features))
    if forbidden:
        raise ValueError(f"Metadata/ID columns must not be KS-tested: {forbidden}")
    if not features:
        raise ValueError("The DataFrame has no feature columns to test")
    return features


def _checked_years(years: Sequence[int], name: str) -> list[int]:
    """Return ``years`` as ints; raise ValueError if empty or duplicated."""
    years = [int(y) for y in years]
    if not years:
        raise ValueError(f"{name} is empty")
    if len(set(years)) != len(years):
        raise ValueError(f"{name} contains duplicate years: {years}")
    return years


def _check_max_rows(max_rows_per_year: int | None) -> None:
    """``max_rows_per_year`` must be None or an integer >= 2 (one row per class)."""
    if max_rows_per_year is not None and int(max_rows_per_year) < 2:
        raise ValueError(
            f"max_rows_per_year must be None or at least 2, got {max_rows_per_year}"
        )


# --- Row extraction and KS core ----------------------------------------------
def _year_positions(
    df: pd.DataFrame, years: Sequence[int], max_rows_per_year: int | None = None
) -> np.ndarray:
    """Row positions of ``years``, optionally subsampled per year.

    With ``max_rows_per_year``, each year keeps at most
    ``max_rows_per_year // 2`` rows per class (benign / malware), drawn
    without replacement with a generator seeded with ``RANDOM_STATE``. Each
    (year, class) group uses its own generator with that seed, so a year's
    subsample does not depend on which other years are requested. A class
    with fewer rows keeps all of them.

    Raises:
        ValueError: if ``years`` is empty or no row has one of those years.
    """
    years = [int(y) for y in years]
    if not years:
        raise ValueError("An empty list of years was given")
    year_values = df[YEAR_COLUMN].to_numpy()
    positions = np.flatnonzero(np.isin(year_values, years))
    if positions.size == 0:
        raise ValueError(f"No rows found for years {years}")
    if max_rows_per_year is None:
        return positions

    # Class-stratified subsample: equal benign/malware counts in every year.
    per_class = int(max_rows_per_year) // 2
    label_values = df[LABEL_COLUMN].to_numpy()
    kept = []
    for year in sorted(set(years)):
        for label in np.unique(label_values[positions]):
            group = positions[
                (year_values[positions] == year) & (label_values[positions] == label)
            ]
            if group.size > per_class:
                rng = np.random.default_rng(RANDOM_STATE)
                group = rng.choice(group, size=per_class, replace=False)
            kept.append(group)
    return np.sort(np.concatenate(kept))


def _year_rows(
    df: pd.DataFrame,
    years: Sequence[int],
    features: list[str],
    max_rows_per_year: int | None = None,
) -> np.ndarray:
    """Return the feature values of the rows whose year is in ``years``.

    Raises:
        ValueError: if ``years`` is empty or no row has one of those years.
    """
    positions = _year_positions(df, years, max_rows_per_year)
    columns = df.columns.get_indexer(features)
    return df.iloc[positions, columns].to_numpy()


def _constant_equal(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Boolean mask of columns that are constant **and equal** in both samples."""
    a_min, a_max = a.min(axis=0), a.max(axis=0)
    b_min, b_max = b.min(axis=0), b.max(axis=0)
    return (a_min == a_max) & (b_min == b_max) & (a_min == b_min)


def _ks_arrays(
    a: np.ndarray,
    b: np.ndarray,
    features: list[str],
    method: str = DEFAULT_KS_METHOD,
) -> pd.DataFrame:
    """Run the KS test column by column on two 2-D arrays (rows x features).

    Columns that are constant **and equal** in both samples (for these count
    features, mostly API calls that are never used, i.e. all zero) cannot
    drift: they get statistic 0.0 and p-value 1.0 without calling scipy.
    Every other column is tested with ``scipy.stats.ks_2samp`` (two-sided,
    with the given ``method``). The returned frame has an extra boolean
    column ``tested`` that the public functions drop or summarize.
    """
    n_features = len(features)
    stats = np.zeros(n_features, dtype=np.float64)
    pvals = np.ones(n_features, dtype=np.float64)

    # 1. Find the columns that are constant and equal in both samples.
    tested = ~_constant_equal(a, b)
    to_test = np.flatnonzero(tested)

    # 2. Run the KS test on the remaining columns. scipy vectorizes over
    #    axis=0, giving the same result as one call per column.
    if to_test.size:
        if method == "asymp":
            result = ks_2samp(a[:, to_test], b[:, to_test], axis=0, method=method)
        else:
            # Only the exact path can emit this warning: for mid-size samples
            # scipy falls back to the asymptotic p-value, which is expected.
            with warnings.catch_warnings():
                warnings.filterwarnings(
                    "ignore", message=".*Exact calculation unsuccessful.*",
                    category=RuntimeWarning,
                )
                result = ks_2samp(a[:, to_test], b[:, to_test], axis=0, method=method)
        stats[to_test] = np.atleast_1d(result.statistic)
        pvals[to_test] = np.atleast_1d(result.pvalue)

    return pd.DataFrame(
        {"feature": features, "ks_statistic": stats, "p_value": pvals, "tested": tested}
    )


def _sort_by_statistic(table: pd.DataFrame) -> pd.DataFrame:
    """Sort by KS statistic (descending), ties broken by feature name."""
    return table.sort_values(
        ["ks_statistic", "feature"], ascending=[False, True], kind="mergesort"
    ).reset_index(drop=True)


# --- Public API --------------------------------------------------------------
def ks_drift(
    df: pd.DataFrame,
    years_a: Sequence[int],
    years_b: Sequence[int],
    max_rows_per_year: int | None = None,
    method: str = DEFAULT_KS_METHOD,
) -> pd.DataFrame:
    """Two-sample KS test of every feature between ``years_a`` and ``years_b``.

    Metadata columns (``label``, ``year``, ``source_file``) and ``apkname``
    are never tested (checked explicitly).

    Args:
        max_rows_per_year: if set, each year is first subsampled to at most
            this many rows, class-stratified and seeded with ``RANDOM_STATE``.
        method: ``ks_2samp`` method ("auto", "exact" or "asymp").

    Returns:
        Columns ``feature``, ``ks_statistic``, ``p_value``, sorted by
        ``ks_statistic`` (descending).

    Raises:
        ValueError: if either list of years is empty, has duplicate years or
            has no rows, or the frame has no (or forbidden) feature columns.
    """
    # Reject empty or duplicated year lists (review R4) instead of silently
    # de-duplicating them.
    years_a = _checked_years(years_a, "years_a")
    years_b = _checked_years(years_b, "years_b")
    _check_max_rows(max_rows_per_year)
    features = _checked_features(df)
    a = _year_rows(df, years_a, features, max_rows_per_year)
    b = _year_rows(df, years_b, features, max_rows_per_year)
    return _sort_by_statistic(_ks_arrays(a, b, features, method))[KS_COLUMNS]


def tested_feature_mask(
    df: pd.DataFrame,
    years_a: Sequence[int],
    years_b: Sequence[int],
    max_rows_per_year: int | None = None,
) -> pd.Series:
    """Which features are KS-tested (not constant-and-equal) for two samples.

    Returns:
        Boolean Series indexed by feature name, in column order.
    """
    _check_max_rows(max_rows_per_year)
    features = _checked_features(df)
    a = _year_rows(df, years_a, features, max_rows_per_year)
    b = _year_rows(df, years_b, features, max_rows_per_year)
    return pd.Series(~_constant_equal(a, b), index=features, name="tested")


def drift_pairs(
    df: pd.DataFrame,
    years: Sequence[int],
    alpha: float = 0.05,
    max_rows_per_year: int | None = None,
    method: str = DEFAULT_KS_METHOD,
) -> pd.DataFrame:
    """Drift summaries for every pair of ``years`` (one row per pair).

    For each pair, every feature is KS-tested (one year's rows against the
    other's) and these are kept:

    - ``n_rows_a`` / ``n_rows_b``: rows per side (after any subsample);
    - ``n_features_tested``: features that are not constant-and-equal;
    - ``mean_ks_all``: mean KS statistic over **all** features (the
      constant-and-equal ones count as 0, which pulls the mean down);
    - ``mean_ks_tested``: mean KS statistic over the tested features only;
    - ``share_p_below_alpha``: share of all features with p < alpha,
      **uncorrected** for multiple tests and dependent on the sample size.

    Raises:
        ValueError: on duplicate years, an alpha outside (0, 1], an invalid
            ``max_rows_per_year`` or no / forbidden feature columns.
    """
    years = _checked_years(years, "years")
    # alpha = 1.0 is allowed (every tested feature with p < 1 counts); 0 or
    # less and above 1 make no sense for a significance level.
    if not 0.0 < alpha <= 1.0:
        raise ValueError(f"alpha must be in (0, 1], got {alpha}")
    _check_max_rows(max_rows_per_year)
    features = _checked_features(df)

    # 1. Extract (and, if asked, subsample) each year's rows once, not per pair.
    per_year = {
        year: _year_rows(df, [year], features, max_rows_per_year) for year in years
    }

    # 2. KS-test every pair once (the test is symmetric) and summarize it.
    rows = []
    for year_a, year_b in combinations(years, 2):
        a, b = per_year[year_a], per_year[year_b]
        table = _ks_arrays(a, b, features, method)
        tested = table["tested"].to_numpy()
        n_tested = int(tested.sum())
        row = {
            "year_a": year_a,
            "year_b": year_b,
            "n_rows_a": len(a),
            "n_rows_b": len(b),
            "n_features_tested": n_tested,
            "mean_ks_all": float(table["ks_statistic"].mean()),
            "mean_ks_tested": (
                float(table.loc[tested, "ks_statistic"].mean()) if n_tested else 0.0
            ),
            "share_p_below_alpha": float((table["p_value"] < alpha).mean()),
        }
        rows.append(row)
        logger.info(
            "KS %d vs %d (%d vs %d rows): %d features tested, mean KS all %.4f, "
            "tested %.4f, uncorrected share p<%.2f %.3f",
            year_a, year_b, row["n_rows_a"], row["n_rows_b"], n_tested,
            row["mean_ks_all"], row["mean_ks_tested"], alpha,
            row["share_p_below_alpha"],
        )
    return pd.DataFrame(rows, columns=PAIR_COLUMNS)


def pairs_to_matrix(pairs: pd.DataFrame, years: Sequence[int], column: str) -> pd.DataFrame:
    """Turn one column of ``drift_pairs`` output into a symmetric year x year matrix.

    The diagonal is 0.0, and the index and columns are the years.
    """
    years = [int(y) for y in years]
    matrix = pd.DataFrame(0.0, index=years, columns=years)
    matrix.index.name = YEAR_COLUMN
    matrix.columns.name = YEAR_COLUMN
    for row in pairs.itertuples(index=False):
        value = float(getattr(row, column))
        matrix.loc[row.year_a, row.year_b] = matrix.loc[row.year_b, row.year_a] = value
    return matrix


def drift_matrix(
    df: pd.DataFrame,
    years: Sequence[int],
    alpha: float = 0.05,
    max_rows_per_year: int | None = None,
    method: str = DEFAULT_KS_METHOD,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Year x year drift matrices over every pair of ``years``.

    Two summaries per pair (see ``drift_pairs``):

    - the **mean KS statistic** over all features (the main drift measure;
      constant-and-equal features count as 0), and
    - the **share of features with p < alpha** (secondary, uncorrected for
      multiple tests and dependent on the sample size).

    Use ``max_rows_per_year`` (class-stratified, seeded with
    ``RANDOM_STATE``) to give every pair the same sample size, so that
    cells are comparable.

    Returns:
        ``(mean_ks, share_significant)``: both symmetric, indexed and
        columned by year, with a 0.0 diagonal.
    """
    pairs = drift_pairs(df, years, alpha, max_rows_per_year, method)
    years = [int(y) for y in years]
    return (
        pairs_to_matrix(pairs, years, "mean_ks_all"),
        pairs_to_matrix(pairs, years, "share_p_below_alpha"),
    )


def top_drifting_features(
    df: pd.DataFrame,
    reference_years: Sequence[int],
    compare_years: Sequence[int],
    n: int = 20,
    max_rows_per_year: int | None = None,
    method: str = DEFAULT_KS_METHOD,
) -> pd.DataFrame:
    """The ``n`` most-drifting features between the reference years and each compare year.

    The rows of all ``reference_years`` (pooled, e.g. the training years
    2014-2016) are KS-tested against the rows of each compare year on its own.

    Returns:
        Columns ``compare_year``, ``feature``, ``ks_statistic``, ``p_value``,
        ``mean_reference``, ``mean_compare``; at most ``n`` rows per compare
        year, sorted by ``ks_statistic`` (descending) within each year.

    Raises:
        ValueError: if ``n < 1``, a list of years has duplicates, or a
            compare year is also a reference year.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    reference_years = _checked_years(reference_years, "reference_years")
    compare_years = [int(y) for y in compare_years]
    if len(set(compare_years)) != len(compare_years):
        raise ValueError(f"compare_years contains duplicate years: {compare_years}")
    overlap = sorted(set(reference_years) & set(compare_years))
    if overlap:
        raise ValueError(f"compare_years overlap reference_years: {overlap}")
    _check_max_rows(max_rows_per_year)
    features = _checked_features(df)

    # 1. The pooled reference sample and its per-feature means.
    reference = _year_rows(df, reference_years, features, max_rows_per_year)
    reference_means = pd.Series(reference.mean(axis=0), index=features)

    parts = []
    for year in compare_years:
        # 2. KS-test the reference against this one year and keep the top n.
        compare = _year_rows(df, [year], features, max_rows_per_year)
        table = _sort_by_statistic(
            _ks_arrays(reference, compare, features, method)
        ).head(n)[KS_COLUMNS]
        compare_means = pd.Series(compare.mean(axis=0), index=features)

        # 3. Add the mean count in each sample, to show the direction of drift.
        table.insert(0, "compare_year", year)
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

    Uses an explicit ``Figure`` with the Agg canvas instead of ``pyplot``, so
    no display is needed and the global matplotlib backend is not changed.
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    values = matrix.to_numpy(dtype=float)
    labels = [str(y) for y in matrix.index]

    fig = Figure(figsize=(7, 6))
    FigureCanvasAgg(fig)
    ax = fig.add_subplot()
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
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
