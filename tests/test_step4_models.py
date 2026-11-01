"""Step 4 tests: classifier definitions and training (src/models.py).

Expectations come from ASSIGNMENT.md Step 4 ("Select Classifiers": at least
two scikit-learn classifiers; "Train Models" on the training data),
AGENTS.md (split by year, leakage rules, RANDOM_STATE = 42, benign = 0 and
malware = 1) and PLAN.md (Step 4 "Approach", "How it will be tested" and
"Step 4 additions"). Synthetic tests use small frames with a learnable
signal, so they run in seconds. The real-data test loads input_data/ and is
skipped when that folder has no CSV files.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.base import BaseEstimator
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.validation import check_is_fitted

from src import config
from src.models import (
    DUMMY,
    LOGISTIC_REGRESSION,
    RANDOM_FOREST,
    get_classifiers,
    train_classifiers,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
N_FEATURES = 8
FEATURES = [f"Landroid/fake/Api{j};.call:()V" for j in range(N_FEATURES)]
META = {"label", "year", "source_file", "apkname"}


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_xy(n_rows: int = 200, seed: int = 0) -> tuple[pd.DataFrame, pd.Series]:
    """Balanced, learnable synthetic data shaped like Step 3's X and y.

    X is float32 API-call-like counts. Malware rows (label 1) call the first
    three APIs much more often, so a real classifier can separate the classes.
    """
    rng = np.random.default_rng(seed)
    y = np.array([0, 1] * (n_rows // 2))
    X = rng.poisson(2, size=(n_rows, N_FEATURES)).astype(np.float32)
    X[y == 1, :3] += rng.poisson(6, size=(int((y == 1).sum()), 3))
    return (
        pd.DataFrame(X, columns=FEATURES),
        pd.Series(y, name="label"),
    )


def real_classifier_names(classifiers: dict[str, BaseEstimator]) -> list[str]:
    """Names of the classifiers that are not the Dummy reference."""
    return [n for n, c in classifiers.items() if not isinstance(c, DummyClassifier)]


@pytest.fixture(scope="module")
def train_xy() -> tuple[pd.DataFrame, pd.Series]:
    return make_xy(n_rows=200, seed=0)


@pytest.fixture(scope="module")
def eval_xy() -> tuple[pd.DataFrame, pd.Series]:
    """Held-out rows from the same distribution (a different seed)."""
    return make_xy(n_rows=200, seed=1)


@pytest.fixture(scope="module")
def fitted(train_xy) -> dict[str, Pipeline]:
    X, y = train_xy
    return train_classifiers(get_classifiers(), X, y)


# ---------------------------------------------------------------------------
# get_classifiers
# ---------------------------------------------------------------------------
def test_get_classifiers_has_at_least_two_real_classifiers():
    classifiers = get_classifiers()
    names = real_classifier_names(classifiers)
    assert len(names) >= 2
    for clf in classifiers.values():
        assert isinstance(clf, BaseEstimator)
        assert hasattr(clf, "fit") and hasattr(clf, "predict")


def test_get_classifiers_plan_models_and_names():
    classifiers = get_classifiers()
    assert LOGISTIC_REGRESSION == "logistic_regression"
    assert RANDOM_FOREST == "random_forest"
    assert DUMMY == "dummy"
    assert isinstance(classifiers[LOGISTIC_REGRESSION], LogisticRegression)
    assert isinstance(classifiers[RANDOM_FOREST], RandomForestClassifier)


def test_get_classifiers_plan_hyperparameters():
    classifiers = get_classifiers()
    lr = classifiers[LOGISTIC_REGRESSION].get_params()
    assert lr["max_iter"] == 1000
    assert lr["class_weight"] == "balanced"
    rf = classifiers[RANDOM_FOREST].get_params()
    assert rf["n_estimators"] == 100
    assert rf["class_weight"] == "balanced"
    assert rf["n_jobs"] == -1


def test_get_classifiers_dummy_only_when_requested():
    without = get_classifiers()
    assert DUMMY not in without
    assert not any(isinstance(c, DummyClassifier) for c in without.values())

    with_dummy = get_classifiers(include_dummy=True)
    assert DUMMY in with_dummy
    assert isinstance(with_dummy[DUMMY], DummyClassifier)
    assert with_dummy[DUMMY].get_params()["strategy"] == "most_frequent"
    # The Dummy does not replace either real classifier.
    assert len(real_classifier_names(with_dummy)) >= 2


def test_get_classifiers_random_state_is_42_by_default():
    """AGENTS.md: RANDOM_STATE = 42 wherever randomness is involved.

    The optional Dummy uses strategy="most_frequent" (PLAN.md), which has no
    randomness, so its unused random_state is not checked; instead the test
    checks that its strategy really is deterministic.
    """
    assert config.RANDOM_STATE == 42
    for name, clf in get_classifiers(include_dummy=True).items():
        params = clf.get_params()
        if isinstance(clf, DummyClassifier):
            assert params["strategy"] in {"most_frequent", "prior", "constant"}, name
        elif "random_state" in params:
            assert params["random_state"] == 42, name


def test_get_classifiers_random_state_argument_is_used():
    for name, clf in get_classifiers(random_state=7).items():
        params = clf.get_params()
        if "random_state" in params:
            assert params["random_state"] == 7, name


def test_get_classifiers_returns_new_unfitted_objects():
    first = get_classifiers()
    second = get_classifiers()
    for name in first:
        assert first[name] is not second[name]
        with pytest.raises(Exception):
            check_is_fitted(first[name])


# ---------------------------------------------------------------------------
# train_classifiers: fit and predict
# ---------------------------------------------------------------------------
def test_train_classifiers_returns_fitted_pipelines_with_scaler_first(fitted):
    assert set(fitted) == set(get_classifiers())
    for name, pipe in fitted.items():
        assert isinstance(pipe, Pipeline), name
        first_step = pipe.steps[0][1]
        assert isinstance(first_step, StandardScaler), name
        check_is_fitted(pipe)


def test_each_classifier_fits_and_predicts(fitted, eval_xy):
    X_eval, _ = eval_xy
    for name, pipe in fitted.items():
        pred = pipe.predict(X_eval)
        assert len(pred) == len(X_eval), name


def test_predictions_use_only_the_two_class_labels(fitted, eval_xy):
    X_eval, _ = eval_xy
    for name, pipe in fitted.items():
        assert set(pipe.classes_.tolist()) == {0, 1}, name
        pred = pipe.predict(X_eval)
        assert set(np.unique(pred).tolist()) <= {0, 1}, name


def test_dummy_reference_also_fits_and_predicts(train_xy, eval_xy):
    X, y = train_xy
    X_eval, _ = eval_xy
    models = train_classifiers(get_classifiers(include_dummy=True), X, y)
    assert DUMMY in models
    for name, pipe in models.items():
        pred = pipe.predict(X_eval)
        assert set(np.unique(pred).tolist()) <= {0, 1}, name


def test_training_twice_gives_identical_predictions(train_xy, eval_xy):
    X, y = train_xy
    X_eval, _ = eval_xy
    first = train_classifiers(get_classifiers(), X, y)
    second = train_classifiers(get_classifiers(), X, y)
    for name in first:
        np.testing.assert_array_equal(
            first[name].predict(X_eval), second[name].predict(X_eval), err_msg=name
        )
        if hasattr(first[name], "predict_proba"):
            np.testing.assert_array_equal(
                first[name].predict_proba(X_eval),
                second[name].predict_proba(X_eval),
                err_msg=name,
            )


def test_real_models_beat_most_frequent_baseline(train_xy, eval_xy):
    X, y = train_xy
    X_eval, y_eval = eval_xy
    models = train_classifiers(get_classifiers(include_dummy=True), X, y)
    acc = {n: float((m.predict(X_eval) == y_eval.to_numpy()).mean()) for n, m in models.items()}
    for name in (LOGISTIC_REGRESSION, RANDOM_FOREST):
        assert acc[name] > acc[DUMMY], acc
        assert acc[name] > 0.8, acc


def test_scaler_sees_only_training_rows(train_xy):
    X, y = train_xy
    n_train = 60
    models = train_classifiers(get_classifiers(), X.iloc[:n_train], y.iloc[:n_train])
    expected_mean = X.iloc[:n_train].to_numpy(dtype=np.float64).mean(axis=0)
    for name, pipe in models.items():
        scaler = pipe.steps[0][1]
        assert scaler.n_samples_seen_ == n_train, name
        np.testing.assert_allclose(scaler.mean_, expected_mean, rtol=1e-5, err_msg=name)


def test_fit_is_called_only_with_training_rows(train_xy, monkeypatch):
    """Spy on Pipeline.fit: every call gets exactly the training X and y."""
    X, y = train_xy
    calls: list[tuple[int, list]] = []
    original_fit = Pipeline.fit

    def spy_fit(self, X_arg, y_arg=None, **kwargs):
        calls.append((len(X_arg), list(getattr(X_arg, "index", []))))
        return original_fit(self, X_arg, y_arg, **kwargs)

    monkeypatch.setattr(Pipeline, "fit", spy_fit)
    X_sub, y_sub = X.iloc[:80], y.iloc[:80]
    train_classifiers(get_classifiers(), X_sub, y_sub)
    assert len(calls) == len(get_classifiers())
    for n_rows, index in calls:
        assert n_rows == 80
        assert index == list(X_sub.index)


def test_train_classifiers_keeps_input_estimators_unfitted(train_xy):
    X, y = train_xy
    classifiers = get_classifiers()
    models = train_classifiers(classifiers, X, y)
    for name, clf in classifiers.items():
        assert models[name].steps[-1][1] is not clf
        with pytest.raises(Exception):
            check_is_fitted(clf)


def test_pipelines_do_not_share_a_scaler(fitted):
    scalers = [pipe.steps[0][1] for pipe in fitted.values()]
    assert len({id(s) for s in scalers}) == len(scalers)


def test_train_classifiers_does_not_use_metadata_columns(fitted):
    for name, pipe in fitted.items():
        names_in = set(getattr(pipe, "feature_names_in_", FEATURES))
        assert not (names_in & META), name
        assert pipe.steps[0][1].n_features_in_ == N_FEATURES


def test_train_classifiers_rejects_empty_mapping(train_xy):
    X, y = train_xy
    with pytest.raises(ValueError):
        train_classifiers({}, X, y)


def test_train_classifiers_rejects_length_mismatch(train_xy):
    X, y = train_xy
    with pytest.raises(ValueError):
        train_classifiers(get_classifiers(), X, y.iloc[:-1])


# ---------------------------------------------------------------------------
# run_training (Step 4 addition in src/main.py)
# ---------------------------------------------------------------------------
def test_run_training_writes_summary(train_xy, tmp_path):
    from src.main import run_training

    X, y = train_xy
    models = run_training(X, y, tmp_path, train_years=(2014, 2015, 2016))
    assert set(models) == set(get_classifiers())
    path = tmp_path / "step4_training_summary.csv"
    assert path.is_file()
    summary = pd.read_csv(path)
    assert list(summary.columns) == [
        "classifier", "estimator", "train_years", "n_rows", "n_features",
        "scaler_n_samples_seen", "fit_seconds", "n_iter", "max_iter",
    ]
    assert len(summary) == len(models)
    assert set(summary["classifier"]) == set(models)
    assert (summary["train_years"] == "2014-2016").all()
    assert (summary["n_rows"] == len(X)).all()
    assert (summary["n_features"] == N_FEATURES).all()
    assert (summary["scaler_n_samples_seen"] == len(X)).all()
    lr = summary.set_index("classifier").loc[LOGISTIC_REGRESSION]
    assert lr["max_iter"] == 1000
    assert 1 <= lr["n_iter"] <= 1000
    rf = summary.set_index("classifier").loc[RANDOM_FOREST]
    assert pd.isna(rf["n_iter"]) and pd.isna(rf["max_iter"])


# ---------------------------------------------------------------------------
# Real data (skipped when input_data/ has no CSV files)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def real_data_dir() -> Path:
    """The real input_data/ folder; skips the test if it has no CSV files."""
    if not (REAL_DATA_DIR.is_dir() and any(REAL_DATA_DIR.glob("*.csv"))):
        pytest.skip("input_data/ has no CSV files: unzip input_data.zip into the project root")
    return REAL_DATA_DIR


@pytest.fixture(scope="module")
def real_fitted(real_data_dir):
    """Train both classifiers once on the full 2014-2016 training set."""
    from src.data_loading import load_dataset
    from src.preprocessing import split_by_year, split_features_target

    df = load_dataset(real_data_dir)
    train_df, test_df = split_by_year(df, config.TRAIN_YEARS, config.TEST_YEARS)
    del df
    X_train, y_train = split_features_target(train_df)
    X_test, _ = split_features_target(test_df.groupby("year").head(200))
    models = train_classifiers(get_classifiers(), X_train, y_train)
    return models, X_train, X_test


def test_real_both_pipelines_fit_on_training_years(real_fitted):
    models, X_train, X_test = real_fitted
    assert X_train.shape == (54000, 1848)
    assert len(real_classifier_names(get_classifiers())) >= 2
    for name, pipe in models.items():
        assert pipe.steps[0][1].n_samples_seen_ == 54000, name
        pred = pipe.predict(X_test)
        assert set(np.unique(pred).tolist()) <= {0, 1}, name
