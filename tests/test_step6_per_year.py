"""Step 6 tests: test data prediction, broken down by year.

Expectations come from ASSIGNMENT.md Step 6 ("Test Each Classifier" and
"Analyze Performance on Drifted Data": compare classifiers on the subsets of
different years), AGENTS.md (split by year, train 2014-2016 / test each of
2017-2021 separately, accuracy primary, malware = 1 positive, metrics per test
year, no test-year data used to fit anything) and PLAN.md (Step 6 "Approach",
"How it will be tested" and "Step 6 additions").

Synthetic tests use tiny frames and run in seconds. Real-data tests read
results/step5_overall_metrics.csv and results/step6_*.csv (made by
``python -m src.main --skip-drift``) and are skipped when input_data/ has no
CSV files or those results are missing.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

import src.main as main_module
from src import config
from src.evaluation import accuracy_by_year_table, evaluate_per_year
from src.metrics import compute_metrics, confusion_counts

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
RESULTS_DIR = PROJECT_ROOT / "results"

METRICS = ["accuracy", "precision", "recall", "f1"]
CONFUSION = ["tn", "fp", "fn", "tp"]
PER_YEAR_COLUMNS = ["classifier", "year", "n_rows", *METRICS, *CONFUSION]
FEATURES = [f"Landroid/fake/Api{j};.call:()V" for j in range(4)]
TEST_YEARS = [2017, 2018, 2019, 2020, 2021]
EXPECTED_ROWS = {2017: 18000, 2018: 18000, 2019: 3000, 2020: 3000, 2021: 3000}


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_year_frame(year: int, n_rows: int, flip: bool, seed: int) -> pd.DataFrame:
    """A balanced year of count-like data with the metadata columns.

    Malware rows call API 0 often; with ``flip=True`` the signal is reversed
    (benign rows call it often), which simulates drift in a later year.
    """
    rng = np.random.default_rng(seed)
    y = np.array([0, 1] * (n_rows // 2))
    X = rng.poisson(1, size=(n_rows, len(FEATURES))).astype(np.int32)
    X[(y == 0) if flip else (y == 1), 0] += 10
    df = pd.DataFrame(X, columns=FEATURES)
    df[config.LABEL_COLUMN] = y
    df[config.YEAR_COLUMN] = year
    df[config.SOURCE_FILE_COLUMN] = [
        f"sampled_{year}_{'malware' if v else 'benign'}_api.csv" for v in y
    ]
    return df


def make_test_df(spec: dict[int, tuple[int, bool]]) -> pd.DataFrame:
    """Concatenate years given as ``{year: (n_rows, flip)}``."""
    parts = [
        make_year_frame(year, n, flip, seed=year) for year, (n, flip) in spec.items()
    ]
    return pd.concat(parts, ignore_index=True)


# Different sizes per year and a drifted (flipped) later year, so per-year
# scores really differ from each other and from the pooled score.
DEFAULT_SPEC = {2017: (40, False), 2018: (30, False), 2019: (20, True), 2020: (10, True)}


def fitted_models() -> dict[str, Pipeline]:
    """Two pipelines (scaler + model) fitted on a synthetic 'training year'."""
    train = make_year_frame(2015, 80, flip=False, seed=1)
    X, y = train[FEATURES].astype(np.float32), train[config.LABEL_COLUMN]
    models = {
        "logistic_regression": Pipeline(
            [("scaler", StandardScaler()), ("model", LogisticRegression())]
        ),
        "decision_tree": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", DecisionTreeClassifier(random_state=config.RANDOM_STATE)),
            ]
        ),
    }
    for pipe in models.values():
        pipe.fit(X, y)
    return models


def forbid_fitting(pipe: Pipeline) -> None:
    """Make every fit-like method on the pipeline and its steps raise."""

    def _boom(*args, **kwargs):
        raise AssertionError("per-year evaluation must not fit on test data")

    for obj in [pipe, *[step for _, step in pipe.steps]]:
        for method in ("fit", "fit_transform", "fit_predict", "partial_fit"):
            object.__setattr__(obj, method, _boom)


@pytest.fixture()
def models() -> dict[str, Pipeline]:
    return fitted_models()


@pytest.fixture()
def test_df() -> pd.DataFrame:
    return make_test_df(DEFAULT_SPEC)


# ---------------------------------------------------------------------------
# evaluate_per_year: shape, one entry per (classifier, year)
# ---------------------------------------------------------------------------
def test_one_row_per_classifier_per_year(models, test_df):
    out = evaluate_per_year(models, test_df)
    assert len(out) == len(models) * len(DEFAULT_SPEC)
    pairs = list(zip(out["classifier"], out["year"].astype(int)))
    assert len(set(pairs)) == len(pairs), "duplicate (classifier, year) rows"
    for name in models:
        years = sorted(out.loc[out["classifier"] == name, "year"].astype(int))
        assert years == sorted(DEFAULT_SPEC), f"{name}: years {years}"


def test_columns_are_the_planned_per_year_columns(models, test_df):
    out = evaluate_per_year(models, test_df)
    assert list(out.columns) == PER_YEAR_COLUMNS


def test_rows_ordered_by_model_then_year(models, test_df):
    # PLAN Step 6 additions: rows in models order, then by year ascending.
    out = evaluate_per_year(models, test_df)
    expected = [(name, y) for name in models for y in sorted(DEFAULT_SPEC)]
    got = list(zip(out["classifier"], out["year"].astype(int)))
    assert got == expected


def test_years_equal_the_years_in_test_df_even_if_unordered(models):
    # Rows shuffled so years are interleaved; output years still match the input.
    df = make_test_df(DEFAULT_SPEC).sample(frac=1.0, random_state=config.RANDOM_STATE)
    out = evaluate_per_year(models, df)
    assert set(out["year"].astype(int)) == set(DEFAULT_SPEC)


def test_n_rows_per_year_match_the_year_sizes(models, test_df):
    out = evaluate_per_year(models, test_df)
    for _, row in out.iterrows():
        assert int(row["n_rows"]) == DEFAULT_SPEC[int(row["year"])][0]
        assert sum(int(row[c]) for c in CONFUSION) == int(row["n_rows"])


# ---------------------------------------------------------------------------
# evaluate_per_year: values
# ---------------------------------------------------------------------------
def test_all_metric_values_are_between_0_and_1(models, test_df):
    out = evaluate_per_year(models, test_df)
    values = out[METRICS].to_numpy(dtype=float)
    assert np.isfinite(values).all()
    assert ((values >= 0.0) & (values <= 1.0)).all()


def test_each_row_equals_compute_metrics_on_that_year_alone(models, test_df):
    out = evaluate_per_year(models, test_df)
    for name, pipe in models.items():
        for year in DEFAULT_SPEC:
            rows = test_df[test_df[config.YEAR_COLUMN] == year]
            X = rows[FEATURES].astype(np.float32)
            y_true = rows[config.LABEL_COLUMN].to_numpy()
            y_pred = pipe.predict(X)
            want = {**compute_metrics(y_true, y_pred), **confusion_counts(y_true, y_pred)}
            got = out[(out["classifier"] == name) & (out["year"].astype(int) == year)]
            assert len(got) == 1
            got = got.iloc[0]
            for m in METRICS:
                assert float(got[m]) == pytest.approx(want[m]), (name, year, m)
            for c in CONFUSION:
                assert int(got[c]) == int(want[c]), (name, year, c)


def test_drifted_year_scores_lower_than_undrifted_year(models, test_df):
    # The flipped years simulate drift: accuracy there must drop clearly,
    # which shows the years are really scored separately.
    out = evaluate_per_year(models, test_df)
    lr = out[out["classifier"] == "logistic_regression"].set_index("year")["accuracy"]
    assert lr.loc[2017] > 0.8
    assert lr.loc[2019] < 0.5


def test_malware_is_the_positive_class_per_year(models):
    # Predicting every row as malware (1) on a balanced year gives
    # recall 1 and precision 0.5 when malware is the positive class.
    class AlwaysMalware:
        def predict(self, X):
            return np.ones(len(X), dtype=int)

    df = make_test_df({2017: (20, False)})
    out = evaluate_per_year({"always_malware": AlwaysMalware()}, df)
    row = out.iloc[0]
    assert float(row["recall"]) == pytest.approx(1.0)
    assert float(row["precision"]) == pytest.approx(0.5)
    assert int(row["tp"]) == 10 and int(row["fp"]) == 10
    assert int(row["tn"]) == 0 and int(row["fn"]) == 0


def test_metadata_columns_are_not_passed_as_features(models, test_df):
    seen: list[list[str]] = []

    class Spy:
        def predict(self, X):
            seen.append(list(X.columns))
            return np.zeros(len(X), dtype=int)

    evaluate_per_year({"spy": Spy()}, test_df)
    assert seen, "predict was never called"
    for cols in seen:
        assert cols == FEATURES
        assert not set(cols) & {*config.META_COLUMNS, config.ID_COLUMN}


def test_predict_called_once_per_year_with_that_years_rows_only(test_df):
    calls: list[int] = []

    class Spy:
        def predict(self, X):
            calls.append(len(X))
            return np.zeros(len(X), dtype=int)

    evaluate_per_year({"spy": Spy()}, test_df)
    assert sorted(calls) == sorted(n for n, _ in DEFAULT_SPEC.values())


# ---------------------------------------------------------------------------
# No fitting on test years
# ---------------------------------------------------------------------------
def test_evaluate_per_year_does_not_fit(models, test_df):
    expected = evaluate_per_year(models, test_df)
    for pipe in models.values():
        forbid_fitting(pipe)
    out = evaluate_per_year(models, test_df)
    pd.testing.assert_frame_equal(out.reset_index(drop=True), expected.reset_index(drop=True))


def test_scaler_state_unchanged_after_evaluation(models, test_df):
    before = {n: p.named_steps["scaler"].mean_.copy() for n, p in models.items()}
    evaluate_per_year(models, test_df)
    for n, p in models.items():
        np.testing.assert_array_equal(p.named_steps["scaler"].mean_, before[n])


def test_frame_with_a_training_year_gets_a_row_for_it(models):
    # evaluate_per_year itself scores whatever years it is given (PLAN),
    # so main must pass only test years (checked below).
    df = make_test_df({2016: (10, False), 2017: (10, False)})
    out = evaluate_per_year(models, df)
    assert set(out["year"].astype(int)) == {2016, 2017}


def test_run_per_year_evaluation_rejects_training_years(models, tmp_path):
    df = make_test_df({2016: (10, False), 2017: (10, False)})
    with pytest.raises(ValueError):
        main_module.run_per_year_evaluation(models, df, tmp_path)


def test_run_per_year_evaluation_writes_outputs_for_test_years(models, tmp_path):
    df = make_test_df({y: (10, y >= 2019) for y in TEST_YEARS})
    out = main_module.run_per_year_evaluation(models, df, tmp_path)
    assert sorted(set(out["year"].astype(int))) == TEST_YEARS
    assert len(out) == len(models) * len(TEST_YEARS)
    long = pd.read_csv(tmp_path / "step6_per_year_metrics.csv")
    assert list(long.columns) == PER_YEAR_COLUMNS
    wide = pd.read_csv(tmp_path / "step6_accuracy_by_year.csv")
    assert list(wide.columns) == ["year", *models]
    assert list(wide["year"]) == TEST_YEARS
    assert (tmp_path / "step6_accuracy_by_year.png").is_file()


def test_run_per_year_evaluation_checks_against_step5_overall(models, tmp_path):
    df = make_test_df({y: (10, y >= 2019) for y in TEST_YEARS})
    per_year = evaluate_per_year(models, df)
    # A consistent pooled table built from the per-year rows passes.
    rows = []
    for name, grp in per_year.groupby("classifier", sort=False):
        n = int(grp["n_rows"].sum())
        counts = {c: int(grp[c].sum()) for c in CONFUSION}
        rows.append({"classifier": name, "n_rows": n,
                     "accuracy": (counts["tn"] + counts["tp"]) / n,
                     "precision": 0.0, "recall": 0.0, "f1": 0.0, **counts})
    overall = pd.DataFrame(rows)
    main_module.run_per_year_evaluation(models, df, tmp_path, overall=overall)
    # A pooled table with a different row count must be rejected.
    bad = overall.copy()
    bad.loc[0, "n_rows"] += 1
    with pytest.raises(ValueError):
        main_module.run_per_year_evaluation(models, df, tmp_path / "bad", overall=bad)


def test_main_scores_exactly_the_test_years():
    assert tuple(config.TEST_YEARS) == tuple(TEST_YEARS)
    assert not set(config.TRAIN_YEARS) & set(config.TEST_YEARS)


# ---------------------------------------------------------------------------
# Input checks
# ---------------------------------------------------------------------------
def test_evaluate_per_year_rejects_bad_input(models, test_df):
    with pytest.raises(ValueError):
        evaluate_per_year({}, test_df)
    with pytest.raises(ValueError):
        evaluate_per_year(models, test_df.iloc[0:0])
    with pytest.raises(ValueError):
        evaluate_per_year(models, test_df.drop(columns=[config.YEAR_COLUMN]))


# ---------------------------------------------------------------------------
# accuracy_by_year_table
# ---------------------------------------------------------------------------
def test_accuracy_by_year_table_shape_and_values(models, test_df):
    per_year = evaluate_per_year(models, test_df)
    table = accuracy_by_year_table(per_year)
    assert table.shape == (len(DEFAULT_SPEC), len(models))
    assert list(table.index.astype(int)) == sorted(DEFAULT_SPEC)
    assert list(table.columns) == list(models)
    for _, row in per_year.iterrows():
        assert table.loc[row["year"], row["classifier"]] == pytest.approx(row["accuracy"])
    values = table.to_numpy(dtype=float)
    assert ((values >= 0) & (values <= 1)).all()


def test_accuracy_by_year_table_rejects_duplicates_and_missing_columns(models, test_df):
    per_year = evaluate_per_year(models, test_df)
    with pytest.raises(ValueError):
        accuracy_by_year_table(pd.concat([per_year, per_year.iloc[[0]]]))
    with pytest.raises(ValueError):
        accuracy_by_year_table(per_year.drop(columns=["accuracy"]))


# ---------------------------------------------------------------------------
# Real data (skipped when input_data/ has no CSVs or results are missing)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def real_data_dir() -> Path:
    if not REAL_DATA_DIR.is_dir() or not any(REAL_DATA_DIR.glob("*.csv")):
        pytest.skip("input_data/ has no CSV files")
    return REAL_DATA_DIR


def read_result(name: str) -> pd.DataFrame:
    path = RESULTS_DIR / name
    if not path.is_file():
        pytest.skip(f"{name} missing; run python -m src.main --skip-drift")
    return pd.read_csv(path)


def test_real_per_year_one_entry_per_test_year_per_classifier(real_data_dir):
    per_year = read_result("step6_per_year_metrics.csv")
    assert list(per_year.columns) == PER_YEAR_COLUMNS
    classifiers = list(dict.fromkeys(per_year["classifier"]))
    assert len(classifiers) >= 2, "assignment needs at least two classifiers"
    assert len(per_year) == len(classifiers) * len(TEST_YEARS)
    for name in classifiers:
        sub = per_year[per_year["classifier"] == name]
        assert sorted(sub["year"].astype(int)) == TEST_YEARS
        for _, row in sub.iterrows():
            assert int(row["n_rows"]) == EXPECTED_ROWS[int(row["year"])]


def test_real_per_year_metrics_in_unit_interval(real_data_dir):
    per_year = read_result("step6_per_year_metrics.csv")
    values = per_year[METRICS].to_numpy(dtype=float)
    assert np.isfinite(values).all()
    assert ((values >= 0.0) & (values <= 1.0)).all()
    for _, row in per_year.iterrows():
        assert sum(int(row[c]) for c in CONFUSION) == int(row["n_rows"])
        assert row["accuracy"] == pytest.approx((row["tn"] + row["tp"]) / row["n_rows"])


def test_real_per_year_adds_up_to_step5_overall(real_data_dir):
    per_year = read_result("step6_per_year_metrics.csv")
    overall = read_result("step5_overall_metrics.csv")
    assert set(per_year["classifier"]) == set(overall["classifier"])
    for _, pooled in overall.iterrows():
        sub = per_year[per_year["classifier"] == pooled["classifier"]]
        assert int(sub["n_rows"].sum()) == int(pooled["n_rows"]) == 45000
        for c in CONFUSION:
            assert int(sub[c].sum()) == int(pooled[c])
        weighted = (sub["accuracy"] * sub["n_rows"]).sum() / sub["n_rows"].sum()
        assert weighted == pytest.approx(float(pooled["accuracy"]), abs=1e-9)


def test_real_accuracy_by_year_table_matches_long_table(real_data_dir):
    per_year = read_result("step6_per_year_metrics.csv")
    wide = read_result("step6_accuracy_by_year.csv")
    assert list(wide["year"].astype(int)) == TEST_YEARS
    classifiers = list(dict.fromkeys(per_year["classifier"]))
    assert list(wide.columns) == ["year", *classifiers]
    wide = wide.set_index("year")
    for _, row in per_year.iterrows():
        assert wide.loc[int(row["year"]), row["classifier"]] == pytest.approx(row["accuracy"])
