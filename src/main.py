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
from src.drift import drift_matrix, plot_drift_heatmap, top_drifting_features
from src.data_loading import (
    get_feature_columns,
    load_dataset,
    summarize_dataset,
    validate_dataset,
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


def run_drift_analysis(
    df: pd.DataFrame, results_dir: Path, alpha: float = 0.05, n_top: int = 20
) -> None:
    """Step 2: KS drift analysis over all years; saves tables and figures.

    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_share_significant.csv``,
    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``
    and ``step2_drift_mean_ks.png`` to ``results_dir``.
    """
    start = time.perf_counter()
    results_dir.mkdir(parents=True, exist_ok=True)

    # 1. Year x year matrices over 2014-2021 (mean KS statistic and share of
    #    features with p < alpha), plus a heatmap of the mean KS matrix.
    mean_ks, share_sig = drift_matrix(df, config.ALL_YEARS, alpha=alpha)
    logger.info("Step 2 mean KS statistic (year x year):\n%s", mean_ks.round(4))
    logger.info(
        "Step 2 share of features with p < %.2f (year x year):\n%s",
        alpha, share_sig.round(3),
    )
    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
    plot_drift_heatmap(
        mean_ks,
        results_dir / "step2_drift_mean_ks.png",
        "Mean KS statistic over 1,848 features (year x year)",
    )

    # 2. Training years (pooled) vs. each test year, for every feature. The
    #    full ranking gives a per-year summary; the top n are saved per year.
    n_features = len(get_feature_columns(df))
    ranked = top_drifting_features(
        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features
    )
    top = ranked.groupby("compare_year", sort=True).head(n_top).reset_index(drop=True)
    top.to_csv(results_dir / "step2_top_drifting_features.csv", index=False)

    train_label = f"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}"
    summary = (
        ranked.groupby("compare_year", sort=True)
        .agg(
            mean_ks=("ks_statistic", "mean"),
            max_ks=("ks_statistic", "max"),
            share_p_below_alpha=("p_value", lambda p: float((p < alpha).mean())),
            n_ks_above_0_1=("ks_statistic", lambda s: int((s > 0.1).sum())),
        )
        .reset_index()
    )
    summary.insert(0, "reference_years", train_label)
    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
    logger.info(
        "Step 2 training years %s vs. each test year:\n%s",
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
