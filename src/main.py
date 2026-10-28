"""Entry point: ``python -m src.main``.

Runs the project steps in order. So far Step 1 (Prepare the Data) and
Step 2 (Handle Data Drift) are implemented.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import pandas as pd

from src import config
from src.data_loading import (
    get_feature_columns,
    load_dataset,
    summarize_dataset,
    validate_dataset,
)
from src.drift import (
    LARGE_KS_THRESHOLD,
    PIPELINE_KS_METHOD,
    drift_pairs,
    pairs_to_matrix,
    plot_drift_heatmap,
    tested_feature_mask,
    top_drifting_features,
)

logger = logging.getLogger(__name__)


def main(data_dir: Path | None = None, results_dir: Path | None = None) -> None:
    """Run the pipeline.

    Args:
        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
    """
    # Resolve the default paths at call time, so tests can pass tmp paths.
    data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
    results_dir = Path(results_dir) if results_dir is not None else config.RESULTS_DIR

    # --- Step 1: Prepare the Data --------------------------------------------
    # Load all files, drop apkname, add the labels from the file names, combine.
    df = load_dataset(data_dir)
    logger.info(
        "Step 1: %d rows, %d feature columns (+ %d metadata columns), %.1f MB",
        len(df),
        len(get_feature_columns(df)),
        len(config.META_COLUMNS),
        df.memory_usage(deep=True).sum() / 1e6,
    )

    # Check the loaded data against the verified facts (years, files per
    # year, rows per file, feature count); stop with ValueError on a mismatch.
    validate_dataset(df)

    # Summarize per year and save the table used by docs/step1_data_summary.md.
    summary = summarize_dataset(df)
    logger.info("Step 1 per-year summary:\n%s", summary.to_string(index=False))
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "step1_data_summary.csv"
    summary.to_csv(summary_path, index=False)
    logger.info("Saved %s", summary_path)

    # --- Step 2: Handle Data Drift -------------------------------------------
    # Leakage guard 7: the drift results below use every year, including the
    # test years, and are for analysis/reporting only. Nothing here is passed
    # on to the later steps, which always use all feature columns.
    run_drift_analysis(df, results_dir)


# Rows per year for the year x year matrix. 3,000 is the size of the smallest
# years (2019-2021), so every pair is compared at the same sample size and the
# cells are comparable (review R1). Class-stratified: 1,500 benign + 1,500
# malware per year, seeded with RANDOM_STATE.
MATRIX_ROWS_PER_YEAR = 3000


def run_drift_analysis(
    df: pd.DataFrame,
    results_dir: Path,
    alpha: float = 0.05,
    n_top: int = 20,
    max_rows_per_year: int | None = MATRIX_ROWS_PER_YEAR,
) -> None:
    """Step 2: KS drift analysis over all years; saves tables and figures.

    The year x year matrices use at most ``max_rows_per_year`` rows per year
    (class-stratified, ``RANDOM_STATE``); the training-vs-test comparison
    uses all rows. KS p-values use ``method="asymp"``.

    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_mean_ks_tested.csv``,
    ``step2_drift_share_significant.csv``, ``step2_drift_pairs.csv``,
    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``
    and ``step2_drift_mean_ks.png`` to ``results_dir``.
    """
    start = time.perf_counter()
    results_dir.mkdir(parents=True, exist_ok=True)
    years = list(config.ALL_YEARS)

    # 1. Year x year drift over 2014-2021 on equal-size, class-stratified
    #    subsamples. The KS statistic is the main measure; the share of
    #    features with p < alpha is secondary and uncorrected.
    pairs = drift_pairs(
        df, years, alpha=alpha, max_rows_per_year=max_rows_per_year,
        method=PIPELINE_KS_METHOD,
    )
    mean_ks = pairs_to_matrix(pairs, years, "mean_ks_all")
    mean_ks_tested = pairs_to_matrix(pairs, years, "mean_ks_tested")
    share_sig = pairs_to_matrix(pairs, years, "share_p_below_alpha")
    logger.info("Step 2 mean KS over all features (year x year):\n%s", mean_ks.round(4))
    logger.info(
        "Step 2 mean KS over tested features (year x year):\n%s",
        mean_ks_tested.round(4),
    )
    logger.info(
        "Step 2 uncorrected share of features with p < %.2f (year x year):\n%s",
        alpha, share_sig.round(3),
    )
    pairs.to_csv(results_dir / "step2_drift_pairs.csv", index=False)
    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
    mean_ks_tested.to_csv(results_dir / "step2_drift_mean_ks_tested.csv")
    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
    rows_label = (
        f"{max_rows_per_year:,} rows per year" if max_rows_per_year else "all rows"
    )
    plot_drift_heatmap(
        mean_ks,
        results_dir / "step2_drift_mean_ks.png",
        f"Mean KS statistic over all {len(get_feature_columns(df)):,} features\n"
        f"(year x year, {rows_label}, class-stratified)",
    )

    # 2. Training years (pooled, all rows) vs. each test year (all rows), for
    #    every feature. The full ranking gives a per-year summary; the top
    #    n_top features are saved per year.
    n_features = len(get_feature_columns(df))
    ranked = top_drifting_features(
        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features,
        method=PIPELINE_KS_METHOD,
    )
    top = ranked.groupby("compare_year", sort=True).head(n_top).reset_index(drop=True)
    top.to_csv(results_dir / "step2_top_drifting_features.csv", index=False)

    # 3. One summary row per test year: sample sizes, features tested, mean KS
    #    over all and over tested features, max KS, the uncorrected share of
    #    p < alpha, and the number of features with a large KS statistic.
    train_label = f"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}"
    year_counts = df[config.YEAR_COLUMN].value_counts()
    n_reference = int(year_counts.loc[list(config.TRAIN_YEARS)].sum())
    rows = []
    for year, group in ranked.groupby("compare_year", sort=True):
        tested = tested_feature_mask(df, config.TRAIN_YEARS, [year])
        stats = group.set_index("feature")["ks_statistic"]
        rows.append({
            "reference_years": train_label,
            "compare_year": int(year),
            "n_rows_reference": n_reference,
            "n_rows_compare": int(year_counts.loc[year]),
            "n_features_tested": int(tested.sum()),
            "mean_ks_all": float(stats.mean()),
            "mean_ks_tested": float(stats.loc[tested[tested].index].mean()),
            "max_ks": float(stats.max()),
            "share_p_below_alpha_uncorrected": float((group["p_value"] < alpha).mean()),
            f"n_ks_above_{LARGE_KS_THRESHOLD:g}": int((stats > LARGE_KS_THRESHOLD).sum()),
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
    logger.info(
        "Step 2 training years %s vs. each test year (all rows):\n%s",
        train_label, summary.round(4).to_string(index=False),
    )

    logger.info(
        "Step 2 done in %.1f s; saved drift tables and heatmap to %s",
        time.perf_counter() - start, results_dir,
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    main()
