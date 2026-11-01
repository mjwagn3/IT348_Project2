"""Entry point: ``python -m src.main``.

Runs the project steps in order. So far Step 1 (Prepare the Data),
Step 2 (Handle Data Drift), Step 3 (Preprocess Data), Step 4 (Apply
Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance),
Step 6 (Test Data Prediction) and Step 7 (Sustainable ML Approach) are
implemented.

Usage::

    python -m src.main               # all implemented steps
    python -m src.main --skip-drift  # skip the slow Step 2 drift analysis
"""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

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
from src.evaluation import (
    accuracy_by_year_table,
    evaluate_overall,
    evaluate_per_year,
    plot_accuracy_by_year,
    save_table,
)
from src.metrics import compute_metrics
from src.models import FIT_SECONDS_ATTR, get_classifiers, train_classifiers
from src.preprocessing import (
    MODEL_STEP,
    SCALER_STEP,
    assert_disjoint_years,
    assert_train_before_test,
    build_model_inputs,
    format_years,
    split_by_year,
    summarize_split,
)
from src.sustainable import (
    RETRAIN_EXPANDING,
    STATIC,
    accuracy_gain_vs_static,
    check_consecutive_years,
    compare_approaches,
    incremental_learning,
    periodic_retraining,
    plot_sustainable_accuracy,
    static_evaluation,
    summarize_timings,
)

logger = logging.getLogger(__name__)


def main(
    data_dir: Path | None = None,
    results_dir: Path | None = None,
    run_drift: bool = True,
) -> None:
    """Run the pipeline.

    Args:
        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
        run_drift: run the Step 2 drift analysis (about 1.5 min). Step 2 is
            for reporting only and nothing later depends on it, so it can be
            skipped (``--skip-drift``) when only the later steps are needed.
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
    if run_drift:
        run_drift_analysis(df, results_dir)
    else:
        logger.info("Step 2: skipped (run_drift=False / --skip-drift)")

    # --- Step 3: Preprocess Data ---------------------------------------------
    # Split by year (train 2014-2016, test 2017-2021), separate X and y. The
    # StandardScaler is not fitted here: it lives inside each model's
    # Pipeline (preprocessing.make_pipeline), so it is fitted in Step 4 on
    # the training rows only.
    train_df, test_df = run_preprocessing(df, results_dir)

    # Separate the features from the target once (float32 X, 0/1 y). This
    # also checks that no metadata column or apkname is a feature (guard 5)
    # and that y is 0/1. Step 4 trains on X_train/y_train; the test parts
    # are reused by Steps 5-6 instead of being cast again (review comment 1).
    X_train, y_train, X_test, y_test = build_model_inputs(train_df, test_df)

    # --- Step 4: Apply Machine Learning Classifiers --------------------------
    # Train Logistic Regression and Random Forest, each in its own
    # StandardScaler + model Pipeline, on the training years only. The
    # fitted pipelines stay in memory for Steps 5-6.
    # Guard 1 re-check on the data itself (review comment 2): compare the
    # year values actually present in the train and test rows, not the config
    # constants. The train_years label for the summary is derived from the
    # same rows, so it always describes what X_train really contains.
    data_train_years = tuple(
        sorted(int(y) for y in train_df[config.YEAR_COLUMN].unique())
    )
    data_test_years = tuple(
        sorted(int(y) for y in test_df[config.YEAR_COLUMN].unique())
    )
    assert_disjoint_years(data_train_years, data_test_years)
    models = run_training(
        X_train, y_train, results_dir, train_years=data_train_years
    )
    logger.info("Step 4: %d fitted pipelines ready: %s", len(models), list(models))

    # --- Step 5: Evaluate Classifier Performance -----------------------------
    # Score the frozen Step 4 pipelines on all test years pooled (2017-2021)
    # with predict only. The per-year breakdown is Step 6.
    overall = run_evaluation(models, X_train, y_train, X_test, y_test, results_dir)

    # --- Step 6: Test Data Prediction ----------------------------------------
    # Score the same frozen pipelines on each test year separately (predict
    # only). Only test_df (2017-2021) is passed, so no training year is
    # scored here.
    # The guard and the figure title use the years actually present in the
    # training rows (data_train_years), not the config constant (Step 6
    # review comment 1).
    per_year = run_per_year_evaluation(
        models, test_df, results_dir, overall=overall,
        train_years=data_train_years,
    )

    # --- Step 7: Sustainable ML Approach -------------------------------------
    # Compare the never-updated models with periodic retraining (expanding
    # and 3-year sliding window) and an incremental SGD learner, on each year
    # 2017-2021. Every model scored on year Y has only seen years < Y. The
    # Step 3-6 matrices and pipelines are no longer needed; free them first,
    # because Step 7 builds its own per-year inputs from df.
    del X_train, y_train, X_test, y_test, models, train_df, test_df
    run_sustainable(df, results_dir, step6_per_year=per_year)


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


def run_preprocessing(
    df: pd.DataFrame,
    results_dir: Path,
    train_years: tuple[int, ...] = config.TRAIN_YEARS,
    test_years: tuple[int, ...] = config.TEST_YEARS,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Step 3: split ``df`` by year, check the split and save its summary.

    Writes ``step3_split_summary.csv`` to ``results_dir`` and returns
    ``(train_df, test_df)``; both still hold the metadata columns, so later
    steps can score each test year separately.
    """
    # Leakage guard 1 (also checked inside split_by_year): the training and
    # test years must be disjoint and non-empty.
    assert_disjoint_years(train_years, test_years)

    # Time-based split on the year column only: no shuffle, no sampling.
    train_df, test_df = split_by_year(df, train_years, test_years)

    # Log the sizes from the split frames themselves. X/y are not built here
    # just for logging (review comment 1); main builds them once with
    # build_model_inputs and keeps them for the later steps.
    logger.info(
        "Step 3: train %d rows x %d features, malware share %.3f; "
        "test %d rows x %d features, malware share %.3f",
        len(train_df), len(get_feature_columns(train_df)),
        float(train_df[config.LABEL_COLUMN].mean()),
        len(test_df), len(get_feature_columns(test_df)),
        float(test_df[config.LABEL_COLUMN].mean()),
    )

    # Save the split summary (totals and per year) for the Step 3 report.
    summary = summarize_split(train_df, test_df)
    logger.info("Step 3 split summary:\n%s", summary.to_string(index=False))
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "step3_split_summary.csv"
    summary.to_csv(summary_path, index=False)
    logger.info("Saved %s", summary_path)
    return train_df, test_df


