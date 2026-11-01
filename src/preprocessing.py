"""Step 3: Preprocess Data for Model Training.

Splits the combined dataset by year (never randomly), separates the features
from the target, and builds the ``StandardScaler`` + model ``Pipeline`` so the
scaler is only ever fitted on the training years.

This module is the leakage boundary of the project (guards 1-5 in PLAN.md):

- the train and test years must be disjoint and non-empty (guard 1);
- each part is checked row by row to hold only its own years (guard 2);
- scaling happens inside a ``Pipeline``, so ``fit`` only sees training rows
  and test rows only go through ``transform``/``predict`` (guard 3);
- there is no random split or shuffle anywhere (guard 4);
- metadata (``label``, ``year``, ``source_file``) and ``apkname`` are never
  features (guard 5).
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, clone
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import (
    ID_COLUMN,
    LABEL_COLUMN,
    LABEL_MAP,
    META_COLUMNS,
    YEAR_COLUMN,
)
from src.data_loading import get_feature_columns

logger = logging.getLogger(__name__)

# Features are cast to float32 for the models: half the memory of float64,
# and StandardScaler keeps float32 input as float32.
MODEL_DTYPE = np.float32

# Names of the two pipeline steps (used by later steps and by the tests).
SCALER_STEP = "scaler"
MODEL_STEP = "model"


def format_years(years: Sequence[int]) -> str:
    """Format years as ``"2014-2016"`` if consecutive, else ``"2014,2016"``.

    A single year is returned as ``"2017"``. The years are sorted first.

    Raises:
        ValueError: if ``years`` is empty.
    """
    ordered = sorted(int(y) for y in years)
    if not ordered:
        raise ValueError("years must not be empty")
    if len(ordered) == 1:
        return str(ordered[0])
    if ordered == list(range(ordered[0], ordered[-1] + 1)):
        return f"{ordered[0]}-{ordered[-1]}"
    return ",".join(str(y) for y in ordered)


def assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None:
    """Check that the train and test years are both non-empty and disjoint.

    Leakage guard 1: a year may never be used for both training and testing.

    Raises:
        ValueError: if either set is empty or if a year is in both sets.
    """
    train_set = {int(y) for y in train_years}
    test_set = {int(y) for y in test_years}
    if not train_set:
        raise ValueError("train_years must not be empty")
    if not test_set:
        raise ValueError("test_years must not be empty")
    overlap = sorted(train_set & test_set)
    if overlap:
        raise ValueError(f"Years {overlap} are in both train_years and test_years")



def assert_train_before_test(train_years: Sequence[int], test_years: Sequence[int]) -> None:
    """Check that every training year comes before every test year.

    Stronger than ``assert_disjoint_years``: train {2014, 2016} and test
    {2015} are disjoint but would test on the past. The drift experiment
    trains on the past and tests on the future only.

    Raises:
        ValueError: if either set is empty or if
            ``max(train_years) >= min(test_years)``.
    """
    train_set = {int(y) for y in train_years}
    test_set = {int(y) for y in test_years}
    if not train_set:
        raise ValueError("train_years must not be empty")
    if not test_set:
        raise ValueError("test_years must not be empty")
    if max(train_set) >= min(test_set):
        raise ValueError(
            f"Training year {max(train_set)} is not before test year "
            f"{min(test_set)}: every training year must come before every test year"
        )

def split_by_year(
    df: pd.DataFrame,
    train_years: Sequence[int],
    test_years: Sequence[int],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split ``df`` into a training part and a test part by the ``year`` column.

    The split is time-based, with no shuffle and no sampling: rows keep their
    original order and index. Years in neither set are left out.

    Raises:
        ValueError: if the years overlap or a set is empty (guard 1), if
            ``df`` has no ``year`` column, if the index of ``df`` is not
            unique, if a requested year has no rows,
            or if a part contains a year it should not (guard 2).
    """
    # 1. Guard 1: the two sets of years must be disjoint and non-empty.
    assert_disjoint_years(train_years, test_years)
    if YEAR_COLUMN not in df.columns:
        raise ValueError(f"df has no {YEAR_COLUMN!r} column")
    # The index-overlap check below needs a unique index; with duplicate
    # labels it would report shared rows even when no row is shared, so a
    # non-unique index gets its own clear error (review comment 5).
    if not df.index.is_unique:
        raise ValueError(
            "df index must be unique (e.g. use pd.concat(..., ignore_index=True) "
            "or df.reset_index(drop=True))"
        )
    train_set = sorted({int(y) for y in train_years})
    test_set = sorted({int(y) for y in test_years})

    # 2. Every requested year must have rows, so a missing file cannot
    #    silently shrink a split.
    present = {int(y) for y in df[YEAR_COLUMN].unique()}
    missing = [y for y in train_set + test_set if y not in present]
    if missing:
        raise ValueError(f"Requested year(s) {missing} have no rows in df")

    # 3. Filter on the year column only (no random split, guard 4). Boolean
    #    indexing already returns new frames, so no extra .copy() is made
    #    (an extra copy would briefly hold the feature matrix once more;
    #    review comment 1).
    train_df = df.loc[df[YEAR_COLUMN].isin(train_set)]
    test_df = df.loc[df[YEAR_COLUMN].isin(test_set)]

    # 4. Guard 2: check the rows themselves, not only the year lists.
    _check_part_years(train_df, train_set, "train")
    _check_part_years(test_df, test_set, "test")
    if not train_df.index.intersection(test_df.index).empty:
        raise ValueError("Train and test parts share row index labels")

    logger.info(
        "Split by year: train %s -> %s, test %s -> %s",
        format_years(train_set), train_df.shape, format_years(test_set), test_df.shape,
    )
    return train_df, test_df


