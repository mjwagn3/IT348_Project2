"""Step 5 tests: evaluate classifier performance (src/metrics.py, src/evaluation.py).

Expectations come from ASSIGNMENT.md Step 5 ("Accuracy Comparison" and
"Additional Metrics": precision, recall, F1), AGENTS.md (accuracy is the
primary metric; malware = 1 is the positive class; no test-year data may be
used in training) and PLAN.md (Step 5 "Approach", "How it will be tested" and
"Step 5 additions"). Synthetic tests use tiny arrays or frames and run in
seconds. The real-data test reads results/step5_overall_metrics.csv and is
skipped when input_data/ has no CSV files or that file has not been made yet.
"""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import src.main as main_module
from src.evaluation import evaluate_overall, save_table
from src.metrics import compute_metrics, confusion_counts

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
METRICS = ["accuracy", "precision", "recall", "f1"]
CONFUSION = ["tn", "fp", "fn", "tp"]
OVERALL_COLUMNS = ["classifier", "n_rows", *METRICS, *CONFUSION]
FEATURES = [f"Landroid/fake/Api{j};.call:()V" for j in range(4)]


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def sklearn_metrics(y_true, y_pred) -> dict[str, float]:
    """Reference values straight from sklearn, malware (1) as positive."""
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, pos_label=1, zero_division=0),
        "recall": recall_score(y_true, y_pred, pos_label=1, zero_division=0),
        "f1": f1_score(y_true, y_pred, pos_label=1, zero_division=0),
    }