def run_training(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    results_dir: Path,
    train_years: tuple[int, ...] = config.TRAIN_YEARS,
) -> dict[str, Pipeline]:
    """Step 4: train every classifier from ``get_classifiers`` on the training rows.

    All classifiers are fitted in one ``train_classifiers`` call, which times
    each fit once and attaches it to the pipeline (``FIT_SECONDS_ATTR``); the
    CSV ``fit_seconds`` is that same value (review comment 3). Writes
    ``step4_training_summary.csv`` to ``results_dir`` (one row per classifier: training years, rows, features,
    fit time, scaler rows seen, iterations for Logistic Regression) and
    returns the fitted pipelines keyed by classifier name.

    ``train_years`` is only the label written to the CSV (``X_train`` has no
    ``year`` column), so it must describe the rows in ``X_train``; ``main``
    derives it from the ``year`` column of the training rows.
    """
    # Fit every classifier's own pipeline on the training rows only, in one
    # call; train_classifiers times each fit once (review comment 3).
    models = train_classifiers(get_classifiers(), X_train, y_train)

    rows = []
    for name, pipeline in models.items():
        # Record what was fitted: the scaler must have seen exactly the
        # training rows, and Logistic Regression's iteration count shows
        # whether lbfgs converged before max_iter.
        fit_seconds = getattr(pipeline, FIT_SECONDS_ATTR)
        model = pipeline.named_steps[MODEL_STEP]
        n_iter = getattr(model, "n_iter_", None)
        max_iter = getattr(model, "max_iter", None)

        # Convergence check (review comment 1): if lbfgs used all max_iter
        # iterations it stopped early, so warn loudly instead of relying on
        # sklearn's ConvergenceWarning, which is easy to miss in the log.
        # Steps 5-7 would otherwise use a non-converged model silently.
        if n_iter is not None and max_iter is not None:
            if int(max(n_iter)) >= int(max_iter):
                logger.warning(
                    "Step 4: %s did NOT converge (n_iter=%d reached max_iter=%d)",
                    name, int(max(n_iter)), int(max_iter),
                )
            else:
                logger.info(
                    "Step 4: %s converged (n_iter=%d < max_iter=%d)",
                    name, int(max(n_iter)), int(max_iter),
                )
        rows.append({
            "classifier": name,
            "estimator": type(model).__name__,
            "train_years": format_years(train_years),
            "n_rows": int(X_train.shape[0]),
            "n_features": int(X_train.shape[1]),
            "scaler_n_samples_seen": int(pipeline.named_steps[SCALER_STEP].n_samples_seen_),
            "fit_seconds": round(fit_seconds, 2),
            "n_iter": int(max(n_iter)) if n_iter is not None else None,
            "max_iter": max_iter,
        })

    summary = pd.DataFrame(rows)
    # Nullable integers: only Logistic Regression has iteration counts.
    summary[["n_iter", "max_iter"]] = summary[["n_iter", "max_iter"]].astype("Int64")
    logger.info("Step 4 training summary:\n%s", summary.to_string(index=False))
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "step4_training_summary.csv"
    summary.to_csv(summary_path, index=False)
    logger.info("Saved %s", summary_path)
    return models


