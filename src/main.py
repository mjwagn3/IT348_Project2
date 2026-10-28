"""Entry point: ``python -m src.main``.

Runs the project steps in order. So far only Step 1 (Prepare the Data) is
implemented.
"""

from __future__ import annotations

import logging
from pathlib import Path

from src import config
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


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    main()
