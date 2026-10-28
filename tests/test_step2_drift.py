"""Step 2 tests: KS drift analysis (src/drift.py).

Expectations come from PLAN.md (Step 2, "How it will be tested", and leakage
guard 7) and AGENTS.md. Synthetic tests use small hand-made frames shaped like
the output of Step 1 (feature columns + `label`, `year`, `source_file`).
Real-data tests use input_data/ and are skipped only if that folder is missing.
"""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import ks_2samp

from src import config
from src.drift import drift_matrix, ks_drift, top_drifting_features

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
META = {"label", "year", "source_file", "apkname"}
KS_COLUMNS = ["feature", "ks_statistic", "p_value"]
TOP_COLUMNS = ["compare_year", "feature", "ks_statistic", "p_value",
               "mean_reference", "mean_compare"]


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_frame(per_year: dict[int, dict[str, list]]) -> pd.DataFrame:
    """Build a Step-1-shaped frame: feature columns first, then label/year/source_file.

    `per_year` maps year -> {feature_name: values}. Labels alternate 0/1 so each
    year is balanced; they are metadata and must not affect the KS results.
    """
    parts = []
    for year, feats in per_year.items():
        n = len(next(iter(feats.values())))
        part = pd.DataFrame({k: np.asarray(v, dtype=np.int32) for k, v in feats.items()})
        part["label"] = np.array([i % 2 for i in range(n)], dtype=np.int8)
        part["year"] = year
        part["source_file"] = [
            f"sampled_{year}_{'malware' if i % 2 else 'benign'}_api.csv" for i in range(n)
        ]
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def random_frame(years, n_rows=40, n_features=6, seed=0, shift_per_year=0):
    rng = np.random.default_rng(seed)
    per_year = {}
    for i, y in enumerate(years):
        per_year[y] = {
            f"f{j}": rng.poisson(2 + shift_per_year * i * (j % 3), size=n_rows)
            for j in range(n_features)
        }
    return make_frame(per_year)


# ---------------------------------------------------------------------------
# ks_drift: synthetic
# ---------------------------------------------------------------------------
def test_ks_drift_output_columns_and_one_row_per_feature():
    df = random_frame([2014, 2015], n_features=5)
    out = ks_drift(df, [2014], [2015])
    assert list(out.columns) == KS_COLUMNS
    assert sorted(out["feature"]) == [f"f{j}" for j in range(5)]
    assert len(out) == 5


def test_identical_samples_give_zero_statistic():
    vals = {"a": [0, 1, 2, 3, 4, 5], "b": [7, 7, 0, 1, 1, 3], "c": [0, 0, 0, 9, 9, 2]}
    df = make_frame({2014: vals, 2015: vals})
    out = ks_drift(df, [2014], [2015])
    assert (out["ks_statistic"] == 0.0).all()
    assert np.allclose(out["p_value"], 1.0)


def test_non_overlapping_feature_gives_statistic_one_and_ranks_first():
    df = make_frame({
        2014: {"same": [1, 2, 3, 1, 2, 3], "shifted": [0] * 6, "mild": [0, 1, 2, 3, 4, 5]},
        2015: {"same": [1, 2, 3, 1, 2, 3], "shifted": [5] * 6, "mild": [1, 2, 3, 4, 5, 6]},
    })
    out = ks_drift(df, [2014], [2015])
    assert out.iloc[0]["feature"] == "shifted"
    assert out.iloc[0]["ks_statistic"] == pytest.approx(1.0)
    assert out.set_index("feature").loc["same", "ks_statistic"] == 0.0


