"""Step 7: Sustainable ML Approach.

Compares a model that is never updated with models that keep learning as
new years of data arrive:

- ``static``: trained once on the initial years (2014-2016), never updated
  (the Step 6 baseline).
- ``retrain_expanding``: before each eval year ``Y``, a new pipeline (new
  scaler + new model) is fitted on every year from ``first_train_year`` to
  ``Y - 1`` (periodic retraining, expanding window).
- ``retrain_window3``: the same, but only on the last 3 years before ``Y``
  (periodic retraining, sliding window).
- ``incremental``: an ``SGDClassifier`` (log loss) updated with
  ``partial_fit`` after each year has been scored (adaptive / incremental
  learning). Its ``StandardScaler`` is fitted on the initial years only and
  then frozen. Its never-updated twin is reported as ``static`` with
  ``classifier="sgd"``.

Leakage guard 8 (PLAN.md): a model scored on year ``Y`` has only been fitted,
scaled or ``partial_fit`` on years ``< Y``. ``assert_trained_before`` runs
before every evaluation.
"""

from __future__ import annotations

import copy
import logging
import time
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler

from src.config import LABEL_MAP, RANDOM_STATE, YEAR_COLUMN
from src.metrics import METRIC_NAMES, compute_metrics
from src.preprocessing import format_years, make_pipeline, split_features_target

logger = logging.getLogger(__name__)

# Sliding-window size (in years) used by ``main`` for periodic retraining.
# Defined only here (review comment 5); ``main`` imports it.
RETRAIN_WINDOW = 3

# Prefix of every sliding-window approach name: ``retrain_window<k>``.
RETRAIN_WINDOW_PREFIX = "retrain_window"


def retrain_window_name(window: int) -> str:
    """Approach name of sliding-window retraining with ``window`` years."""
    return f"{RETRAIN_WINDOW_PREFIX}{int(window)}"


# Approach names (the ``approach`` column), in report order.
STATIC = "static"
RETRAIN_EXPANDING = "retrain_expanding"
RETRAIN_WINDOW3 = retrain_window_name(RETRAIN_WINDOW)  # name kept for imports
INCREMENTAL = "incremental"
APPROACH_ORDER = (STATIC, RETRAIN_EXPANDING, RETRAIN_WINDOW3, INCREMENTAL)

# Classifier name of the incremental learner (and of its static baseline).
SGD = "sgd"

# Column order of every Step 7 result table.
RESULT_COLUMNS = (
    "approach", "classifier", "eval_year", "train_years",
    "n_train_rows", "n_eval_rows", *METRIC_NAMES,
)

# Column order of the per-fit runtime records (the optional ``timings`` list).
TIMING_COLUMNS = (
    "approach", "classifier", "eval_year", "train_years", "n_train_rows", "fit_seconds",
)


def assert_trained_before(train_years: Iterable[int], eval_year: int) -> None:
    """Check that a model scored on ``eval_year`` saw only earlier years.

    Leakage guard 8 (R4).

    Raises:
        ValueError: if ``train_years`` is empty or
            ``max(train_years) >= eval_year``.
    """
    years = {int(y) for y in train_years}
    if not years:
        raise ValueError("train_years must not be empty")
    if max(years) >= int(eval_year):
        raise ValueError(
            f"Model trained on year {max(years)} cannot be evaluated on "
            f"{int(eval_year)}: only years before the eval year are allowed"
        )


# --- Helpers -----------------------------------------------------------------

def _year_inputs(df: pd.DataFrame, years: Iterable[int]) -> dict[int, tuple[pd.DataFrame, pd.Series]]:
    """Build ``X, y`` once per requested year (float32 features, 0/1 labels).

    Raises:
        ValueError: if ``df`` has no ``year`` column or a requested year has
            no rows.
    """
    if YEAR_COLUMN not in df.columns:
        raise ValueError(f"df has no {YEAR_COLUMN!r} column")
    wanted = sorted({int(y) for y in years})
    present = {int(y) for y in df[YEAR_COLUMN].unique()}
    missing = [y for y in wanted if y not in present]
    if missing:
        raise ValueError(f"Requested year(s) {missing} have no rows in df")
    return {
        year: split_features_target(df.loc[df[YEAR_COLUMN] == year])
        for year in wanted
    }