def make_frame(n_rows: int, flip: bool, seed: int) -> tuple[pd.DataFrame, pd.Series]:
    """Balanced count-like data; malware rows call the first API often.

    With ``flip=True`` the relationship is reversed (benign rows call it
    often), so a model fitted on unflipped data does badly. That makes the
    training-set score and the held-out score clearly different.
    """
    rng = np.random.default_rng(seed)
    y = np.array([0, 1] * (n_rows // 2))
    X = rng.poisson(1, size=(n_rows, len(FEATURES))).astype(np.float32)
    signal_rows = (y == 0) if flip else (y == 1)
    X[signal_rows, 0] += 10
    return pd.DataFrame(X, columns=FEATURES), pd.Series(y, name="label")


def fitted_pipeline(X: pd.DataFrame, y: pd.Series) -> Pipeline:
    """A StandardScaler + LogisticRegression pipeline, as in Steps 3-4."""
    pipe = Pipeline([("scaler", StandardScaler()), ("model", LogisticRegression())])
    return pipe.fit(X, y)


def forbid_fitting(pipe: Pipeline) -> None:
    """Make every fit-like method on the pipeline and its steps raise."""

    def _boom(*args, **kwargs):
        raise AssertionError("evaluation must not fit on test data")

    for obj in [pipe, *[step for _, step in pipe.steps]]:
        for method in ("fit", "fit_transform", "fit_predict", "partial_fit"):
            object.__setattr__(obj, method, _boom)


@pytest.fixture()
def train_test():
    """Train on 'old years', hold out a drifted 'new year' with flipped signal."""
    X_train, y_train = make_frame(80, flip=False, seed=1)
    X_test, y_test = make_frame(40, flip=True, seed=2)
    return X_train, y_train, X_test, y_test


# ---------------------------------------------------------------------------
# compute_metrics: hand-checked example and sklearn agreement
# ---------------------------------------------------------------------------
def test_compute_metrics_hand_checked_example():
    # y_true = [1,0,1,1,0], y_pred = [1,0,0,1,1]: TP=2, TN=1, FP=1, FN=1.
    m = compute_metrics([1, 0, 1, 1, 0], [1, 0, 0, 1, 1])
    assert set(METRICS) <= set(m)
    assert m["accuracy"] == pytest.approx(3 / 5)
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(2 / 3)
    assert m["f1"] == pytest.approx(2 / 3)


def test_compute_metrics_second_hand_checked_example():
    # TP=1, FP=2, FN=3, TN=2 -> acc 3/8, prec 1/3, rec 1/4, f1 2/7.
    y_true = [1, 1, 1, 1, 0, 0, 0, 0]
    y_pred = [1, 0, 0, 0, 1, 1, 0, 0]
    m = compute_metrics(y_true, y_pred)
    assert m["accuracy"] == pytest.approx(3 / 8)
    assert m["precision"] == pytest.approx(1 / 3)
    assert m["recall"] == pytest.approx(1 / 4)
    assert m["f1"] == pytest.approx(2 / 7)


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_compute_metrics_matches_sklearn_on_random_labels(seed):
    rng = np.random.default_rng(seed)
    y_true = rng.integers(0, 2, size=50)
    y_pred = rng.integers(0, 2, size=50)
    m = compute_metrics(y_true, y_pred)
    for name, expected in sklearn_metrics(y_true, y_pred).items():
        assert m[name] == pytest.approx(expected), name


def test_compute_metrics_accepts_pandas_and_numpy_inputs():
    y_true = [1, 0, 1, 1, 0]
    y_pred = [1, 0, 0, 1, 1]
    ref = compute_metrics(y_true, y_pred)
    for a, b in [
        (np.array(y_true), np.array(y_pred)),
        (pd.Series(y_true), pd.Series(y_pred)),
    ]:
        assert compute_metrics(a, b) == pytest.approx(ref)


def test_compute_metrics_returns_plain_floats_in_unit_interval():
    m = compute_metrics([1, 0, 1, 1, 0], [1, 0, 0, 1, 1])
    for name in METRICS:
        assert isinstance(m[name], float), name
        assert 0.0 <= m[name] <= 1.0, name


def test_malware_is_the_positive_class():
    # Predicting everything as malware: recall for malware is 1, precision is
    # the malware share. If benign (0) were treated as positive, recall would
    # be 0 for "all malware" predictions.
    y_true = [1, 1, 1, 0]
    y_pred = [1, 1, 1, 1]
    m = compute_metrics(y_true, y_pred)
    assert m["recall"] == pytest.approx(1.0)
    assert m["precision"] == pytest.approx(3 / 4)

    # Swapping the labels changes precision and recall as pos_label=1 implies.
    swapped = compute_metrics([1 - v for v in y_true], [1 - v for v in y_pred])
    assert swapped["recall"] == pytest.approx(0.0)
    assert swapped["precision"] == pytest.approx(0.0)
    assert swapped["accuracy"] == pytest.approx(m["accuracy"])


def test_all_wrong_predictions_do_not_crash():
    # No predicted malware at all: precision would be 0/0 -> zero_division=0.
    m = compute_metrics([1, 1, 0, 0], [0, 0, 1, 1])
    assert m["accuracy"] == 0.0
    assert m["precision"] == 0.0
    assert m["recall"] == 0.0
    assert m["f1"] == 0.0
    m = compute_metrics([1, 1, 1], [0, 0, 0])
    assert m["precision"] == 0.0 and m["f1"] == 0.0


def test_compute_metrics_rejects_bad_input():
    with pytest.raises(ValueError):
        compute_metrics([], [])
    with pytest.raises(ValueError):
        compute_metrics([1, 0, 1], [1, 0])


# ---------------------------------------------------------------------------
# confusion_counts
# ---------------------------------------------------------------------------
def test_confusion_counts_hand_checked():
    c = confusion_counts([1, 0, 1, 1, 0], [1, 0, 0, 1, 1])
    assert {k: c[k] for k in CONFUSION} == {"tn": 1, "fp": 1, "fn": 1, "tp": 2}
    for k in CONFUSION:
        assert isinstance(c[k], int), k


def test_confusion_counts_matches_sklearn_and_handles_one_class():
    rng = np.random.default_rng(7)
    y_true = rng.integers(0, 2, size=60)
    y_pred = rng.integers(0, 2, size=60)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    assert confusion_counts(y_true, y_pred) == {"tn": tn, "fp": fp, "fn": fn, "tp": tp}
    # Only one class present: labels=[0, 1] must still give all four counts.
    assert confusion_counts([1, 1, 1], [1, 1, 1]) == {"tn": 0, "fp": 0, "fn": 0, "tp": 3}
    with pytest.raises(ValueError):
        confusion_counts([1, 0], [1])


# ---------------------------------------------------------------------------
# evaluate_overall: held-out split, no fitting, table shape
# ---------------------------------------------------------------------------
def test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns(train_test):
    X_train, y_train, X_test, y_test = train_test
    models = {
        "logistic_regression": fitted_pipeline(X_train, y_train),
        "other_model": fitted_pipeline(X_train.iloc[:60], y_train.iloc[:60]),
    }
    table = evaluate_overall(models, X_test, y_test)
    assert list(table.columns) == OVERALL_COLUMNS
    assert sorted(table["classifier"]) == sorted(models)
    assert len(table) == 2
    for name in METRICS:
        assert table[name].between(0, 1).all(), name
    assert (table[CONFUSION].sum(axis=1) == table["n_rows"]).all()


def test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows(train_test):
    X_train, y_train, X_test, y_test = train_test
    pipe = fitted_pipeline(X_train, y_train)
    row = evaluate_overall({"lr": pipe}, X_test, y_test).iloc[0]

    test_pred = pipe.predict(X_test)
    train_pred = pipe.predict(X_train)
    expected = sklearn_metrics(y_test, test_pred)
    train_acc = accuracy_score(y_train, train_pred)
    # The synthetic held-out year is drifted (signal flipped), so the two
    # scores are far apart; this proves which rows were scored.
    assert abs(train_acc - expected["accuracy"]) > 0.5

    assert row["n_rows"] == len(X_test) != len(X_train)
    for name in METRICS:
        assert row[name] == pytest.approx(expected[name]), name
    tn, fp, fn, tp = confusion_matrix(y_test, test_pred, labels=[0, 1]).ravel()
    assert (row["tn"], row["fp"], row["fn"], row["tp"]) == (tn, fp, fn, tp)


def test_evaluate_overall_does_not_fit(train_test):
    X_train, y_train, X_test, y_test = train_test
    pipe = fitted_pipeline(X_train, y_train)
    scaler_mean = pipe.named_steps["scaler"].mean_.copy()
    coef = pipe.named_steps["model"].coef_.copy()
    forbid_fitting(pipe)

    table = evaluate_overall({"lr": pipe}, X_test, y_test)
    assert len(table) == 1
    # The scaler still holds training-only statistics and the model is unchanged.
    np.testing.assert_array_equal(pipe.named_steps["scaler"].mean_, scaler_mean)
    np.testing.assert_array_equal(pipe.named_steps["model"].coef_, coef)
    assert pipe.named_steps["scaler"].n_samples_seen_ == len(X_train)


def test_evaluate_overall_rejects_bad_input(train_test):
    X_train, y_train, X_test, y_test = train_test
    pipe = fitted_pipeline(X_train, y_train)
    with pytest.raises(ValueError):
        evaluate_overall({}, X_test, y_test)
    with pytest.raises(ValueError):
        evaluate_overall({"lr": pipe}, X_test, y_test.iloc[:-1])


def test_save_table_creates_parent_folder(tmp_path):
    df = pd.DataFrame({"classifier": ["a"], "accuracy": [0.5]})
    path = tmp_path / "nested" / "dir" / "table.csv"
    save_table(df, path)
    pd.testing.assert_frame_equal(pd.read_csv(path), df)


# ---------------------------------------------------------------------------
# run_evaluation (main): the saved table comes from the test split
# ---------------------------------------------------------------------------
def test_run_evaluation_passes_test_split_to_evaluate_overall(train_test, tmp_path, monkeypatch):
    X_train, y_train, X_test, y_test = train_test
    models = {"lr": fitted_pipeline(X_train, y_train)}
    forbid_fitting(models["lr"])

    seen = {}
    real_evaluate = main_module.evaluate_overall

    def spy(models_arg, X_arg, y_arg):
        seen["X"], seen["y"] = X_arg, y_arg
        return real_evaluate(models_arg, X_arg, y_arg)

    monkeypatch.setattr(main_module, "evaluate_overall", spy)
    result = main_module.run_evaluation(models, X_train, y_train, X_test, y_test, tmp_path)

    assert seen["X"] is X_test and seen["y"] is y_test
    saved = pd.read_csv(tmp_path / "step5_overall_metrics.csv")
    assert list(saved.columns) == OVERALL_COLUMNS
    assert saved.loc[0, "n_rows"] == len(X_test)
    expected = sklearn_metrics(y_test, models["lr"].predict(X_test))
    for name in METRICS:
        assert saved.loc[0, name] == pytest.approx(expected[name]), name
        assert result.loc[0, name] == pytest.approx(expected[name]), name


# ---------------------------------------------------------------------------
# Static checks
# ---------------------------------------------------------------------------
def test_metrics_module_has_no_project_imports():
    tree = ast.parse((PROJECT_ROOT / "src" / "metrics.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                pytest.fail("metrics.py uses a relative (project) import")
            names = [node.module or ""]
        else:
            continue
        for name in names:
            assert not name.split(".")[0] == "src", name


def test_evaluation_module_never_fits():
    source = (PROJECT_ROOT / "src" / "evaluation.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    calls = {
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }
    assert not calls & {"fit", "fit_transform", "partial_fit", "fit_predict"}
    assert "train_test_split" not in source


# ---------------------------------------------------------------------------
# Real data (skipped when input_data/ has no CSV files)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def real_data_dir() -> Path:
    """The real input_data/ folder; skips the test if it has no CSV files."""
    if not (REAL_DATA_DIR.is_dir() and any(REAL_DATA_DIR.glob("*.csv"))):
        pytest.skip("input_data/ has no CSV files: unzip input_data.zip into the project root")
    return REAL_DATA_DIR


def test_real_overall_metrics_table(real_data_dir):
    path = PROJECT_ROOT / "results" / "step5_overall_metrics.csv"
    if not path.is_file():
        pytest.skip("results/step5_overall_metrics.csv missing: run python -m src.main first")
    table = pd.read_csv(path)
    assert list(table.columns) == OVERALL_COLUMNS
    real = [c for c in table["classifier"] if "dummy" not in c.lower()]
    assert len(real) >= 2
    # 2017-2018: 18,000 rows each; 2019-2021: 3,000 rows each -> 45,000 held out.
    assert (table["n_rows"] == 45000).all()
    assert (table[CONFUSION].sum(axis=1) == 45000).all()
    # Balanced test set: 22,500 malware and 22,500 benign rows.
    assert ((table["tp"] + table["fn"]) == 22500).all()
    for name in METRICS:
        assert table[name].between(0, 1).all(), name
    real_rows = table[table["classifier"].isin(real)]
    assert (real_rows["accuracy"] > 0.5).all()
    # Metrics agree with the confusion counts stored in the same row.
    for _, r in table.iterrows():
        acc = (r["tp"] + r["tn"]) / r["n_rows"]
        assert r["accuracy"] == pytest.approx(acc, abs=1e-6)
        if r["tp"] + r["fp"] > 0:
            assert r["precision"] == pytest.approx(r["tp"] / (r["tp"] + r["fp"]), abs=1e-6)
        assert r["recall"] == pytest.approx(r["tp"] / (r["tp"] + r["fn"]), abs=1e-6)