def test_ks_drift_matches_scipy_ks_2samp_directly():
    a_f1 = [0, 1, 1, 2, 3, 5, 8, 0]
    b_f1 = [2, 3, 3, 4, 6, 7, 9, 1]
    a_f2 = [0, 0, 0, 1, 1, 2, 4, 4]
    b_f2 = [0, 1, 1, 1, 2, 2, 2, 3]
    df = make_frame({2016: {"f1": a_f1, "f2": a_f2}, 2019: {"f1": b_f1, "f2": b_f2}})
    out = ks_drift(df, [2016], [2019]).set_index("feature")
    for name, a, b in (("f1", a_f1, b_f1), ("f2", a_f2, b_f2)):
        ref = ks_2samp(a, b)
        assert out.loc[name, "ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
        assert out.loc[name, "p_value"] == pytest.approx(ref.pvalue, rel=1e-9, abs=1e-12)


def test_ks_drift_matches_scipy_on_random_pooled_years():
    """years_a pools several years; result equals ks_2samp on the pooled rows."""
    df = random_frame([2014, 2015, 2016, 2017], n_rows=30, n_features=4, seed=3,
                      shift_per_year=1)
    out = ks_drift(df, [2014, 2015], [2017]).set_index("feature")
    a = df[df["year"].isin([2014, 2015])]
    b = df[df["year"] == 2017]
    for f in [f"f{j}" for j in range(4)]:
        ref = ks_2samp(a[f].to_numpy(), b[f].to_numpy())
        assert out.loc[f, "ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
        assert out.loc[f, "p_value"] == pytest.approx(ref.pvalue, rel=1e-9, abs=1e-12)


def test_constant_equal_feature_gives_zero_and_p_one_without_error():
    df = make_frame({
        2014: {"zero": [0] * 5, "seven": [7] * 5, "x": [0, 1, 2, 3, 4]},
        2015: {"zero": [0] * 5, "seven": [7] * 5, "x": [4, 5, 6, 7, 8]},
    })
    out = ks_drift(df, [2014], [2015]).set_index("feature")
    for f in ("zero", "seven"):
        assert out.loc[f, "ks_statistic"] == 0.0
        assert out.loc[f, "p_value"] == 1.0
    assert not out[["ks_statistic", "p_value"]].isna().any().any()


def test_constant_but_different_feature_is_tested_not_skipped():
    """Constant in both samples but with different values is full drift (statistic 1)."""
    df = make_frame({2014: {"c": [0] * 5, "x": [1, 2, 3, 4, 5]},
                     2015: {"c": [3] * 5, "x": [1, 2, 3, 4, 5]}})
    out = ks_drift(df, [2014], [2015]).set_index("feature")
    assert out.loc["c", "ks_statistic"] == pytest.approx(1.0)
    assert out.loc["c", "p_value"] < 1.0


def test_ks_drift_sorted_by_statistic_descending():
    df = random_frame([2014, 2018], n_rows=50, n_features=9, seed=1, shift_per_year=2)
    out = ks_drift(df, [2014], [2018])
    stats = out["ks_statistic"].to_numpy()
    assert np.all(stats[:-1] >= stats[1:])


def test_ks_drift_statistics_and_pvalues_in_unit_interval():
    df = random_frame([2014, 2015], n_rows=25, n_features=8, seed=7, shift_per_year=1)
    out = ks_drift(df, [2014], [2015])
    assert out["ks_statistic"].between(0, 1).all()
    assert out["p_value"].between(0, 1).all()


def test_metadata_never_tested_as_feature():
    df = random_frame([2014, 2015], n_features=3)
    out = ks_drift(df, [2014], [2015])
    assert not (set(out["feature"]) & META)
    assert set(out["feature"]) == {"f0", "f1", "f2"}


def test_apkname_never_tested_even_if_present():
    """Guard 5: apkname is metadata. If a frame still carries it, it is not a feature."""
    df = random_frame([2014, 2015], n_features=3)
    df.insert(0, "apkname", [f"com.app{i}.hash" for i in range(len(df))])
    out = ks_drift(df, [2014], [2015])
    assert "apkname" not in set(out["feature"])
    assert set(out["feature"]) == {"f0", "f1", "f2"}


def test_label_does_not_change_ks_result():
    """Flipping the labels must not change anything (label is not a feature)."""
    df = random_frame([2014, 2015], n_features=4, seed=11, shift_per_year=1)
    flipped = df.copy()
    flipped["label"] = 1 - flipped["label"]
    a = ks_drift(df, [2014], [2015]).set_index("feature").sort_index()
    b = ks_drift(flipped, [2014], [2015]).set_index("feature").sort_index()
    pd.testing.assert_frame_equal(a, b)


def test_ks_drift_does_not_modify_input():
    df = random_frame([2014, 2015], n_features=3)
    before = df.copy()
    ks_drift(df, [2014], [2015])
    pd.testing.assert_frame_equal(df, before)


# ---------------------------------------------------------------------------
# drift_matrix: synthetic
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def matrix_frame():
    return random_frame([2014, 2015, 2016, 2017], n_rows=40, n_features=6, seed=5,
                        shift_per_year=1)


@pytest.fixture(scope="module")
def matrices(matrix_frame):
    return drift_matrix(matrix_frame, [2014, 2015, 2016, 2017])


def test_drift_matrix_returns_two_year_by_year_frames(matrices):
    years = [2014, 2015, 2016, 2017]
    assert isinstance(matrices, tuple) and len(matrices) == 2
    for m in matrices:
        assert isinstance(m, pd.DataFrame)
        assert m.shape == (4, 4)
        assert [int(y) for y in m.index] == years
        assert [int(y) for y in m.columns] == years


def test_drift_matrix_symmetric_with_zero_diagonal(matrices):
    for m in matrices:
        arr = m.to_numpy(dtype=float)
        assert np.allclose(arr, arr.T)
        assert np.all(np.diag(arr) == 0.0)


def test_drift_matrix_values_in_unit_interval(matrices):
    for m in matrices:
        arr = m.to_numpy(dtype=float)
        assert np.all((arr >= 0) & (arr <= 1))


def test_drift_matrix_mean_ks_equals_mean_of_ks_drift(matrix_frame, matrices):
    mean_ks, share = matrices
    for a, b in ((2014, 2017), (2015, 2016)):
        ref = ks_drift(matrix_frame, [a], [b])
        assert mean_ks.loc[a, b] == pytest.approx(ref["ks_statistic"].mean(), abs=1e-12)
        assert share.loc[a, b] == pytest.approx((ref["p_value"] < 0.05).mean(), abs=1e-12)


def test_drift_matrix_alpha_changes_share():
    df = random_frame([2014, 2015, 2016], n_rows=40, n_features=6, seed=5, shift_per_year=1)
    _, s_strict = drift_matrix(df, [2014, 2015, 2016], alpha=1e-12)
    _, s_loose = drift_matrix(df, [2014, 2015, 2016], alpha=1.0)
    assert (s_strict.to_numpy() <= s_loose.to_numpy()).all()
    ref = ks_drift(df, [2014], [2016])
    assert s_loose.loc[2014, 2016] == pytest.approx((ref["p_value"] < 1.0).mean())


def test_drift_matrix_identical_years_give_zero():
    vals = {"a": [0, 1, 2, 3], "b": [5, 5, 1, 0]}
    df = make_frame({2014: vals, 2015: vals, 2016: vals})
    mean_ks, share = drift_matrix(df, [2014, 2015, 2016])
    assert (mean_ks.to_numpy() == 0).all()
    assert (share.to_numpy() == 0).all()


# ---------------------------------------------------------------------------
# top_drifting_features: synthetic
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def top_frame():
    return random_frame([2014, 2015, 2016, 2017, 2018], n_rows=30, n_features=8,
                        seed=9, shift_per_year=1)


def test_top_drifting_features_columns_and_at_most_n_per_year(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=3)
    assert list(out.columns) == TOP_COLUMNS
    assert set(out["compare_year"].astype(int)) == {2017, 2018}
    assert (out.groupby("compare_year").size() <= 3).all()
    # n larger than the number of features: all features, never more
    out_big = top_drifting_features(top_frame, [2014, 2015, 2016], [2017], n=50)
    assert len(out_big) == 8


def test_top_drifting_features_sorted_within_year(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=5)
    for _, grp in out.groupby("compare_year"):
        s = grp["ks_statistic"].to_numpy()
        assert np.all(s[:-1] >= s[1:])


def test_top_drifting_features_match_ks_drift_and_means(top_frame):
    ref_years = [2014, 2015, 2016]
    out = top_drifting_features(top_frame, ref_years, [2018], n=4)
    full = ks_drift(top_frame, ref_years, [2018])
    # the top-n statistics equal the n largest statistics from ks_drift
    assert np.allclose(sorted(out["ks_statistic"], reverse=True),
                       full["ks_statistic"].to_numpy()[:4])
    ref_rows = top_frame[top_frame["year"].isin(ref_years)]
    cmp_rows = top_frame[top_frame["year"] == 2018]
    full = full.set_index("feature")
    for _, row in out.iterrows():
        f = row["feature"]
        assert row["ks_statistic"] == pytest.approx(full.loc[f, "ks_statistic"])
        assert row["p_value"] == pytest.approx(full.loc[f, "p_value"])
        assert row["mean_reference"] == pytest.approx(ref_rows[f].mean())
        assert row["mean_compare"] == pytest.approx(cmp_rows[f].mean())


def test_top_drifting_features_ranks_shifted_feature_first():
    df = make_frame({
        2014: {"stable": [1, 2, 3, 4], "moved": [0, 0, 0, 0]},
        2015: {"stable": [1, 2, 3, 4], "moved": [0, 0, 0, 0]},
        2017: {"stable": [1, 2, 3, 4], "moved": [5, 5, 5, 5]},
    })
    out = top_drifting_features(df, [2014, 2015], [2017], n=1)
    assert len(out) == 1
    assert out.iloc[0]["feature"] == "moved"
    assert out.iloc[0]["ks_statistic"] == pytest.approx(1.0)


def test_top_drifting_features_excludes_metadata(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=20)
    assert not (set(out["feature"]) & META)


# ---------------------------------------------------------------------------
# Static checks: drift is for reporting only (guard 7, R14)
# ---------------------------------------------------------------------------
def _imports_drift(path: Path) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(a.name in ("src.drift", "drift") or a.name.endswith(".drift")
                   for a in node.names):
                return True
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod in ("src.drift", "drift") or mod.endswith(".drift"):
                return True
            if mod in ("src", "") and any(a.name == "drift" for a in node.names):
                return True
    return False


@pytest.mark.parametrize(
    "module", ["preprocessing.py", "models.py", "evaluation.py", "sustainable.py"]
)
def test_model_modules_do_not_import_drift(module):
    path = SRC_DIR / module
    if not path.exists():
        pytest.skip(f"src/{module} does not exist yet (later step)")
    assert not _imports_drift(path), f"src/{module} imports drift"


def test_only_main_imports_drift():
    importers = sorted(p.name for p in SRC_DIR.glob("*.py")
                       if p.name != "drift.py" and _imports_drift(p))
    assert importers in ([], ["main.py"]), f"drift imported by {importers}"


# ---------------------------------------------------------------------------
# Real data (skipped only if input_data/ is missing)
# ---------------------------------------------------------------------------
REAL_ROWS_PER_CLASS = 150  # small, deterministic subsample per (year, class) for speed


@pytest.fixture(scope="module")
def real_df():
    if not config.DATA_DIR.is_dir() or not any(config.DATA_DIR.glob("*.csv")):
        pytest.skip("input_data/ is missing; real-data drift tests need the 16 CSV files")
    from src.data_loading import load_dataset
    return load_dataset(config.DATA_DIR)


@pytest.fixture(scope="module")
def real_small(real_df):
    """First REAL_ROWS_PER_CLASS rows of each (year, label): deterministic, no shuffle."""
    return (real_df.groupby(["year", "label"], sort=False, group_keys=False)
            .head(REAL_ROWS_PER_CLASS).reset_index(drop=True))


@pytest.fixture(scope="module")
def real_feature_names(real_df):
    return [c for c in real_df.columns if c not in META]


@pytest.fixture(scope="module")
def real_pair(real_df):
    """Full-row KS for one pair of years (2019 vs 2021, 3,000 rows each)."""
    return ks_drift(real_df, [2019], [2021])


def test_real_pair_has_all_features_and_valid_range(real_pair, real_feature_names):
    assert len(real_feature_names) == config.N_FEATURES == 1848
    assert len(real_pair) == 1848
    assert set(real_pair["feature"]) == set(real_feature_names)
    assert not (set(real_pair["feature"]) & META)
    assert real_pair["ks_statistic"].between(0, 1).all()
    assert real_pair["p_value"].between(0, 1).all()
    s = real_pair["ks_statistic"].to_numpy()
    assert np.all(s[:-1] >= s[1:])


def test_real_pair_top_feature_matches_scipy(real_df, real_pair):
    f = real_pair.iloc[0]["feature"]
    ref = ks_2samp(real_df.loc[real_df["year"] == 2019, f].to_numpy(),
                   real_df.loc[real_df["year"] == 2021, f].to_numpy())
    assert real_pair.iloc[0]["ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
    assert real_pair.iloc[0]["p_value"] == pytest.approx(ref.pvalue, rel=1e-6, abs=1e-12)


@pytest.fixture(scope="module")
def real_matrices(real_small):
    return drift_matrix(real_small, list(config.ALL_YEARS))


def test_real_drift_matrix_8x8_symmetric_zero_diag(real_matrices):
    years = list(range(2014, 2022))
    for m in real_matrices:
        assert m.shape == (8, 8)
        assert [int(y) for y in m.index] == years
        assert [int(y) for y in m.columns] == years
        arr = m.to_numpy(dtype=float)
        assert np.allclose(arr, arr.T)
        assert np.all(np.diag(arr) == 0.0)
        assert np.all((arr >= 0) & (arr <= 1))


def test_real_top_features_train_vs_test(real_small, real_feature_names):
    out = top_drifting_features(real_small, list(config.TRAIN_YEARS),
                                list(config.TEST_YEARS), n=20)
    assert list(out.columns) == TOP_COLUMNS
    assert set(out["compare_year"].astype(int)) == set(config.TEST_YEARS)
    assert (out.groupby("compare_year").size() <= 20).all()
    assert set(out["feature"]) <= set(real_feature_names)
    assert not (set(out["feature"]) & META)
    assert out["ks_statistic"].between(0, 1).all()
    assert out["p_value"].between(0, 1).all()