def _stack(inputs: Mapping[int, tuple[pd.DataFrame, pd.Series]], years: Sequence[int]) -> tuple[pd.DataFrame, pd.Series]:
    """Concatenate the ``X, y`` of ``years`` in ascending year order."""
    ordered = sorted(int(y) for y in years)
    if len(ordered) == 1:
        return inputs[ordered[0]]
    X = pd.concat([inputs[y][0] for y in ordered])
    y = pd.concat([inputs[y][1] for y in ordered])
    return X, y


def _result_row(
    approach: str,
    classifier: str,
    eval_year: int,
    train_years: Sequence[int],
    n_train_rows: int,
    y_true: pd.Series,
    y_pred: np.ndarray,
) -> dict:
    """One row of a Step 7 result table (see ``RESULT_COLUMNS``)."""
    return {
        "approach": approach,
        "classifier": classifier,
        "eval_year": int(eval_year),
        "train_years": format_years(train_years),
        "n_train_rows": int(n_train_rows),
        "n_eval_rows": int(len(y_true)),
        **compute_metrics(y_true, y_pred),
    }


def _record_timing(
    timings: list[dict] | None,
    approach: str,
    classifier: str,
    eval_year: int | None,
    train_years: Sequence[int],
    n_train_rows: int,
    seconds: float,
) -> None:
    """Append one fit's runtime to ``timings`` (if a list was given) and log it."""
    logger.info(
        "Step 7: %s %s fitted on %s (%d rows) in %.1f s%s",
        approach, classifier, format_years(train_years), n_train_rows, seconds,
        f" for eval year {eval_year}" if eval_year is not None else "",
    )
    if timings is not None:
        timings.append({
            "approach": approach,
            "classifier": classifier,
            "eval_year": eval_year,
            "train_years": format_years(train_years),
            "n_train_rows": int(n_train_rows),
            "fit_seconds": float(seconds),
        })


def _check_classifiers(classifiers: Mapping[str, BaseEstimator]) -> None:
    if not classifiers:
        raise ValueError("classifiers must not be empty")


def _check_eval_years(eval_years: Sequence[int]) -> list[int]:
    years = sorted({int(y) for y in eval_years})
    if not years:
        raise ValueError("eval_years must not be empty")
    return years


def check_consecutive_years(years: Sequence[int], first: int, name: str) -> None:
    """Raise ``ValueError`` unless ``years`` is ``first, first+1, ...`` with no gap.

    Used for the incremental learner (review comment 1): it only learns from
    the eval years it has scored, so a gap (e.g. eval years 2018 and 2020
    after 2014-2016) would hide 2017 and 2019 from it while the retrained
    models see them, and the comparison would no longer be fair.
    """
    ordered = sorted(int(y) for y in years)
    expected = list(range(int(first), int(first) + len(ordered)))
    if ordered != expected:
        raise ValueError(
            f"{name} must be consecutive years starting at {int(first)} "
            f"(expected {expected}, got {ordered})"
        )


# --- Approaches --------------------------------------------------------------

def static_evaluation(
    df: pd.DataFrame,
    classifiers: Mapping[str, BaseEstimator],
    train_years: Sequence[int],
    eval_years: Sequence[int],
    timings: list[dict] | None = None,
) -> pd.DataFrame:
    """Fit each classifier once on ``train_years`` and score every eval year.

    This is the never-updated model: one ``make_pipeline(clf)`` per
    classifier, fitted once, then only ``predict`` on each eval year.

    Returns:
        One row per (classifier, eval year) with ``RESULT_COLUMNS``.

    Raises:
        ValueError: if ``classifiers`` or a year list is empty, a year has no
            rows, or an eval year is not after every training year (guard 8).
    """
    _check_classifiers(classifiers)
    train = sorted({int(y) for y in train_years})
    evals = _check_eval_years(eval_years)
    if not train:
        raise ValueError("train_years must not be empty")
    # Check guard 8 for every eval year before any work is done.
    for year in evals:
        assert_trained_before(train, year)

    inputs = _year_inputs(df, [*train, *evals])
    X_train, y_train = _stack(inputs, train)

    rows = []
    for name, classifier in classifiers.items():
        # 1. Fit once on the initial years only (new scaler + model).
        pipeline = make_pipeline(classifier)
        start = time.perf_counter()
        pipeline.fit(X_train, y_train)
        _record_timing(timings, STATIC, name, None, train, len(y_train),
                       time.perf_counter() - start)
        # 2. Score each later year with predict only; the model never changes.
        for year in evals:
            assert_trained_before(train, year)
            X_eval, y_eval = inputs[year]
            rows.append(_result_row(STATIC, name, year, train, len(y_train),
                                    y_eval, pipeline.predict(X_eval)))
    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS))


