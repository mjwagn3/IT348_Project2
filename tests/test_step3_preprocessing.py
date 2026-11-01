"""Step 3 tests: split by year and StandardScaler pipeline (src/preprocessing.py).

Expectations come from ASSIGNMENT.md Step 3 ("Normalize/Scale Features",
"Split Data" by time), AGENTS.md ("Split by year and leakage rules") and
PLAN.md (Step 3 "How it will be tested", "Step 3 additions" and leakage
guards 1-5). Synthetic tests use small hand-made frames shaped like the
output of Step 1 (feature columns, then `label`, `year`, `source_file`).
Real-data tests load input_data/ and are skipped when it has no CSV files.
"""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import config
from src.preprocessing import (
    assert_disjoint_years,
    format_years,
    make_pipeline,
    split_by_year,
    split_features_target,
    summarize_split,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
META = ("label", "year", "source_file", "apkname")
FEATURES = [f"Landroid/fake/Api{j};.call:()V" for j in range(5)]
SUMMARY_COLUMNS = ["split", "level", "years", "rows", "benign", "malware", "n_features"]


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_frame(
    years: list[int], n_per_year: int = 10, offset_from: int | None = None, seed: int = 0
) -> pd.DataFrame:
    """Step-1-shaped frame: feature columns, then label/year/source_file.

    Each year is class-balanced (labels alternate 0/1). If ``offset_from`` is
    set, every year >= offset_from gets +1000 on every feature, so test-year
    statistics are far from training-year statistics.
    """
    rng = np.random.default_rng(seed)
    parts = []
    for year in years:
        values = rng.poisson(3, size=(n_per_year, len(FEATURES))).astype(np.int32)
        if offset_from is not None and year >= offset_from:
            values = values + 1000
        part = pd.DataFrame(values, columns=FEATURES)
        part["label"] = np.array([i % 2 for i in range(n_per_year)], dtype=np.int8)
        part["year"] = year
        part["source_file"] = [
            f"sampled_{year}_{'malware' if i % 2 else 'benign'}_api.csv"
            for i in range(n_per_year)
        ]
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


TRAIN = [2014, 2015, 2016]
TEST = [2017, 2018, 2019]


@pytest.fixture()
def synth_df() -> pd.DataFrame:
    return make_frame(TRAIN + TEST, n_per_year=12, offset_from=2017)


# ---------------------------------------------------------------------------
# Guard 1: assert_disjoint_years
# ---------------------------------------------------------------------------
def test_assert_disjoint_years_accepts_disjoint_sets():
    assert_disjoint_years([2014, 2015, 2016], [2017, 2018])  # must not raise


def test_assert_disjoint_years_raises_on_overlap():
    with pytest.raises(ValueError):
        assert_disjoint_years([2014, 2015, 2016], [2016, 2017])


@pytest.mark.parametrize("train, test", [([], [2017]), ([2014], [])])
def test_assert_disjoint_years_raises_on_empty_set(train, test):
    with pytest.raises(ValueError):
        assert_disjoint_years(train, test)


# ---------------------------------------------------------------------------
# Guard 2: split_by_year
# ---------------------------------------------------------------------------
def test_split_by_year_parts_hold_only_their_own_years(synth_df):
    train_df, test_df = split_by_year(synth_df, TRAIN, TEST)
    assert set(train_df["year"]) == set(TRAIN)
    assert set(test_df["year"]) == set(TEST)
    assert len(train_df) == 12 * len(TRAIN)
    assert len(test_df) == 12 * len(TEST)


def test_split_by_year_train_and_test_share_no_years_or_rows(synth_df):
    train_df, test_df = split_by_year(synth_df, TRAIN, TEST)
    assert set(train_df["year"]).isdisjoint(set(test_df["year"]))
    assert set(train_df.index).isdisjoint(set(test_df.index))
    # No test-year row in train, checked against the original frame by index.
    test_idx = synth_df.index[synth_df["year"].isin(TEST)]
    assert not set(test_idx) & set(train_df.index)


def test_split_by_year_keeps_row_order_and_is_deterministic(synth_df):
    train_a, test_a = split_by_year(synth_df, TRAIN, TEST)
    train_b, test_b = split_by_year(synth_df, TRAIN, TEST)
    pd.testing.assert_frame_equal(train_a, train_b)
    pd.testing.assert_frame_equal(test_a, test_b)
    # No shuffle: rows appear in the same order as in the input frame.
    expected_train = synth_df[synth_df["year"].isin(TRAIN)]
    expected_test = synth_df[synth_df["year"].isin(TEST)]
    assert list(train_a.index) == list(expected_train.index)
    assert list(test_a.index) == list(expected_test.index)
    pd.testing.assert_frame_equal(
        train_a.reset_index(drop=True), expected_train.reset_index(drop=True)
    )


def test_split_by_year_raises_on_overlapping_years(synth_df):
    with pytest.raises(ValueError):
        split_by_year(synth_df, [2014, 2015, 2016], [2016, 2017])


def test_split_by_year_raises_when_requested_year_has_no_rows(synth_df):
    with pytest.raises(ValueError):
        split_by_year(synth_df, TRAIN, [2017, 2020])  # 2020 is not in synth_df


def test_split_by_year_leaves_out_years_in_neither_set(synth_df):
    train_df, test_df = split_by_year(synth_df, [2014], [2018])
    assert set(train_df["year"]) == {2014}
    assert set(test_df["year"]) == {2018}


def test_split_by_year_raises_without_year_column(synth_df):
    with pytest.raises(ValueError):
        split_by_year(synth_df.drop(columns="year"), TRAIN, TEST)


# ---------------------------------------------------------------------------
# Guard 5: split_features_target
# ---------------------------------------------------------------------------
def test_split_features_target_never_returns_apkname(synth_df):
    # apkname is dropped in Step 1; if it is present anyway, it must be either
    # rejected (ValueError) or kept out of X. It must never be a feature.
    df = synth_df.copy()
    df.insert(0, "apkname", [f"app{i}" for i in range(len(df))])
    try:
        X, _ = split_features_target(df)
    except ValueError:
        return
    assert "apkname" not in X.columns


def test_split_features_target_excludes_metadata_and_uses_float32(synth_df):
    X, y = split_features_target(synth_df)
    for col in META:
        assert col not in X.columns
    assert list(X.columns) == FEATURES
    assert all(X.dtypes == np.float32)
    assert set(np.unique(y)) <= {0, 1}
    assert len(X) == len(y)
    np.testing.assert_array_equal(y.to_numpy(), synth_df["label"].to_numpy())


def test_split_features_target_raises_on_missing_label(synth_df):
    with pytest.raises(ValueError):
        split_features_target(synth_df.drop(columns="label"))


def test_split_features_target_raises_on_non_binary_label(synth_df):
    df = synth_df.copy()
    df.loc[0, "label"] = 2
    with pytest.raises(ValueError):
        split_features_target(df)


def test_train_and_test_have_identical_columns_in_same_order(synth_df):
    train_df, test_df = split_by_year(synth_df, TRAIN, TEST)
    X_train, _ = split_features_target(train_df)
    X_test, _ = split_features_target(test_df)
    assert list(X_train.columns) == list(X_test.columns)
    assert list(X_train.columns) == FEATURES
    assert X_train.dtypes.equals(X_test.dtypes)


# ---------------------------------------------------------------------------
# Guard 3: scaler fitted on training years only, inside a Pipeline
# ---------------------------------------------------------------------------
def _fit_on_train(df: pd.DataFrame):
    train_df, test_df = split_by_year(df, TRAIN, TEST)
    X_train, y_train = split_features_target(train_df)
    X_test, y_test = split_features_target(test_df)
    pipe = make_pipeline(LogisticRegression(max_iter=1000))
    pipe.fit(X_train, y_train)
    return pipe, X_train, X_test


def test_make_pipeline_has_scaler_then_model_steps():
    pipe = make_pipeline(LogisticRegression())
    assert isinstance(pipe, Pipeline)
    names = [name for name, _ in pipe.steps]
    assert names == ["scaler", "model"]
    assert isinstance(pipe.named_steps["scaler"], StandardScaler)
    assert isinstance(pipe.named_steps["model"], LogisticRegression)


def test_make_pipeline_returns_independent_unfitted_steps():
    model = LogisticRegression()
    p1 = make_pipeline(model)
    p2 = make_pipeline(model)
    assert p1.named_steps["scaler"] is not p2.named_steps["scaler"]
    assert p1.named_steps["model"] is not p2.named_steps["model"]
    assert p1.named_steps["model"] is not model  # model is cloned
    assert not hasattr(p1.named_steps["scaler"], "mean_")


def test_scaler_statistics_equal_training_only_values(synth_df):
    pipe, X_train, _ = _fit_on_train(synth_df)
    scaler = pipe.named_steps["scaler"]
    train_vals = X_train.to_numpy(dtype=np.float64)
    all_vals = split_features_target(synth_df)[0].to_numpy(dtype=np.float64)
    np.testing.assert_allclose(scaler.mean_, train_vals.mean(axis=0), rtol=1e-5)
    np.testing.assert_allclose(scaler.scale_, train_vals.std(axis=0), rtol=1e-4)
    # Test years are shifted by +1000, so train+test stats would be far off.
    assert not np.allclose(scaler.mean_, all_vals.mean(axis=0), rtol=1e-2)
    assert scaler.n_samples_seen_ == len(X_train)


def test_scaled_training_columns_have_mean_near_zero_and_unit_std(synth_df):
    pipe, X_train, _ = _fit_on_train(synth_df)
    Z = pipe.named_steps["scaler"].transform(X_train)
    np.testing.assert_allclose(Z.mean(axis=0), 0.0, atol=1e-4)
    np.testing.assert_allclose(Z.std(axis=0), 1.0, atol=1e-3)


def test_test_data_is_transformed_not_refit(synth_df):
    pipe, X_train, X_test = _fit_on_train(synth_df)
    scaler = pipe.named_steps["scaler"]
    mean_before = scaler.mean_.copy()
    scale_before = scaler.scale_.copy()
    pipe.predict(X_test)
    # predict must not refit the scaler.
    np.testing.assert_array_equal(scaler.mean_, mean_before)
    np.testing.assert_array_equal(scaler.scale_, scale_before)
    assert scaler.n_samples_seen_ == len(X_train)
    # The test data is scaled with the training statistics, so its mean is far
    # from 0 (test years are shifted by +1000), not re-centred to 0.
    Z_test = scaler.transform(X_test)
    expected = (X_test.to_numpy(np.float64) - mean_before) / scale_before
    np.testing.assert_allclose(Z_test, expected, rtol=1e-4)
    assert np.all(np.abs(Z_test.mean(axis=0)) > 10)


# ---------------------------------------------------------------------------
# Guard 4: no random split or shuffle in src/
# ---------------------------------------------------------------------------
def test_src_has_no_random_split_or_shuffle():
    offenders = []
    for path in SRC_DIR.glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id == "train_test_split":
                offenders.append(f"{path.name}: train_test_split")
            if isinstance(node, ast.Attribute) and node.attr == "train_test_split":
                offenders.append(f"{path.name}: train_test_split")
            if isinstance(node, ast.alias) and node.name == "train_test_split":
                offenders.append(f"{path.name}: import train_test_split")
            if (
                isinstance(node, ast.keyword)
                and node.arg == "shuffle"
                and isinstance(node.value, ast.Constant)
                and node.value.value is True
            ):
                offenders.append(f"{path.name}: shuffle=True")
    assert offenders == []


# ---------------------------------------------------------------------------
# Step 3 additions: helpers and summary
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "years, expected",
    [((2014, 2015, 2016), "2014-2016"), ((2014, 2016), "2014,2016"), ((2017,), "2017")],
)
def test_format_years(years, expected):
    assert format_years(years) == expected