def run_evaluation(
    models: Mapping[str, Pipeline],
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    results_dir: Path,
) -> pd.DataFrame:
    """Step 5: evaluate every fitted pipeline on the pooled test rows.

    Writes ``step5_overall_metrics.csv`` to ``results_dir`` (one row per
    classifier: ``n_rows``, accuracy, precision, recall, F1 with malware = 1,
    and the confusion counts) and returns that table. The training-set
    accuracy is only logged, as a reference for how much the score drops on
    the later years; it is not saved and never used to change a model.
    """
    # Training-set accuracy for reference (predict only). It is computed
    # through compute_metrics, so it gets the same length and label checks as
    # the test metrics. It is usually optimistic (rows the model was fitted
    # on), but not guaranteed to be higher than the test accuracy.
    for name, pipeline in models.items():
        train_accuracy = compute_metrics(y_train, pipeline.predict(X_train))["accuracy"]
        logger.info("Step 5: %s training-set accuracy %.4f (reference only)",
                    name, train_accuracy)

    # Overall metrics on all test years together. Accuracy is the primary
    # metric; the pooled score is weighted toward 2017-2018 (18,000 rows each
    # vs. 3,000 for each of 2019-2021).
    overall = evaluate_overall(models, X_test, y_test)
    logger.info("Step 5 overall test metrics (2017-2021 pooled):\n%s",
                overall.round(4).to_string(index=False))
    save_table(overall, results_dir / "step5_overall_metrics.csv")
    return overall


# Tolerance for the check that the per-year results add up to the Step 5
# pooled results (row-weighted mean of the per-year accuracies).
_POOLED_ACCURACY_TOLERANCE = 1e-9


def run_per_year_evaluation(
    models: Mapping[str, Pipeline],
    test_df: pd.DataFrame,
    results_dir: Path,
    overall: pd.DataFrame | None = None,
    train_years: Sequence[int] = config.TRAIN_YEARS,
) -> pd.DataFrame:
    """Step 6: evaluate every fitted pipeline on each test year separately.

    Writes ``step6_per_year_metrics.csv`` (long: one row per classifier and
    year, the ``evaluate_per_year`` columns), ``step6_accuracy_by_year.csv``
    (wide: rows = years, columns = classifiers) and
    ``step6_accuracy_by_year.png`` to ``results_dir`` and returns the long
    table.

    If ``overall`` (the Step 5 table) is given, the per-year rows are checked
    against it: per classifier, the year row counts and confusion counts must
    sum to the pooled ones, and the row-weighted mean of the per-year
    accuracies must equal the pooled accuracy. A mismatch raises
    ``ValueError``, because it would mean the two steps scored different rows.

    ``train_years`` are the years the pipelines were actually trained on
    (``main`` passes the years present in the training rows). They are used
    for the leakage guard and the figure title. The default
    (``config.TRAIN_YEARS``) keeps older callers working.
    """
    train_years = tuple(sorted(int(y) for y in train_years))
    # Leakage guard: the years scored here must not include a training year.
    scored_years = tuple(sorted(int(y) for y in test_df[config.YEAR_COLUMN].unique()))
    assert_disjoint_years(train_years, scored_years)
    # Temporal guard (review comment 2): disjoint is not enough; every
    # training year must come before every scored year (train on the past,
    # test on the future).
    assert_train_before_test(train_years, scored_years)

    # One row per (classifier, year); predict only, on each year's rows.
    per_year = evaluate_per_year(models, test_df)
    logger.info("Step 6 per-year test metrics:\n%s",
                per_year.round(4).to_string(index=False))

    if overall is not None:
        _check_per_year_against_overall(per_year, overall)

    # Wide accuracy table (primary metric) for the report and for Step 7.
    accuracy = accuracy_by_year_table(per_year)
    logger.info("Step 6 accuracy by test year:\n%s", accuracy.round(4).to_string())

    save_table(per_year, results_dir / "step6_per_year_metrics.csv")
    save_table(accuracy.reset_index(), results_dir / "step6_accuracy_by_year.csv")
    plot_accuracy_by_year(
        accuracy,
        results_dir / "step6_accuracy_by_year.png",
        f"Accuracy per test year (models trained on "
        f"{format_years(train_years)}, never updated)",
    )
    return per_year


