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


# ===========================================================================
# Re-test after the Step 2 fixes (review R1-R5), 2026-10-28
# Expectations: PLAN.md "Step 2 additions" and the lead's accepted comments.
# ===========================================================================
import inspect  # noqa: E402

import src.drift as drift_module  # noqa: E402
# Imported under an alias so pytest does not collect it as a test (its name starts with 'test').
from src.drift import drift_pairs, pairs_to_matrix  # noqa: E402
from src.drift import tested_feature_mask as feature_mask  # noqa: E402

PAIR_COLUMNS = ["year_a", "year_b", "n_rows_a", "n_rows_b", "n_features_tested",
                "mean_ks_all", "mean_ks_tested", "share_p_below_alpha"]


def blocked_frame(per_year_counts: dict[int, tuple[int, int]], seed: int = 0) -> pd.DataFrame:
    """Step-1-shaped frame where each year is a benign block followed by a malware block.

    Features:
    - is_mal: equals the label, so its mean over a subsample is the malware share;
    - row_id: a unique id per row, so different subsamples have different means;
    - noise: random counts.
    Because the classes come in blocks (like the real files), taking the first rows
    of a year would give only benign rows; a class-stratified subsample must not.
    """
    rng = np.random.default_rng(seed)
    parts, start = [], 0
    for year, (n_ben, n_mal) in per_year_counts.items():
        n = n_ben + n_mal
        labels = np.array([0] * n_ben + [1] * n_mal, dtype=np.int8)
        part = pd.DataFrame({
            "is_mal": labels.astype(np.int32),
            "row_id": np.arange(start, start + n, dtype=np.int32),
            "noise": rng.poisson(3, size=n).astype(np.int32),
        })
        part["label"] = labels
        part["year"] = year
        part["source_file"] = [f"sampled_{year}_{'malware' if v else 'benign'}_api.csv"
                               for v in labels]
        parts.append(part)
        start += n
    return pd.concat(parts, ignore_index=True)


# ---------------------------------------------------------------------------
# R1: max_rows_per_year = class-stratified, seeded, reproducible subsample
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def blocked():
    return blocked_frame({2014: (60, 60), 2015: (50, 50), 2016: (40, 40), 2017: (30, 30)})


def test_r1_signatures_have_max_rows_per_year_default_none():
    for fn in (ks_drift, drift_matrix, top_drifting_features):
        p = inspect.signature(fn).parameters
        assert "max_rows_per_year" in p, fn.__name__
        assert p["max_rows_per_year"].default is None, fn.__name__


def test_r1_subsample_size_per_year(blocked):
    pairs = drift_pairs(blocked, [2014, 2015, 2016], max_rows_per_year=20)
    assert (pairs["n_rows_a"] == 20).all()
    assert (pairs["n_rows_b"] == 20).all()
    # without subsample: all rows of each year
    full = drift_pairs(blocked, [2014, 2015]).iloc[0]
    assert (full["n_rows_a"], full["n_rows_b"]) == (120, 100)


def test_r1_subsample_odd_max_gives_floor_half_per_class(blocked):
    row = drift_pairs(blocked, [2014, 2015], max_rows_per_year=21).iloc[0]
    assert row["n_rows_a"] == 20 and row["n_rows_b"] == 20


def test_r1_subsample_larger_than_year_keeps_all_rows(blocked):
    row = drift_pairs(blocked, [2016, 2017], max_rows_per_year=1000).iloc[0]
    assert (row["n_rows_a"], row["n_rows_b"]) == (80, 60)


def test_r1_subsample_is_class_balanced(blocked):
    """mean(is_mal) over the subsample = malware share; must be exactly 0.5."""
    out = top_drifting_features(blocked, [2014], [2015, 2016, 2017], n=10,
                                max_rows_per_year=10)
    assert set(out["feature"]) == {"is_mal", "row_id", "noise"}
    rows = out[out["feature"] == "is_mal"]
    assert len(rows) == 3
    assert np.allclose(rows["mean_reference"], 0.5)
    assert np.allclose(rows["mean_compare"], 0.5)
    # is_mal has the same 50/50 distribution in every balanced subsample: no drift
    assert np.allclose(rows["ks_statistic"], 0.0)


def test_r1_subsample_balanced_with_pooled_reference_years(blocked):
    out = top_drifting_features(blocked, [2014, 2015], [2017], n=10, max_rows_per_year=8)
    row = out[out["feature"] == "is_mal"].iloc[0]
    assert row["mean_reference"] == pytest.approx(0.5)
    assert row["mean_compare"] == pytest.approx(0.5)


def test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class():
    df = blocked_frame({2014: (40, 3), 2015: (40, 40)})
    row = drift_pairs(df, [2014, 2015], max_rows_per_year=20).iloc[0]
    # 2014: 10 benign + all 3 malware = 13 rows; 2015: 10 + 10
    assert row["n_rows_a"] == 13
    assert row["n_rows_b"] == 20