def test_format_years_raises_on_empty():
    with pytest.raises(ValueError):
        format_years([])


def test_summarize_split_columns_and_counts(synth_df):
    train_df, test_df = split_by_year(synth_df, TRAIN, TEST)
    summary = summarize_split(train_df, test_df)
    assert list(summary.columns) == SUMMARY_COLUMNS
    totals = summary[summary["level"] == "total"].set_index("split")
    assert totals.loc["train", "rows"] == len(train_df)
    assert totals.loc["test", "rows"] == len(test_df)
    assert totals.loc["train", "benign"] + totals.loc["train", "malware"] == len(train_df)
    assert totals.loc["train", "n_features"] == len(FEATURES)
    per_year = summary[summary["level"] == "year"]
    assert len(per_year) == len(TRAIN) + len(TEST)
    assert per_year["rows"].sum() == len(synth_df)


def test_run_preprocessing_writes_summary_and_keeps_metadata(synth_df, tmp_path):
    from src.main import run_preprocessing

    train_df, test_df = run_preprocessing(
        synth_df, tmp_path, train_years=tuple(TRAIN), test_years=tuple(TEST)
    )
    assert set(train_df["year"]) == set(TRAIN)
    assert set(test_df["year"]) == set(TEST)
    assert {"label", "year"} <= set(test_df.columns)
    out = tmp_path / "step3_split_summary.csv"
    assert out.is_file()
    assert list(pd.read_csv(out).columns) == SUMMARY_COLUMNS