def periodic_retraining(
    df: pd.DataFrame,
    classifiers: Mapping[str, BaseEstimator],
    eval_years: Sequence[int],
    first_train_year: int = 2014,
    window: int | None = None,
    timings: list[dict] | None = None,
) -> pd.DataFrame:
    """Retrain a new pipeline before each eval year on the years before it.

    For eval year ``Y`` the training years are ``first_train_year .. Y-1``
    (expanding window, ``window=None``, approach ``retrain_expanding``) or
    only the last ``window`` of those years (sliding window, approach
    ``retrain_window<window>``). Each retraining builds a new scaler and a
    new model with ``make_pipeline``, so nothing carries over between years.

    Returns:
        One row per (classifier, eval year) with ``RESULT_COLUMNS``.

    Raises:
        ValueError: if ``classifiers`` or ``eval_years`` is empty, ``window``
            is below 1, an eval year has no earlier training year, a year has
            no rows, or guard 8 fails.
    """
    _check_classifiers(classifiers)
    evals = _check_eval_years(eval_years)
    if window is not None and int(window) < 1:
        raise ValueError(f"window must be at least 1, got {window}")
    approach = RETRAIN_EXPANDING if window is None else retrain_window_name(window)

    # 1. Work out the training years of every eval year first.
    plan: dict[int, list[int]] = {}
    for year in evals:
        start_year = int(first_train_year) if window is None else max(
            int(first_train_year), year - int(window)
        )
        train = list(range(start_year, year))
        assert_trained_before(train, year)  # also rejects an empty window
        plan[year] = train

    all_years = {y for train in plan.values() for y in train} | set(evals)
    inputs = _year_inputs(df, all_years)

    rows = []
    for year in evals:
        train = plan[year]
        X_train, y_train = _stack(inputs, train)
        X_eval, y_eval = inputs[year]
        for name, classifier in classifiers.items():
            # 2. A new pipeline fitted only on the years before Y (guard 8).
            assert_trained_before(train, year)
            pipeline = make_pipeline(classifier)
            start = time.perf_counter()
            pipeline.fit(X_train, y_train)
            _record_timing(timings, approach, name, year, train, len(y_train),
                           time.perf_counter() - start)
            # 3. Score Y with predict only.
            rows.append(_result_row(approach, name, year, train, len(y_train),
                                    y_eval, pipeline.predict(X_eval)))
        del X_train, y_train
    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS))