def test_r1_subsample_is_reproducible(blocked):
    kw = dict(max_rows_per_year=10)
    pd.testing.assert_frame_equal(ks_drift(blocked, [2014], [2017], **kw),
                                  ks_drift(blocked, [2014], [2017], **kw))
    m1 = drift_matrix(blocked, [2014, 2015, 2016, 2017], **kw)
    m2 = drift_matrix(blocked, [2014, 2015, 2016, 2017], **kw)
    for x, y in zip(m1, m2):
        pd.testing.assert_frame_equal(x, y)
    t1 = top_drifting_features(blocked, [2014, 2015], [2016, 2017], n=3, **kw)
    t2 = top_drifting_features(blocked, [2014, 2015], [2016, 2017], n=3, **kw)
    pd.testing.assert_frame_equal(t1, t2)


def test_r1_subsample_is_a_real_subset_not_the_first_rows(blocked):
    """In the blocked layout the first 10 rows of 2014 are all benign (ids 0-9);
    the stratified subsample is a subset of the year's rows, not its head."""
    out = top_drifting_features(blocked, [2014], [2015], n=10, max_rows_per_year=10)
    rid = out[out["feature"] == "row_id"].iloc[0]
    y2014 = blocked.loc[blocked["year"] == 2014, "row_id"]
    assert y2014.min() <= rid["mean_reference"] <= y2014.max()
    assert rid["mean_reference"] != pytest.approx(y2014.head(10).mean())


def test_r1_year_subsample_independent_of_other_requested_years(blocked):
    """The 2014-vs-2015 cell does not change when 2016 is also requested."""
    p2 = drift_pairs(blocked, [2014, 2015], max_rows_per_year=10)
    p3 = drift_pairs(blocked, [2014, 2015, 2016], max_rows_per_year=10)
    r2 = p2[(p2["year_a"] == 2014) & (p2["year_b"] == 2015)].reset_index(drop=True)
    r3 = p3[(p3["year_a"] == 2014) & (p3["year_b"] == 2015)].reset_index(drop=True)
    pd.testing.assert_frame_equal(r2, r3)


def test_r1_none_equals_no_subsample(blocked):
    pd.testing.assert_frame_equal(ks_drift(blocked, [2014], [2015]),
                                  ks_drift(blocked, [2014], [2015], max_rows_per_year=None))


# ---------------------------------------------------------------------------
# R2: per-pair summary with features tested and mean KS (all vs tested)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def r2_frame():
    # zero_a / zero_b / seven: constant and equal everywhere (not tested).
    # c: constant within a year but different between 2014 and 2015 (tested).
    return make_frame({
        2014: {"zero_a": [0] * 6, "zero_b": [0] * 6, "seven": [7] * 6,
               "x": [0, 1, 2, 3, 4, 5], "y": [1, 1, 2, 2, 3, 3], "c": [0] * 6},
        2015: {"zero_a": [0] * 6, "zero_b": [0] * 6, "seven": [7] * 6,
               "x": [3, 4, 5, 6, 7, 8], "y": [1, 2, 2, 3, 3, 4], "c": [2] * 6},
        2016: {"zero_a": [0] * 6, "zero_b": [0] * 6, "seven": [7] * 6,
               "x": [0, 1, 2, 3, 4, 5], "y": [1, 1, 2, 2, 3, 3], "c": [0] * 6},
    })


def test_r2_drift_pairs_columns_and_one_row_per_pair(r2_frame):
    pairs = drift_pairs(r2_frame, [2014, 2015, 2016])
    assert list(pairs.columns) == PAIR_COLUMNS
    assert len(pairs) == 3
    got = {tuple(sorted((int(a), int(b)))) for a, b in zip(pairs["year_a"], pairs["year_b"])}
    assert got == {(2014, 2015), (2014, 2016), (2015, 2016)}


def test_r2_features_tested_and_means_match_hand_calculation(r2_frame):
    pairs = drift_pairs(r2_frame, [2014, 2015, 2016])
    row = pairs[(pairs["year_a"] == 2014) & (pairs["year_b"] == 2015)].iloc[0]
    full = ks_drift(r2_frame, [2014], [2015])
    ks = full.set_index("feature")["ks_statistic"]
    tested = ["x", "y", "c"]
    assert row["n_features_tested"] == 3
    assert row["mean_ks_all"] == pytest.approx(ks.mean())
    assert row["mean_ks_all"] == pytest.approx(ks[tested].sum() / 6)
    assert row["mean_ks_tested"] == pytest.approx(ks[tested].mean())
    assert row["mean_ks_tested"] > row["mean_ks_all"]
    assert row["n_rows_a"] == 6 and row["n_rows_b"] == 6
    assert row["share_p_below_alpha"] == pytest.approx((full["p_value"] < 0.05).mean())