def _check_per_year_against_overall(per_year: pd.DataFrame, overall: pd.DataFrame) -> None:
    """Raise ``ValueError`` if the per-year rows do not add up to the Step 5 rows."""
    # Both tables must list the same classifiers (review comment 3); the
    # loop below only visits the classifiers in the Step 5 table.
    per_year_names = set(per_year["classifier"])
    overall_names = set(overall["classifier"])
    if per_year_names != overall_names:
        raise ValueError(
            "Step 6 and Step 5 list different classifiers: only in Step 6 "
            f"{sorted(per_year_names - overall_names)}, only in Step 5 "
            f"{sorted(overall_names - per_year_names)}"
        )
    for _, pooled in overall.iterrows():
        name = pooled["classifier"]
        rows = per_year[per_year["classifier"] == name]
        for column in ("n_rows", "tn", "fp", "fn", "tp"):
            if int(rows[column].sum()) != int(pooled[column]):
                raise ValueError(
                    f"Step 6 {name}: per-year {column} sums to "
                    f"{int(rows[column].sum())}, Step 5 has {int(pooled[column])}"
                )
        weighted = float((rows["accuracy"] * rows["n_rows"]).sum() / rows["n_rows"].sum())
        if abs(weighted - float(pooled["accuracy"])) > _POOLED_ACCURACY_TOLERANCE:
            raise ValueError(
                f"Step 6 {name}: row-weighted per-year accuracy {weighted:.10f} "
                f"!= Step 5 accuracy {float(pooled['accuracy']):.10f}"
            )
    logger.info("Step 6: per-year results add up to the Step 5 pooled results")


# Sliding-window size for periodic retraining (approach retrain_window3).
RETRAIN_WINDOW = 3