def incremental_learning(
    df: pd.DataFrame,
    initial_train_years: Sequence[int],
    eval_years: Sequence[int],
    random_state: int = RANDOM_STATE,
    timings: list[dict] | None = None,
) -> pd.DataFrame:
    """Incremental SGD learner vs. the same learner never updated.

    1. The ``StandardScaler`` is ``partial_fit`` on every initial year, then
       ``SGDClassifier(loss="log_loss")`` is ``partial_fit`` on each initial
       year in order. The scaler is then **frozen**: it is never updated on
       an eval year (review comment 3), so old weights are never applied to
       inputs scaled in a new way. Each file is one class, so the rows of a year are
       permuted **within that year** (``np.random.default_rng(random_state)``)
       before ``partial_fit``; years are never mixed.
    2. A copy of the SGD model is the never-updated baseline
       (``static``/``sgd``); it shares the frozen scaler.
    3. For each eval year ``Y`` (ascending) both models are scored on ``Y``
       first; only then is the incremental SGD model updated with
       ``partial_fit`` on ``Y`` (the scaler stays as it is). There is no update after the last eval
       year, because no later year would be scored with it.

    ``class_weight`` is not used: ``partial_fit`` does not support
    ``"balanced"`` (every year here is balanced anyway).

    Returns:
        Rows for ``incremental``/``sgd`` and ``static``/``sgd``, one per eval
        year each, with ``RESULT_COLUMNS``.

    Raises:
        ValueError: if a year list is empty, a year has no rows, guard 8
            fails for an eval year, or the initial and eval years are not
            one consecutive sequence of years (no gap).
    """
    initial = sorted({int(y) for y in initial_train_years})
    evals = _check_eval_years(eval_years)
    if not initial:
        raise ValueError("initial_train_years must not be empty")
    for year in evals:
        assert_trained_before(initial, year)
    # The learner only learns from years it has scored, so the initial years
    # and the eval years must form one gap-free sequence (review comment 1).
    check_consecutive_years(initial, initial[0], "initial_train_years")
    check_consecutive_years(evals, initial[-1] + 1, "eval_years")

    inputs = _year_inputs(df, [*initial, *evals])
    rng = np.random.default_rng(random_state)
    classes = np.array(sorted(LABEL_MAP.values()))

    def permuted(year: int) -> tuple[pd.DataFrame, pd.Series]:
        # Shuffle only inside one already-allowed training year (guard 4
        # exception in PLAN.md), so SGD does not see a block of one class.
        X, y = inputs[year]
        order = rng.permutation(len(y))
        return X.iloc[order], y.iloc[order]

    # 1. Initial training on the initial years only.
    scaler = StandardScaler()
    model = SGDClassifier(loss="log_loss", random_state=random_state)
    start = time.perf_counter()
    for year in initial:
        scaler.partial_fit(inputs[year][0])
    for year in initial:
        X, y = permuted(year)
        model.partial_fit(scaler.transform(X), y, classes=classes)
    n_initial = sum(len(inputs[y][1]) for y in initial)
    _record_timing(timings, STATIC, SGD, None, initial, n_initial,
                   time.perf_counter() - start)

    # 2. The never-updated baseline is a frozen copy of the initial model.
    # The scaler is frozen from here on (review comment 3), so both models
    # use exactly the same scaling, fitted on the initial years only.
    static_model = copy.deepcopy(model)

    static_rows: list[dict] = []
    incremental_rows: list[dict] = []
    seen = list(initial)
    n_seen = n_initial
    for year in evals:
        X_eval, y_eval = inputs[year]
        # 3a. Score Y before the learner has seen any row of Y (guard 8).
        assert_trained_before(seen, year)
        incremental_rows.append(_result_row(INCREMENTAL, SGD, year, seen, n_seen, y_eval,
                                model.predict(scaler.transform(X_eval))))
        assert_trained_before(initial, year)
        static_rows.append(_result_row(STATIC, SGD, year, initial, n_initial, y_eval,
                                static_model.predict(scaler.transform(X_eval))))
        # 3b. Only now update the SGD model on Y (the scaler stays frozen,
        # review comment 3). After the last eval year no later year is
        # scored, so that update would never be used; it is skipped so the
        # runtime table counts only needed updates (review comment 2).
        if year == evals[-1]:
            break
        start = time.perf_counter()
        X, y = permuted(year)
        model.partial_fit(scaler.transform(X), y)
        seen.append(year)
        n_seen += len(y_eval)
        _record_timing(timings, INCREMENTAL, SGD, year, [year], len(y_eval),
                       time.perf_counter() - start)

    # Static baseline rows first, then the incremental rows (approach order).
    return pd.DataFrame(static_rows + incremental_rows, columns=list(RESULT_COLUMNS))


# --- Comparison tables -------------------------------------------------------

def _approach_key(approach: str) -> str:
    """Map any ``retrain_window<k>`` to the sliding-window slot (comment 5)."""
    suffix = approach[len(RETRAIN_WINDOW_PREFIX):]
    if approach.startswith(RETRAIN_WINDOW_PREFIX) and suffix.isdigit():
        return RETRAIN_WINDOW3
    return approach


