"""Step 7 tests: sustainable ML approach (periodic retraining, incremental learning).

Expectations come from ASSIGNMENT.md Step 7 ("Periodic Retraining" and
"Adaptive Algorithms": incremental training), AGENTS.md ("a model evaluated on
year Y may only have been trained on years before Y"; fit scalers on training
years only) and PLAN.md (Step 7 "Approach", "How it will be tested", leakage
guard 8 and "Step 7 decisions").

The three core properties tested here:
1. No model is ever trained (fit, scaler fit or partial_fit) on a year at or
   after the year it is evaluated on.
2. The updated models really use the newer data (retraining / partial_fit).
3. The static (never-updated) baseline is never updated.

Synthetic tests use tiny frames and run in seconds. Spies wrap the real
``Pipeline.fit``/``predict``, ``StandardScaler.partial_fit``/``transform`` and
``SGDClassifier.partial_fit``/``predict`` and record which years of rows went
in. Each synthetic year has a "marker" feature equal to the year (readable in
unscaled X) and a distinct number of rows (readable in scaled X).

Real-data tests read results/step6_* and results/step7_* CSVs (made by
``python -m src.main --skip-drift``) and are skipped when input_data/ has no
CSV files or those results are missing.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src import config
from src.sustainable import (
    accuracy_gain_vs_static,
    assert_trained_before,
    compare_approaches,
    incremental_learning,
    periodic_retraining,
    static_evaluation,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
RESULTS_DIR = PROJECT_ROOT / "results"

RESULT_COLUMNS = [
    "approach", "classifier", "eval_year", "train_years",
    "n_train_rows", "n_eval_rows", "accuracy", "precision", "recall", "f1",
]
MARKER = "Landroid/fake/Marker;.year:()V"
SIGNAL = "Landroid/fake/Signal;.call:()V"
NOISE = [f"Landroid/fake/Noise{j};.call:()V" for j in range(2)]
FEATURES = [MARKER, SIGNAL, *NOISE]

# A distinct (even) row count per year, so a year can be recognised from the
# number of rows even after scaling.
ROWS_PER_YEAR = {2014: 40, 2015: 44, 2016: 48, 2017: 52, 2018: 56, 2019: 60}
YEAR_BY_ROWS = {n: y for y, n in ROWS_PER_YEAR.items()}

TRAIN_YEARS = [2014, 2015, 2016]
EVAL_YEARS = [2017, 2018, 2019]
REAL_TEST_YEARS = [2017, 2018, 2019, 2020, 2021]


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_year_frame(year: int, n_rows: int, seed: int, flip_labels: bool = False) -> pd.DataFrame:
    """A balanced year: malware rows call SIGNAL often; MARKER equals the year.

    ``flip_labels=True`` swaps the labels (simulated concept drift), so a
    model trained on that year learns the opposite rule.
    """
    rng = np.random.default_rng(seed)
    y = np.array([0, 1] * (n_rows // 2))
    df = pd.DataFrame(
        {
            MARKER: np.full(n_rows, year, dtype=np.int32),
            SIGNAL: (rng.poisson(1, n_rows) + 6 * y).astype(np.int32),
            NOISE[0]: rng.poisson(2, n_rows).astype(np.int32),
            NOISE[1]: rng.poisson(3, n_rows).astype(np.int32),
        }
    )
    label = 1 - y if flip_labels else y
    df[config.LABEL_COLUMN] = label.astype(np.int8)
    df[config.YEAR_COLUMN] = year
    df[config.SOURCE_FILE_COLUMN] = [
        f"sampled_{year}_{'malware' if v else 'benign'}_api.csv" for v in label
    ]
    return df


def make_df(years=tuple(ROWS_PER_YEAR), flipped: tuple[int, ...] = ()) -> pd.DataFrame:
    """Concatenate synthetic years; years in ``flipped`` have swapped labels."""
    parts = [
        make_year_frame(y, ROWS_PER_YEAR[y], seed=y, flip_labels=y in flipped)
        for y in years
    ]
    return pd.concat(parts, ignore_index=True)


def classifiers() -> dict:
    return {
        "logistic_regression": LogisticRegression(max_iter=500, random_state=config.RANDOM_STATE),
        "decision_tree": DecisionTreeClassifier(random_state=config.RANDOM_STATE),
    }


def years_in(X) -> set[int]:
    """Years of the rows in an *unscaled* X (read from the MARKER column)."""
    if isinstance(X, pd.DataFrame):
        col = X[MARKER].to_numpy()
    else:
        col = np.asarray(X)[:, FEATURES.index(MARKER)]
    return {int(round(v)) for v in np.unique(col)}


def parse_years(text: str) -> list[int]:
    """Parse a ``train_years`` string such as "2014-2016" or "2014,2016"."""
    years: list[int] = []
    for part in str(text).replace(" ", "").split(","):
        if "-" in part:
            a, b = part.split("-")
            years.extend(range(int(a), int(b) + 1))
        else:
            years.append(int(part))
    return years


@pytest.fixture
def pipeline_spy(monkeypatch):
    """Record Pipeline.fit / predict calls: (event, pipeline, years, extra)."""
    events: list[tuple] = []
    orig_fit, orig_predict = Pipeline.fit, Pipeline.predict

    def spy_fit(self, X, y=None, **kw):
        events.append(("fit", self, years_in(X), None))
        return orig_fit(self, X, y, **kw)

    def spy_predict(self, X, **kw):
        scaler = self.steps[0][1]
        mean = np.array(getattr(scaler, "mean_", None), dtype=float, copy=True)
        events.append(("predict", self, years_in(X), mean))
        return orig_predict(self, X, **kw)

    monkeypatch.setattr(Pipeline, "fit", spy_fit)
    monkeypatch.setattr(Pipeline, "predict", spy_predict)
    return events


class EventLog(list):
    """A list of spy events plus the scaler ``mean_`` seen at each transform."""

    def __init__(self):
        super().__init__()
        self.transform_means: dict[int, np.ndarray] = {}


@pytest.fixture
def incremental_spy(monkeypatch):
    """Record scaler/SGD calls: (event, object, years).

    ``StandardScaler.fit`` calls ``partial_fit`` internally, so the
    ``scaler_partial_fit`` events also catch any full refit of the scaler.
    For each ``scaler_transform`` event, the scaler's ``mean_`` at that moment
    is stored in ``events.transform_means[event_index]``.
    """
    events = EventLog()
    o_s_pf, o_s_tr = StandardScaler.partial_fit, StandardScaler.transform
    o_m_pf, o_m_pr = SGDClassifier.partial_fit, SGDClassifier.predict

    def s_pf(self, X, y=None, **kw):
        events.append(("scaler_partial_fit", self, years_in(X)))
        return o_s_pf(self, X, y, **kw)

    def s_tr(self, X, *a, **kw):
        events.transform_means[len(events)] = np.array(self.mean_, dtype=float, copy=True)
        events.append(("scaler_transform", self, years_in(X)))
        return o_s_tr(self, X, *a, **kw)

    def m_pf(self, X, y=None, **kw):
        events.append(("sgd_partial_fit", self, {YEAR_BY_ROWS.get(len(X), -1)}))
        return o_m_pf(self, X, y, **kw)

    def m_pr(self, X, *a, **kw):
        events.append(("sgd_predict", self, {YEAR_BY_ROWS.get(len(X), -1)}))
        return o_m_pr(self, X, *a, **kw)

    monkeypatch.setattr(StandardScaler, "partial_fit", s_pf)
    monkeypatch.setattr(StandardScaler, "transform", s_tr)
    monkeypatch.setattr(SGDClassifier, "partial_fit", m_pf)
    monkeypatch.setattr(SGDClassifier, "predict", m_pr)
    return events


def check_pipeline_events_no_future(events) -> None:
    """Every predict on year Y comes from a pipeline fitted only on years < Y."""
    fitted: dict[int, set[int]] = {}
    n_predicts = 0
    for kind, pipe, years, _ in events:
        if kind == "fit":
            fitted.setdefault(id(pipe), set()).update(years)
        else:
            n_predicts += 1
            assert len(years) == 1, f"predict mixes years {years}"
            (eval_year,) = years
            seen = fitted.get(id(pipe))
            assert seen, "predict on a pipeline that was never fitted in this run"
            assert max(seen) < eval_year, f"model fitted on {sorted(seen)} scored on {eval_year}"
    assert n_predicts > 0


# ---------------------------------------------------------------------------
# assert_trained_before (guard 8)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "train_years, eval_year",
    [([2016, 2017], 2017), ([2018], 2017), ([], 2017), ([2014, 2020], 2019)],
)
def test_assert_trained_before_rejects_same_or_later_years(train_years, eval_year):
    with pytest.raises(ValueError):
        assert_trained_before(train_years, eval_year)


@pytest.mark.parametrize(
    "train_years, eval_year",
    [([2014, 2015, 2016], 2017), ([2016], 2017), ((2014, 2018), 2019)],
)
def test_assert_trained_before_accepts_earlier_years(train_years, eval_year):
    assert_trained_before(train_years, eval_year)  # must not raise


# ---------------------------------------------------------------------------
# Output shape / train_years < eval_year for every row of every approach
# ---------------------------------------------------------------------------
def all_synthetic_results() -> pd.DataFrame:
    df = make_df()
    return pd.concat(
        [
            static_evaluation(df, classifiers(), TRAIN_YEARS, EVAL_YEARS),
            periodic_retraining(df, classifiers(), EVAL_YEARS, first_train_year=2014),
            periodic_retraining(df, classifiers(), EVAL_YEARS, first_train_year=2014, window=3),
            incremental_learning(df, TRAIN_YEARS, EVAL_YEARS),
        ],
        ignore_index=True,
    )


def test_result_columns_and_approach_names():
    results = all_synthetic_results()
    assert list(results.columns) == RESULT_COLUMNS
    assert set(results["approach"]) == {
        "static", "retrain_expanding", "retrain_window3", "incremental",
    }
    # One row per (approach, classifier, eval year); eval years as requested.
    assert not results.duplicated(["approach", "classifier", "eval_year"]).any()
    for _, group in results.groupby(["approach", "classifier"]):
        assert sorted(group["eval_year"]) == EVAL_YEARS
    assert set(results.loc[results["approach"] == "incremental", "classifier"]) == {"sgd"}
    assert "sgd" in set(results.loc[results["approach"] == "static", "classifier"])


def test_every_row_trained_only_on_earlier_years():
    results = all_synthetic_results()
    for _, row in results.iterrows():
        years = parse_years(row["train_years"])
        assert years, row.to_dict()
        assert max(years) < row["eval_year"], row.to_dict()
        assert row["n_train_rows"] == sum(ROWS_PER_YEAR[y] for y in years), row.to_dict()
        assert row["n_eval_rows"] == ROWS_PER_YEAR[row["eval_year"]]
        for metric in ("accuracy", "precision", "recall", "f1"):
            assert 0.0 <= row[metric] <= 1.0


def test_expanding_and_sliding_window_years():
    df = make_df()
    expanding = periodic_retraining(df, classifiers(), [2017, 2018, 2019], first_train_year=2014)
    for _, row in expanding.iterrows():
        assert parse_years(row["train_years"]) == list(range(2014, row["eval_year"]))
    sliding = periodic_retraining(df, classifiers(), [2017, 2018, 2019], first_train_year=2014, window=3)
    for _, row in sliding.iterrows():
        Y = row["eval_year"]
        assert parse_years(row["train_years"]) == [Y - 3, Y - 2, Y - 1]
        assert row["approach"] == "retrain_window3"


def test_expanding_first_year_equals_static():
    df = make_df()
    static = static_evaluation(df, classifiers(), TRAIN_YEARS, [2017])
    expanding = periodic_retraining(df, classifiers(), [2017], first_train_year=2014)
    cols = ["classifier", "train_years", "n_train_rows", "accuracy", "precision", "recall", "f1"]
    a = static[cols].sort_values("classifier").reset_index(drop=True)
    b = expanding[cols].sort_values("classifier").reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


# ---------------------------------------------------------------------------
# Spies: no rows of year Y are fitted before Y is predicted
# ---------------------------------------------------------------------------
def test_static_spy_fits_once_per_classifier_on_train_years_only(pipeline_spy):
    df = make_df()
    static_evaluation(df, classifiers(), TRAIN_YEARS, EVAL_YEARS)
    fits = [e for e in pipeline_spy if e[0] == "fit"]
    assert len(fits) == len(classifiers()), "static model must be fitted exactly once per classifier"
    for _, _, years, _ in fits:
        assert years == set(TRAIN_YEARS)
    # Never updated: no pipeline is fitted again after it starts predicting,
    # and only the two fitted pipelines ever predict (on every eval year).
    predicted: set[int] = set()
    for kind, pipe, _, _ in pipeline_spy:
        if kind == "predict":
            predicted.add(id(pipe))
        else:
            assert id(pipe) not in predicted, "static model was refitted after scoring"
    assert predicted == {id(p) for _, p, _, _ in fits}
    for _, pipe, _, _ in fits:
        scored = set().union(*(ys for k, p, ys, _ in pipeline_spy if k == "predict" and p is pipe))
        assert scored == set(EVAL_YEARS)
    check_pipeline_events_no_future(pipeline_spy)


@pytest.mark.parametrize("window", [None, 3, 1])
def test_retraining_spy_never_sees_eval_year(pipeline_spy, window):
    df = make_df()
    periodic_retraining(df, classifiers(), EVAL_YEARS, first_train_year=2014, window=window)
    check_pipeline_events_no_future(pipeline_spy)


@pytest.mark.parametrize("window", [None, 3])
def test_retraining_uses_newer_data_with_new_pipeline_each_year(pipeline_spy, window):
    df = make_df()
    periodic_retraining(df, classifiers(), EVAL_YEARS, first_train_year=2014, window=window)
    fit_years = {id(p): years for kind, p, years, _ in pipeline_spy if kind == "fit"}
    predicted_by: dict[int, list] = {}
    for kind, pipe, years, _ in pipeline_spy:
        if kind == "predict":
            (Y,) = years
            predicted_by.setdefault(Y, []).append(pipe)
            expected = set(range(2014 if window is None else Y - window, Y))
            # The model for Y was fitted on exactly the newest allowed years,
            # including Y - 1 (the newest data before Y).
            assert fit_years[id(pipe)] == expected
            assert Y - 1 in fit_years[id(pipe)]
    # A different pipeline object for every eval year (and classifier).
    all_pipes = [id(p) for pipes in predicted_by.values() for p in pipes]
    assert len(all_pipes) == len(set(all_pipes)) == len(EVAL_YEARS) * len(classifiers())


@pytest.mark.parametrize("window", [None, 3])
def test_each_retraining_has_new_scaler_fitted_on_its_window(pipeline_spy, window):
    df = make_df()
    periodic_retraining(df, classifiers(), EVAL_YEARS, first_train_year=2014, window=window)
    for kind, _, years, mean in pipeline_spy:
        if kind != "predict":
            continue
        (Y,) = years
        train = list(range(2014 if window is None else Y - window, Y))
        expected = df.loc[df[config.YEAR_COLUMN].isin(train), FEATURES].astype(np.float64).mean()
        np.testing.assert_allclose(mean, expected.to_numpy(), rtol=1e-5)


def test_incremental_spy_scores_year_before_updating_on_it(incremental_spy):
    """PLAN Step 7 decisions: score Y first, then partial_fit the SGD on Y;
    no update after the last eval year; the scaler is fitted on the initial
    years only and then frozen (never partial_fit or refitted on an eval year).
    """
    df = make_df()
    incremental_learning(df, TRAIN_YEARS, EVAL_YEARS)
    events = incremental_spy
    first_pred = next(i for i, e in enumerate(events) if e[0] == "sgd_predict")

    # Scaler: only ever (partial_)fitted on the initial years, all before the
    # first prediction, and never again afterwards (frozen).
    scaler_fits = [(i, ys) for i, (k, _, ys) in enumerate(events) if k == "scaler_partial_fit"]
    assert scaler_fits, "scaler never fitted"
    assert set().union(*(ys for _, ys in scaler_fits)) == set(TRAIN_YEARS)
    assert all(i < first_pred for i, _ in scaler_fits), "scaler was updated after scoring started"
    # The frozen scaler's mean_ when scoring each eval year is the mean of
    # the initial years only.
    initial_mean = df.loc[df[config.YEAR_COLUMN].isin(TRAIN_YEARS), FEATURES].astype(np.float64).mean()
    eval_transforms = [
        i for i, (k, _, ys) in enumerate(events)
        if k == "scaler_transform" and ys & set(EVAL_YEARS)
    ]
    assert eval_transforms, "eval years were never scaled"
    for i in eval_transforms:
        np.testing.assert_allclose(events.transform_means[i], initial_mean.to_numpy(), rtol=1e-5)

    # SGD: both models score Y; every predict on Y comes before any
    # partial_fit on Y; the learner is partial_fit on Y before it scores Y+1,
    # for every eval year except the last, which is never learned.
    for pos, Y in enumerate(EVAL_YEARS):
        pr = [i for i, (k, _, ys) in enumerate(events) if k == "sgd_predict" and Y in ys]
        pf = [i for i, (k, _, ys) in enumerate(events) if k == "sgd_partial_fit" and Y in ys]
        assert len(pr) == 2, f"expected static + incremental predictions on {Y}, got {len(pr)}"
        if Y == EVAL_YEARS[-1]:
            assert not pf, f"no partial_fit expected after the last eval year {Y}"
            continue
        assert pf, f"incremental model never partial_fit on {Y}"
        assert max(pr) < min(pf), f"{Y} was learned before it was scored"
        next_pr = [i for i, (k, _, ys) in enumerate(events)
                   if k == "sgd_predict" and EVAL_YEARS[pos + 1] in ys]
        assert max(pf) < min(next_pr), f"{Y} not learned before scoring {EVAL_YEARS[pos + 1]}"

    # Initial SGD training uses exactly the initial years, before any
    # prediction; nothing outside initial + eval years is ever learned.
    initial_fit_years = set().union(*(ys for k, _, ys in events[:first_pred] if k == "sgd_partial_fit"))
    assert initial_fit_years == set(TRAIN_YEARS)
    all_fit_years = set().union(*(ys for k, _, ys in events if k == "sgd_partial_fit"))
    assert all_fit_years == set(TRAIN_YEARS) | set(EVAL_YEARS[:-1])


def test_incremental_baseline_never_updated_and_learner_updated(incremental_spy):
    df = make_df()
    incremental_learning(df, TRAIN_YEARS, EVAL_YEARS)
    events = incremental_spy
    predictors = []
    for _, obj, _ in [e for e in events if e[0] == "sgd_predict"]:
        if all(obj is not p for p in predictors):
            predictors.append(obj)
    assert len(predictors) == 2, "expected one static SGD and one incremental SGD"

    def updates_after_first_predict(obj):
        first = next(i for i, e in enumerate(events) if e[0] == "sgd_predict" and e[1] is obj)
        return [e[2] for e in events[first:] if e[0] == "sgd_partial_fit" and e[1] is obj]

    updates = [updates_after_first_predict(p) for p in predictors]
    frozen = [u for u in updates if not u]
    updated = [u for u in updates if u]
    assert len(frozen) == 1, "the static SGD baseline must never be partial_fit after it starts scoring"
    assert len(updated) == 1
    # Every scored year that is followed by another eval year must be learned.
    assert set().union(*updated[0]) >= set(EVAL_YEARS[:-1]), \
        "incremental model must partial_fit on each scored year"


# ---------------------------------------------------------------------------
# Behaviour: updated models depend on newer data, the static model does not
# ---------------------------------------------------------------------------
def test_retraining_result_depends_on_previous_year_static_does_not():
    clean = make_df()
    drifted = make_df(flipped=(2017,))  # concept drift in 2017 only
    clfs = classifiers()
    r_clean = periodic_retraining(clean, clfs, [2018], first_train_year=2014, window=1)
    r_drift = periodic_retraining(drifted, clfs, [2018], first_train_year=2014, window=1)
    # Trained only on 2017, the retrained model must change when 2017 changes.
    assert not np.allclose(r_clean["accuracy"], r_drift["accuracy"])
    s_clean = static_evaluation(clean, clfs, TRAIN_YEARS, [2017, 2018])
    s_drift = static_evaluation(drifted, clfs, TRAIN_YEARS, [2017, 2018])
    a = s_clean[s_clean["eval_year"] == 2018].reset_index(drop=True)
    b = s_drift[s_drift["eval_year"] == 2018].reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def test_incremental_result_depends_on_previous_year_baseline_does_not():
    clean = make_df()
    drifted = make_df(flipped=(2017,))
    r_clean = incremental_learning(clean, TRAIN_YEARS, [2017, 2018])
    r_drift = incremental_learning(drifted, TRAIN_YEARS, [2017, 2018])

    def pick(r, approach):
        return r[(r["approach"] == approach) & (r["eval_year"] == 2018)].reset_index(drop=True)

    # The incremental learner partial_fits on 2017, so its 2018 score changes.
    assert not np.isclose(pick(r_clean, "incremental")["accuracy"].iloc[0],
                          pick(r_drift, "incremental")["accuracy"].iloc[0])
    # The never-updated baseline ignores 2017 entirely.
    pd.testing.assert_frame_equal(pick(r_clean, "static"), pick(r_drift, "static"))


def test_incremental_prediction_independent_of_future_years():
    full = make_df()
    # Year 2019 replaced by drifted data, and a run that stops at 2018.
    changed = make_df(flipped=(2019,))
    short = incremental_learning(full, TRAIN_YEARS, [2017, 2018])
    long_full = incremental_learning(full, TRAIN_YEARS, [2017, 2018, 2019])
    long_changed = incremental_learning(changed, TRAIN_YEARS, [2017, 2018, 2019])
    cols = RESULT_COLUMNS

    def upto_2018(r):
        return r[r["eval_year"] <= 2018][cols].sort_values(["approach", "eval_year"]).reset_index(drop=True)

    pd.testing.assert_frame_equal(upto_2018(short), upto_2018(long_full))
    pd.testing.assert_frame_equal(upto_2018(long_full), upto_2018(long_changed))


def test_retraining_prediction_independent_of_future_years():
    full = make_df()
    changed = make_df(flipped=(2018, 2019))
    a = periodic_retraining(full, classifiers(), [2017], first_train_year=2014)
    b = periodic_retraining(changed, classifiers(), [2017], first_train_year=2014)
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b.reset_index(drop=True))


def test_results_reproducible():
    df = make_df()
    a = incremental_learning(df, TRAIN_YEARS, EVAL_YEARS, random_state=config.RANDOM_STATE)
    b = incremental_learning(df, TRAIN_YEARS, EVAL_YEARS, random_state=config.RANDOM_STATE)
    pd.testing.assert_frame_equal(a, b)
    c = periodic_retraining(df, classifiers(), EVAL_YEARS, window=3)
    d = periodic_retraining(df, classifiers(), EVAL_YEARS, window=3)
    pd.testing.assert_frame_equal(c, d)


def test_retraining_rejects_eval_year_without_earlier_years():
    df = make_df()
    with pytest.raises(ValueError):
        periodic_retraining(df, classifiers(), [2014], first_train_year=2014)


def test_static_rejects_eval_year_inside_training_years():
    df = make_df()
    with pytest.raises(ValueError):
        static_evaluation(df, classifiers(), TRAIN_YEARS, [2016, 2017])


def test_incremental_rejects_eval_year_not_after_initial_years():
    df = make_df()
    with pytest.raises(ValueError):
        incremental_learning(df, TRAIN_YEARS, [2016, 2017])


@pytest.mark.parametrize("eval_years", [[2017, 2019], [2018, 2019], [2018]])
def test_incremental_rejects_gap_in_eval_years(eval_years):
    """PLAN Step 7 decisions: eval years must be consecutive and start right
    after the initial years (the learner only learns from years it scored)."""
    df = make_df()
    with pytest.raises(ValueError):
        incremental_learning(df, TRAIN_YEARS, eval_years)


def test_incremental_accepts_consecutive_eval_years():
    df = make_df()
    result = incremental_learning(df, TRAIN_YEARS, [2017, 2018])
    assert sorted(set(result["eval_year"])) == [2017, 2018]


@pytest.mark.parametrize("window", [1, 2, 3])
def test_sliding_window_approach_name_follows_window(window):
    """The sliding-window approach is named ``retrain_window<k>`` (PLAN uses
    ``retrain_window3`` for k = 3); the expanding window is ``retrain_expanding``."""
    df = make_df()
    sliding = periodic_retraining(df, classifiers(), [2017, 2018], first_train_year=2014, window=window)
    assert set(sliding["approach"]) == {f"retrain_window{window}"}
    for _, row in sliding.iterrows():
        Y = row["eval_year"]
        assert parse_years(row["train_years"]) == list(range(Y - window, Y))
    expanding = periodic_retraining(df, classifiers(), [2017], first_train_year=2014)
    assert set(expanding["approach"]) == {"retrain_expanding"}


# ---------------------------------------------------------------------------
# Comparison tables
# ---------------------------------------------------------------------------
def test_compare_approaches_and_gain_tables():
    results = all_synthetic_results()
    table = compare_approaches(results)
    assert list(table.index) == [*EVAL_YEARS, "mean"]
    for _, row in results.iterrows():
        col = f"{row['approach']}/{row['classifier']}"
        assert table.loc[row["eval_year"], col] == pytest.approx(row["accuracy"])
    for col in table.columns:
        assert table.loc["mean", col] == pytest.approx(table.loc[EVAL_YEARS, col].astype(float).mean())
    # Static columns come first.
    assert all(c.startswith("static/") for c in table.columns[:3])

    gain = accuracy_gain_vs_static(results)
    assert "static" not in set(gain["approach"])
    static = results[results["approach"] == "static"].set_index(["classifier", "eval_year"])["accuracy"]
    for _, row in gain.iterrows():
        ref = static.loc[(row["classifier"], row["eval_year"])]
        assert row["static_accuracy"] == pytest.approx(ref)
        assert row["gain"] == pytest.approx(row["accuracy"] - ref)


# ---------------------------------------------------------------------------
# Real data (reads the CSVs written by `python -m src.main --skip-drift`)
# ---------------------------------------------------------------------------
@pytest.fixture
def real_data_dir() -> Path:
    if not REAL_DATA_DIR.is_dir() or not any(REAL_DATA_DIR.glob("*.csv")):
        pytest.skip("input_data/ has no CSV files")
    return REAL_DATA_DIR


@pytest.fixture
def real_results(real_data_dir) -> pd.DataFrame:
    path = RESULTS_DIR / "step7_sustainable_results.csv"
    if not path.is_file():
        pytest.skip("results/step7_sustainable_results.csv missing; run python -m src.main --skip-drift")
    return pd.read_csv(path)


EXPANDING_ROWS = {2017: 54000, 2018: 72000, 2019: 90000, 2020: 93000, 2021: 96000}
EVAL_ROWS = {2017: 18000, 2018: 18000, 2019: 3000, 2020: 3000, 2021: 3000}
YEAR_ROWS = {2014: 18000, 2015: 18000, 2016: 18000, **EVAL_ROWS}


def test_real_results_cover_all_approaches_and_years(real_results):
    assert list(real_results.columns) == RESULT_COLUMNS
    pairs = set(zip(real_results["approach"], real_results["classifier"]))
    for approach in ("static", "retrain_expanding", "retrain_window3"):
        for clf in ("logistic_regression", "random_forest"):
            assert (approach, clf) in pairs
    assert ("static", "sgd") in pairs and ("incremental", "sgd") in pairs
    for _, group in real_results.groupby(["approach", "classifier"]):
        assert sorted(group["eval_year"]) == REAL_TEST_YEARS


def test_real_every_row_trained_before_eval_year(real_results):
    for _, row in real_results.iterrows():
        years = parse_years(row["train_years"])
        assert max(years) < row["eval_year"], row.to_dict()
        assert row["n_train_rows"] == sum(YEAR_ROWS[y] for y in years), row.to_dict()
        assert row["n_eval_rows"] == EVAL_ROWS[row["eval_year"]]


def test_real_row_counts_per_approach(real_results):
    for _, row in real_results.iterrows():
        Y, approach = row["eval_year"], row["approach"]
        if approach == "static":
            assert row["n_train_rows"] == 54000
            assert parse_years(row["train_years"]) == [2014, 2015, 2016]
        elif approach in ("retrain_expanding", "incremental"):
            assert row["n_train_rows"] == EXPANDING_ROWS[Y]
            assert parse_years(row["train_years"]) == list(range(2014, Y))
        elif approach == "retrain_window3":
            assert parse_years(row["train_years"]) == [Y - 3, Y - 2, Y - 1]


def test_real_static_matches_step6(real_results):
    path = RESULTS_DIR / "step6_per_year_metrics.csv"
    if not path.is_file():
        pytest.skip("results/step6_per_year_metrics.csv missing")
    step6 = pd.read_csv(path).set_index(["classifier", "year"])
    static = real_results[real_results["approach"] == "static"]
    checked = 0
    for _, row in static.iterrows():
        key = (row["classifier"], row["eval_year"])
        if key in step6.index:
            assert row["accuracy"] == pytest.approx(step6.loc[key, "accuracy"], abs=1e-9)
            checked += 1
    assert checked == 2 * len(REAL_TEST_YEARS)


def test_real_updated_models_differ_from_static_after_first_year(real_results):
    acc = real_results.set_index(["approach", "classifier", "eval_year"])["accuracy"]
    for approach, clf in [
        ("retrain_expanding", "logistic_regression"), ("retrain_expanding", "random_forest"),
        ("retrain_window3", "logistic_regression"), ("retrain_window3", "random_forest"),
        ("incremental", "sgd"),
    ]:
        # 2017: no newer data yet, so the updated model equals the static one.
        assert acc[(approach, clf, 2017)] == pytest.approx(acc[("static", clf, 2017)])
        # Later years: the newer data changes the model's results.
        diffs = [abs(acc[(approach, clf, y)] - acc[("static", clf, y)]) for y in REAL_TEST_YEARS[1:]]
        assert max(diffs) > 1e-6, f"{approach}/{clf} never differs from static"


def test_real_comparison_table_matches_results(real_results):
    path = RESULTS_DIR / "step7_comparison.csv"
    if not path.is_file():
        pytest.skip("results/step7_comparison.csv missing")
    table = pd.read_csv(path, index_col=0)
    table.index = table.index.astype(str)
    for _, row in real_results.iterrows():
        col = f"{row['approach']}/{row['classifier']}"
        assert table.loc[str(row["eval_year"]), col] == pytest.approx(row["accuracy"])
    years = [str(y) for y in REAL_TEST_YEARS]
    for col in table.columns:
        assert table.loc["mean", col] == pytest.approx(table.loc[years, col].mean())