def test_r2_identical_years_give_zero_mean_ks(r2_frame):
    row = drift_pairs(r2_frame, [2014, 2016]).iloc[0]
    mask = feature_mask(r2_frame, [2014], [2016])
    assert row["n_features_tested"] == int(mask.sum())
    assert row["mean_ks_all"] == 0.0
    assert row["mean_ks_tested"] == 0.0 or np.isnan(row["mean_ks_tested"])


def test_r2_feature_mask(r2_frame):
    mask = feature_mask(r2_frame, [2014], [2015])
    assert isinstance(mask, pd.Series)
    assert list(mask.index) == ["zero_a", "zero_b", "seven", "x", "y", "c"]
    assert {k: bool(v) for k, v in mask.items()} == {
        "zero_a": False, "zero_b": False, "seven": False, "x": True, "y": True, "c": True}


def test_r2_pairs_to_matrix_consistent_with_drift_matrix(matrix_frame):
    years = [2014, 2015, 2016, 2017]
    pairs = drift_pairs(matrix_frame, years)
    mean_ks, share = drift_matrix(matrix_frame, years)
    pd.testing.assert_frame_equal(pairs_to_matrix(pairs, years, "mean_ks_all"), mean_ks,
                                  check_names=False, check_dtype=False)
    pd.testing.assert_frame_equal(pairs_to_matrix(pairs, years, "share_p_below_alpha"),
                                  share, check_names=False, check_dtype=False)
    tested = pairs_to_matrix(pairs, years, "mean_ks_tested").to_numpy(dtype=float)
    assert np.allclose(tested, tested.T)
    assert np.all(np.diag(tested) == 0.0)
    assert np.all(tested + 1e-12 >= mean_ks.to_numpy(dtype=float))


# ---------------------------------------------------------------------------
# R3: optional `method` passed through to ks_2samp (default "auto")
# ---------------------------------------------------------------------------
R3_A = [0, 1, 1, 2, 3, 5, 8, 0, 2, 4]
R3_B = [2, 3, 3, 4, 6, 7, 9, 1, 5, 5]


def test_r3_signatures_have_method_default_auto():
    for fn in (ks_drift, drift_matrix, top_drifting_features):
        p = inspect.signature(fn).parameters
        assert "method" in p, fn.__name__
        assert p["method"].default == "auto", fn.__name__