def _check_part_years(part: pd.DataFrame, allowed: Sequence[int], name: str) -> None:
    """Raise ``ValueError`` if ``part`` has any row whose year is not allowed."""
    found = {int(y) for y in part[YEAR_COLUMN].unique()}
    extra = sorted(found - set(allowed))
    if extra:
        raise ValueError(f"The {name} part contains rows from year(s) {extra}")


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Separate the feature matrix ``X`` from the target ``y``.

    ``X`` holds every feature column (``get_feature_columns``) cast to
    ``float32``; ``y`` is the ``label`` column (0 = benign, 1 = malware).
    The index of ``df`` is kept on both.

    Raises:
        ValueError: if ``df`` has no ``label`` column or no feature columns,
            if a metadata column or ``apkname`` would end up in ``X``
            (guard 5, a double check of ``get_feature_columns``), if a
            feature column is not numeric, or if ``y`` has values other
            than 0 and 1.
    """
    if LABEL_COLUMN not in df.columns:
        raise ValueError(f"df has no {LABEL_COLUMN!r} column")
    feature_columns = get_feature_columns(df)
    if not feature_columns:
        raise ValueError("df has no feature columns")

    # Guard 5: metadata and the ID column are never features. The exclusion
    # itself is done by get_feature_columns (and apkname is dropped in
    # Step 1), so this line is only a double check that would catch a future
    # change there; it cannot fail with the current code (review comment 2).
    leaked = [c for c in feature_columns if c in {*META_COLUMNS, ID_COLUMN}]
    if leaked:
        raise ValueError(f"Metadata/ID column(s) {leaked} would be used as features")

    # Independent check that can fail: every feature must be a numeric count.
    # A text column (e.g. an identifier or file name that slipped in) would
    # be caught here instead of failing later in the float32 cast.
    non_numeric = [
        c for c, dtype in df.dtypes[feature_columns].items()
        if not pd.api.types.is_numeric_dtype(dtype)
    ]
    if non_numeric:
        raise ValueError(
            f"{len(non_numeric)} feature column(s) are not numeric, "
            f"e.g. {non_numeric[:5]}"
        )

    # The target must be binary: benign (0) or malware (1).
    y = df[LABEL_COLUMN]
    bad = sorted(set(pd.unique(y)) - set(LABEL_MAP.values()))
    if bad:
        raise ValueError(f"{LABEL_COLUMN!r} has values {bad}; expected only 0/1")

    # Cast the integer counts to float32 for the scaler and the models.
    X = df[feature_columns].astype(MODEL_DTYPE)
    return X, y.copy()


def assert_same_columns(X_train: pd.DataFrame, X_test: pd.DataFrame) -> None:
    """Check that two feature matrices have the same columns in the same order.

    Raises:
        ValueError: if the column names or their order differ; the message
            gives the counts and the first position where they differ.
    """
    train_cols = list(X_train.columns)
    test_cols = list(X_test.columns)
    if train_cols == test_cols:
        return
    first = next(
        (i for i, (a, b) in enumerate(zip(train_cols, test_cols)) if a != b),
        min(len(train_cols), len(test_cols)),
    )
    raise ValueError(
        "X_train and X_test must have the same feature columns in the same "
        f"order: {len(train_cols)} vs. {len(test_cols)} columns, first "
        f"difference at position {first}"
    )


def build_model_inputs(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    """Build ``X_train, y_train, X_test, y_test`` once from a year split.

    Calls ``split_features_target`` on each part, so the float32 feature
    matrices are built a single time in Step 3 and then reused by the later
    steps instead of being rebuilt (review comment 1).

    Raises:
        ValueError: from ``split_features_target`` (see there), or if
            ``X_train`` and ``X_test`` do not have the same columns in the
            same order (``assert_same_columns``).
    """
    X_train, y_train = split_features_target(train_df)
    X_test, y_test = split_features_target(test_df)
    # The model is applied to the test rows column by column, so both parts
    # must have the same feature columns in the same order. This holds when
    # both come from one frame, but later steps build X from other slices,
    # so it is checked explicitly and fails early (review comment 3).
    assert_same_columns(X_train, X_test)
    logger.info(
        "Model inputs: X_train %s (%s), y_train %s; X_test %s (%s), y_test %s",
        X_train.shape, X_train.dtypes.iloc[0], y_train.shape,
        X_test.shape, X_test.dtypes.iloc[0], y_test.shape,
    )
    return X_train, y_train, X_test, y_test


def make_pipeline(model: BaseEstimator) -> Pipeline:
    """Return ``Pipeline([("scaler", StandardScaler()), ("model", clone(model))])``.

    Guard 3: every call creates a new, unfitted scaler and an unfitted clone
    of ``model``, so pipelines never share state. Calling ``fit`` on the
    pipeline with the training rows learns the scaler's means and standard
    deviations from those rows only; ``predict`` on test rows only applies
    them.
    """
    return Pipeline(
        [
            (SCALER_STEP, StandardScaler()),
            (MODEL_STEP, clone(model)),
        ]
    )


def summarize_split(train_df: pd.DataFrame, test_df: pd.DataFrame) -> pd.DataFrame:
    """Summarize a train/test split: one total row per part, then one row per year.

    Columns: ``split`` (``train``/``test``), ``level`` (``total``/``year``),
    ``years`` (e.g. ``"2014-2016"`` or ``"2017"``), ``rows``, ``benign``,
    ``malware``, ``n_features``.
    """
    rows = []
    for name, part in (("train", train_df), ("test", test_df)):
        n_features = len(get_feature_columns(part))
        labels = part[LABEL_COLUMN]
        years = sorted(int(y) for y in part[YEAR_COLUMN].unique())
        # Total row for the whole part.
        rows.append({
            "split": name,
            "level": "total",
            "years": format_years(years),
            "rows": int(len(part)),
            "benign": int((labels == LABEL_MAP["benign"]).sum()),
            "malware": int((labels == LABEL_MAP["malware"]).sum()),
            "n_features": n_features,
        })
        # One row per year in the part (each test year is evaluated alone).
        for year, group in part.groupby(YEAR_COLUMN, sort=True):
            year_labels = group[LABEL_COLUMN]
            rows.append({
                "split": name,
                "level": "year",
                "years": str(int(year)),
                "rows": int(len(group)),
                "benign": int((year_labels == LABEL_MAP["benign"]).sum()),
                "malware": int((year_labels == LABEL_MAP["malware"]).sum()),
                "n_features": n_features,
            })
    return pd.DataFrame(
        rows,
        columns=["split", "level", "years", "rows", "benign", "malware", "n_features"],
    )