def _approach_rank(approach: str) -> int:
    key = _approach_key(approach)
    return APPROACH_ORDER.index(key) if key in APPROACH_ORDER else len(APPROACH_ORDER)


def compare_approaches(results: pd.DataFrame) -> pd.DataFrame:
    """Wide accuracy table: eval years x ``"<approach>/<classifier>"``.

    The last row, ``"mean"``, is the unweighted mean accuracy over the eval
    years (each year counts once, whatever its size).

    Raises:
        ValueError: if a needed column is missing or an (approach,
            classifier, eval_year) row is duplicated.
    """
    needed = ("approach", "classifier", "eval_year", "accuracy")
    missing = [c for c in needed if c not in results.columns]
    if missing:
        raise ValueError(f"results is missing column(s) {missing}")
    if results.duplicated(["approach", "classifier", "eval_year"]).any():
        raise ValueError("results has duplicate (approach, classifier, eval_year) rows")

    data = results.assign(series=results["approach"] + "/" + results["classifier"])
    table = data.pivot(index="eval_year", columns="series", values="accuracy").sort_index()
    # Approach order first, then the classifiers in the order they appear.
    classifier_order = list(pd.unique(results["classifier"]))
    pairs = data[["approach", "classifier", "series"]].drop_duplicates()
    pairs = pairs.assign(
        a=pairs["approach"].map(_approach_rank),
        c=pairs["classifier"].map(classifier_order.index),
    ).sort_values(["a", "c"])
    table = table[list(pairs["series"])]
    table.columns.name = None
    table.index = table.index.astype(object)
    table.loc["mean"] = table.mean(axis=0)
    table.index.name = "eval_year"
    return table


def accuracy_gain_vs_static(results: pd.DataFrame) -> pd.DataFrame:
    """Accuracy of every updated approach minus the static model's accuracy.

    The reference is the ``static`` row of the **same classifier** and eval
    year (``sgd`` incremental vs. ``sgd`` static, and so on).

    Returns:
        Columns ``approach``, ``classifier``, ``eval_year``, ``accuracy``,
        ``static_accuracy``, ``gain``; static rows are left out.

    Raises:
        ValueError: if an updated row has no matching static row.
    """
    static = results.loc[results["approach"] == STATIC,
                         ["classifier", "eval_year", "accuracy"]]
    static = static.rename(columns={"accuracy": "static_accuracy"})
    updated = results.loc[results["approach"] != STATIC,
                          ["approach", "classifier", "eval_year", "accuracy"]]
    merged = updated.merge(static, on=["classifier", "eval_year"], how="left")
    if merged["static_accuracy"].isna().any():
        bad = merged.loc[merged["static_accuracy"].isna(), ["approach", "classifier", "eval_year"]]
        raise ValueError(f"No static row for: {bad.to_dict('records')}")
    merged["gain"] = merged["accuracy"] - merged["static_accuracy"]
    return merged.reset_index(drop=True)


def summarize_timings(timings: Sequence[Mapping]) -> pd.DataFrame:
    """Total fit cost per (approach, classifier).

    Returns:
        Columns ``approach``, ``classifier``, ``n_fits``, ``rows_fitted``
        (rows passed to fit/partial_fit, summed) and ``fit_seconds``.
    """
    columns = ["approach", "classifier", "n_fits", "rows_fitted", "fit_seconds"]
    if not timings:
        return pd.DataFrame(columns=columns)
    data = pd.DataFrame(list(timings), columns=list(TIMING_COLUMNS))
    summary = (
        data.groupby(["approach", "classifier"], sort=False)
        .agg(n_fits=("fit_seconds", "size"), rows_fitted=("n_train_rows", "sum"),
             fit_seconds=("fit_seconds", "sum"))
        .reset_index()
    )
    return summary[columns]


# --- Figure ------------------------------------------------------------------