def run_sustainable(
    df: pd.DataFrame,
    results_dir: Path,
    step6_per_year: pd.DataFrame | None = None,
    train_years: Sequence[int] = config.TRAIN_YEARS,
    eval_years: Sequence[int] = config.TEST_YEARS,
) -> pd.DataFrame:
    """Step 7: never-updated vs. retrained vs. incremental models, per eval year.

    Runs, for both classifiers from ``get_classifiers``: ``static_evaluation``
    (fit once on ``train_years``), ``periodic_retraining`` with an expanding
    window and with a ``RETRAIN_WINDOW``-year sliding window; and
    ``incremental_learning`` (SGD ``partial_fit`` plus its frozen SGD
    baseline). Writes ``step7_sustainable_results.csv`` (long),
    ``step7_comparison.csv`` (accuracy, eval year x approach/classifier, plus
    the mean), ``step7_gain_vs_static.csv``, ``step7_runtime.csv`` and
    ``step7_accuracy_by_year.png`` to ``results_dir`` and returns the long
    table.

    If ``step6_per_year`` is given, the static accuracy of every Step 6
    classifier must equal its Step 6 accuracy in every year (within 1e-9),
    otherwise ``ValueError``: both steps fit the same pipeline on the same
    rows, so a difference would mean they did not.
    """
    train_years = tuple(sorted(int(y) for y in train_years))
    eval_years = tuple(sorted(int(y) for y in eval_years))
    # Guards 1 and 8 up front; each approach also checks guard 8 before
    # every single evaluation.
    assert_disjoint_years(train_years, eval_years)
    assert_train_before_test(train_years, eval_years)
    # Review comment 1: periodic retraining uses range(first_train_year, Y)
    # and the incremental learner only learns from scored years, so a gap in
    # the years would make the approaches see different data. Fail early.
    check_consecutive_years(train_years, train_years[0], "train_years")
    check_consecutive_years(eval_years, train_years[-1] + 1, "eval_years")
    classifiers = get_classifiers()
    timings: list[dict] = []

    # Each approach is timed as a whole (fits + predictions), and every fit
    # is also recorded in ``timings`` for the per-approach cost table.
    parts = []
    runs = (
        (STATIC, lambda: static_evaluation(
            df, classifiers, train_years, eval_years, timings=timings)),
        (RETRAIN_EXPANDING, lambda: periodic_retraining(
            df, classifiers, eval_years, first_train_year=train_years[0],
            timings=timings)),
        (f"retrain_window{RETRAIN_WINDOW}", lambda: periodic_retraining(
            df, classifiers, eval_years, first_train_year=train_years[0],
            window=RETRAIN_WINDOW, timings=timings)),
        ("incremental (+ static sgd)", lambda: incremental_learning(
            df, train_years, eval_years, random_state=config.RANDOM_STATE,
            timings=timings)),
    )
    for label, run in runs:
        start = time.perf_counter()
        parts.append(run())
        logger.info("Step 7: %s done in %.1f s (wall clock, fits + predictions)",
                    label, time.perf_counter() - start)
    results = pd.concat(parts, ignore_index=True)
    logger.info("Step 7 results:\n%s", results.round(4).to_string(index=False))

    # Save the long table first (review comment 4): if the Step 6 check below
    # fails, the results of the ~4 minute run are still on disk to debug.
    save_table(results, results_dir / "step7_sustainable_results.csv")
    if step6_per_year is not None:
        _check_static_against_step6(results, step6_per_year)

    # Wide accuracy table, gain over the never-updated model, and fit cost.
    comparison = compare_approaches(results)
    gain = accuracy_gain_vs_static(results)
    runtime = summarize_timings(timings)
    logger.info("Step 7 accuracy by eval year:\n%s", comparison.round(4).to_string())
    logger.info("Step 7 accuracy gain vs. static:\n%s",
                gain.round(4).to_string(index=False))
    logger.info("Step 7 fit cost per approach:\n%s",
                runtime.round(2).to_string(index=False))

    save_table(comparison.reset_index(), results_dir / "step7_comparison.csv")
    save_table(gain, results_dir / "step7_gain_vs_static.csv")
    save_table(runtime, results_dir / "step7_runtime.csv")
    plot_sustainable_accuracy(
        results,
        results_dir / "step7_accuracy_by_year.png",
        f"Accuracy per eval year: never updated (static, trained on "
        f"{format_years(train_years)}) vs. retrained vs. incremental",
    )
    return results


def _check_static_against_step6(results: pd.DataFrame, per_year: pd.DataFrame) -> None:
    """Raise ``ValueError`` if a static Step 7 accuracy differs from Step 6."""
    static = results[results["approach"] == STATIC].set_index(["classifier", "eval_year"])
    for _, row in per_year.iterrows():
        key = (row["classifier"], int(row["year"]))
        if key not in static.index:
            raise ValueError(f"Step 7 has no static row for {key}")
        step7 = float(static.loc[key, "accuracy"])
        if abs(step7 - float(row["accuracy"])) > _POOLED_ACCURACY_TOLERANCE:
            raise ValueError(
                f"Step 7 static accuracy {step7:.10f} for {key} != Step 6 "
                f"accuracy {float(row['accuracy']):.10f}"
            )
    logger.info("Step 7: static accuracies equal the Step 6 per-year accuracies")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the command-line options of ``python -m src.main``."""
    parser = argparse.ArgumentParser(
        prog="python -m src.main",
        description="Run the IT348 Project 2 pipeline (Steps 1-7).",
    )
    parser.add_argument(
        "--skip-drift",
        action="store_true",
        help="skip the Step 2 drift analysis (reporting only, about 1.5 min)",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    args = parse_args()
    main(run_drift=not args.skip_drift)