# ---------------------------------------------------------------------------
# Real data (skipped when input_data/ has no CSV files)
# ---------------------------------------------------------------------------
HAS_REAL_DATA = REAL_DATA_DIR.is_dir() and any(REAL_DATA_DIR.glob("*.csv"))
requires_real_data = pytest.mark.skipif(
    not HAS_REAL_DATA,
    reason="input_data/ has no CSV files: unzip input_data.zip into the project root",
)


@pytest.fixture(scope="module")
def real_split():
    """Load the real dataset once and split it with the default years."""
    if not HAS_REAL_DATA:
        pytest.skip("input_data/ has no CSV files")
    from src.data_loading import load_dataset

    df = load_dataset(REAL_DATA_DIR)
    train_df, test_df = split_by_year(df, config.TRAIN_YEARS, config.TEST_YEARS)
    del df
    return train_df, test_df


@requires_real_data
def test_real_default_split_years():
    assert tuple(config.TRAIN_YEARS) == (2014, 2015, 2016)
    assert tuple(config.TEST_YEARS) == (2017, 2018, 2019, 2020, 2021)


@requires_real_data
def test_real_split_shapes_and_rows_per_year(real_split):
    train_df, test_df = real_split
    X_train, y_train = split_features_target(train_df)
    X_test, y_test = split_features_target(test_df)
    assert X_train.shape == (54_000, 1_848)
    assert X_test.shape == (45_000, 1_848)
    assert set(train_df["year"]) == {2014, 2015, 2016}
    assert train_df["year"].value_counts().to_dict() == {2014: 18_000, 2015: 18_000, 2016: 18_000}
    assert test_df["year"].value_counts().to_dict() == {
        2017: 18_000, 2018: 18_000, 2019: 3_000, 2020: 3_000, 2021: 3_000
    }