# One fixed color and marker per approach (the Step 6 palette), never cycled,
# so an approach looks the same in every panel. Any ``retrain_window<k>``
# uses the sliding-window style (looked up through ``_approach_key``).
_APPROACH_STYLE = {
    STATIC: ("#2a78d6", "o"),
    RETRAIN_EXPANDING: ("#eb6834", "s"),
    RETRAIN_WINDOW3: ("#1baf7a", "^"),
    INCREMENTAL: ("#eda100", "D"),
}


# Smallest vertical gap (in accuracy units) between two end-of-line labels.
_LABEL_GAP = 0.022


def plot_sustainable_accuracy(results: pd.DataFrame, path: Path, title: str) -> None:
    """Save accuracy per eval year: one panel per classifier, one line per approach.

    Drawn like the Step 6 figure (explicit ``Figure`` + Agg canvas, so the
    global matplotlib backend is not changed; dashed 0.5 reference line).

    Raises:
        ValueError: if ``results`` is empty or has an unknown approach.
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    if results.empty:
        raise ValueError("results must not be empty")
    unknown = sorted(a for a in set(results["approach"])
                     if _approach_key(a) not in _APPROACH_STYLE)
    if unknown:
        raise ValueError(f"No style for approach(es) {unknown}")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    classifiers = list(pd.unique(results["classifier"]))
    years = sorted(int(y) for y in results["eval_year"].unique())
    lowest = float(results["accuracy"].min())
    # Shared y range; the end-of-line labels are kept inside it (comment 8).
    y_low, y_high = min(0.45, lowest - 0.03), 1.02

    fig = Figure(figsize=(4.2 * len(classifiers), 4.4))
    FigureCanvasAgg(fig)
    axes = fig.subplots(1, len(classifiers), sharey=True, squeeze=False)[0]
    for ax, name in zip(axes, classifiers):
        part = results[results["classifier"] == name]
        end_labels: list[tuple[float, int, str]] = []
        for approach in sorted(pd.unique(part["approach"]), key=_approach_rank):
            rows = part[part["approach"] == approach].sort_values("eval_year")
            color, marker = _APPROACH_STYLE[_approach_key(approach)]
            ax.plot(rows["eval_year"], rows["accuracy"], color=color, marker=marker,
                    linewidth=2, markersize=7, label=approach)
            last = rows.iloc[-1]
            end_labels.append((float(last["accuracy"]), int(last["eval_year"]), color))
        # Direct labels on the last year only (not on every point), pushed
        # apart so close values (e.g. 0.939 and 0.931) do not overlap. Each
        # label has its line's color, so a pushed label still shows which
        # approach it belongs to (review comment 8).
        ordered = sorted(end_labels, key=lambda item: item[0], reverse=True)
        placed: list[float] = []
        for value, _, _ in ordered:
            placed.append(value if not placed else min(value, placed[-1] - _LABEL_GAP))
        # If the stack was pushed below the axis, lift all of it back inside,
        # then clamp every label to the visible range (review comment 8).
        floor, ceiling = y_low + 0.01, y_high - 0.01
        if placed and placed[-1] < floor:
            placed = [y + (floor - placed[-1]) for y in placed]
        placed = [min(max(y, floor), ceiling) for y in placed]
        for (value, year, color), y_text in zip(ordered, placed):
            ax.text(year + 0.12, y_text, f"{value:.3f}", fontsize=8,
                    color=color, fontweight="bold", ha="left", va="center")
        ax.axhline(0.5, color="#999999", linewidth=1, linestyle="--")
        ax.text(years[0], 0.49, "always one class (0.5)", fontsize=8,
                color="#666666", ha="left", va="top")
        ax.set_xticks(years, labels=[str(y) for y in years])
        ax.set_xlim(years[0] - 0.4, years[-1] + 0.8)
        ax.set_xlabel("Eval year")
        ax.set_title(name, fontsize=10)
        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Accuracy")
    axes[0].set_ylim(y_low, y_high)
    fig.suptitle(title, fontsize=10)
    # One shared legend below the panels (colors are fixed per approach), so
    # it never covers a line or the 0.5 reference text.
    handles = {}
    for ax in axes:
        for handle, label in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(label, handle)
    fig.legend(handles.values(), handles.keys(), loc="lower center",
               ncol=len(handles), frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path, dpi=120)
    logger.info("Saved %s", path)