@pytest.mark.parametrize("method", ["auto", "exact", "asymp"])
def test_r3_ks_drift_matches_scipy_for_each_method(method):
    df = make_frame({2014: {"f": R3_A}, 2015: {"f": R3_B}})
    out = ks_drift(df, [2014], [2015], method=method).set_index("feature")
    ref = ks_2samp(R3_A, R3_B, method=method)
    assert out.loc["f", "ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
    assert out.loc["f", "p_value"] == pytest.approx(ref.pvalue, rel=1e-9, abs=1e-12)


def test_r3_exact_and_asymp_give_different_pvalues():
    """Sanity check that the argument really changes the result."""
    df = make_frame({2014: {"f": R3_A}, 2015: {"f": R3_B}})
    pe = ks_drift(df, [2014], [2015], method="exact")["p_value"].iloc[0]
    pa = ks_drift(df, [2014], [2015], method="asymp")["p_value"].iloc[0]
    assert pe != pytest.approx(pa, rel=1e-6)


def _method_spy(monkeypatch):
    seen = []
    real = drift_module.ks_2samp

    def spy(*args, **kwargs):
        seen.append(kwargs.get("method", args[4] if len(args) > 4 else "auto"))
        return real(*args, **kwargs)

    monkeypatch.setattr(drift_module, "ks_2samp", spy)
    return seen


@pytest.mark.parametrize("method", ["auto", "exact", "asymp"])
def test_r3_method_passed_through_by_all_three_functions(monkeypatch, method):
    seen = _method_spy(monkeypatch)
    df = random_frame([2014, 2015, 2016], n_rows=12, n_features=3, seed=2, shift_per_year=1)
    ks_drift(df, [2014], [2015], method=method)
    drift_matrix(df, [2014, 2015, 2016], method=method)
    top_drifting_features(df, [2014], [2015, 2016], n=2, method=method)
    assert seen, "ks_2samp was never called"
    assert set(seen) == {method}


def test_r3_default_method_is_auto(monkeypatch):
    seen = _method_spy(monkeypatch)
    df = random_frame([2014, 2015], n_rows=12, n_features=3, seed=4, shift_per_year=1)
    ks_drift(df, [2014], [2015])
    drift_matrix(df, [2014, 2015])
    top_drifting_features(df, [2014], [2015], n=2)
    assert seen and set(seen) == {"auto"}


# ---------------------------------------------------------------------------
# R4: input checks
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def r4_frame():
    return random_frame([2014, 2015, 2016, 2017], n_rows=10, n_features=3, seed=6)


DUPLICATE_YEAR_CALLS = {
    "ks_drift_years_a": lambda df: ks_drift(df, [2014, 2014], [2015]),
    "ks_drift_years_b": lambda df: ks_drift(df, [2014], [2015, 2015]),
    "drift_matrix_years": lambda df: drift_matrix(df, [2014, 2015, 2014]),
    "top_reference_years": lambda df: top_drifting_features(df, [2014, 2014], [2017]),
    "top_compare_years": lambda df: top_drifting_features(df, [2014], [2017, 2017]),
}


@pytest.mark.parametrize("case", list(DUPLICATE_YEAR_CALLS))
def test_r4_duplicate_years_raise(r4_frame, case):
    with pytest.raises(ValueError):
        DUPLICATE_YEAR_CALLS[case](r4_frame)


def test_r4_overlapping_reference_and_compare_years_raise(r4_frame):
    with pytest.raises(ValueError):
        top_drifting_features(r4_frame, [2014, 2015], [2015, 2016])
    with pytest.raises(ValueError):
        top_drifting_features(r4_frame, [2014], [2014])


def test_r4_empty_feature_list_raises():
    df = random_frame([2014, 2015], n_rows=6, n_features=1)
    meta_only = df[["label", "year", "source_file"]]
    with pytest.raises(ValueError):
        ks_drift(meta_only, [2014], [2015])
    with pytest.raises(ValueError):
        drift_matrix(meta_only, [2014, 2015])
    with pytest.raises(ValueError):
        top_drifting_features(meta_only, [2014], [2015])


@pytest.mark.parametrize("alpha", [0.0, -0.05, 1.0000001, 1.5, 2])
def test_r4_alpha_outside_unit_interval_raises(r4_frame, alpha):
    with pytest.raises(ValueError):
        drift_matrix(r4_frame, [2014, 2015], alpha=alpha)


@pytest.mark.parametrize("alpha", [1e-12, 0.05, 1.0])
def test_r4_alpha_inside_unit_interval_ok(r4_frame, alpha):
    mean_ks, share = drift_matrix(r4_frame, [2014, 2015], alpha=alpha)
    assert mean_ks.shape == share.shape == (2, 2)


# ---------------------------------------------------------------------------
# R5: metadata / apkname among the tested features -> ValueError
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("leaked", ["label", "year", "source_file", "apkname"])
def test_r5_leaked_metadata_column_raises(monkeypatch, leaked):
    """Simulate an upstream bug: the feature list that drift.py receives contains a
    metadata column. The explicit guard in drift.py must raise ValueError."""
    df = random_frame([2014, 2015, 2016], n_rows=8, n_features=3, seed=8)
    if leaked == "apkname":
        df.insert(0, "apkname", [f"app{i}" for i in range(len(df))])
    monkeypatch.setattr(drift_module, "get_feature_columns",
                        lambda frame: ["f0", "f1", "f2", leaked])
    with pytest.raises(ValueError):
        ks_drift(df, [2014], [2015])
    with pytest.raises(ValueError):
        drift_matrix(df, [2014, 2015])
    with pytest.raises(ValueError):
        top_drifting_features(df, [2014], [2015, 2016])


def test_r5_apkname_never_tested_in_any_function():
    df = random_frame([2014, 2015, 2016], n_rows=8, n_features=3, seed=8)
    df.insert(0, "apkname", [f"com.app{i}.hash" for i in range(len(df))])
    # Either the column is ignored or the call is refused; it is never in the output.
    for call in (lambda: ks_drift(df, [2014], [2015]),
                 lambda: top_drifting_features(df, [2014], [2015, 2016], n=10),
                 lambda: feature_mask(df, [2014], [2015]).index.to_frame(
                     name="feature")):
        try:
            out = call()
        except ValueError:
            continue
        assert "apkname" not in set(out["feature"])


# ---------------------------------------------------------------------------
# R1/R2 on real data (skipped only if input_data/ is missing)
# ---------------------------------------------------------------------------
def test_r1_real_subsample_equal_size_and_reproducible(real_df):
    pairs = drift_pairs(real_df, [2014, 2019], max_rows_per_year=3000, method="asymp")
    row = pairs.iloc[0]
    assert row["n_rows_a"] == 3000 and row["n_rows_b"] == 3000
    assert 0 < row["n_features_tested"] <= 1848
    assert 0 <= row["mean_ks_all"] <= row["mean_ks_tested"] <= 1
    again = drift_pairs(real_df, [2014, 2019], max_rows_per_year=3000, method="asymp")
    pd.testing.assert_frame_equal(pairs, again)