@requires_real_data
def test_real_split_no_shared_years_or_rows(real_split):
    train_df, test_df = real_split
    assert set(train_df["year"]).isdisjoint(set(test_df["year"]))
    assert set(train_df.index).isdisjoint(set(test_df.index))


@requires_real_data
def test_real_split_each_part_and_year_class_balanced(real_split):
    for part in real_split:
        counts = part.groupby("year")["label"].value_counts().unstack()
        assert (counts[0] == counts[1]).all()


@requires_real_data
def test_real_train_and_test_identical_columns(real_split):
    train_df, test_df = real_split
    X_train, _ = split_features_target(train_df)
    X_test, _ = split_features_target(test_df)
    assert list(X_train.columns) == list(X_test.columns)
    assert len(X_train.columns) == 1_848
    for col in META:
        assert col not in X_train.columns
    assert all(X_train.dtypes == np.float32)


@requires_real_data
def test_real_scaler_fit_on_training_years_only(real_split):
    train_df, test_df = real_split
    X_train, y_train = split_features_target(train_df)
    # A cheap model keeps this fast; the scaler is what is under test.
    pipe = make_pipeline(DummyClassifier(strategy="most_frequent"))
    pipe.fit(X_train, y_train)
    scaler = pipe.named_steps["scaler"]
    assert scaler.n_samples_seen_ == 54_000
    train_mean = X_train.to_numpy(dtype=np.float64).mean(axis=0)
    np.testing.assert_allclose(scaler.mean_, train_mean, rtol=1e-4, atol=1e-4)
    Z = scaler.transform(X_train)
    # Columns with variance get mean ~0; constant columns stay at 0 too.
    assert np.abs(Z.mean(axis=0, dtype=np.float64)).max() < 1e-3
    X_test, _ = split_features_target(test_df)
    pipe.predict(X_test)
    assert scaler.n_samples_seen_ == 54_000
