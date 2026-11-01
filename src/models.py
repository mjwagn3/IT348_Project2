"""Step 4: Apply Machine Learning Classifiers.

Defines the classifiers and trains each one inside its own
``StandardScaler`` + model ``Pipeline`` (``preprocessing.make_pipeline``).

- ``logistic_regression``: a fast, linear, interpretable baseline that
  benefits from the scaling.
- ``random_forest``: a non-linear ensemble of trees that handles sparse,
  heavy-tailed count features well.

The hyperparameters are fixed (no tuning), so the test years can never
influence them. Training only ever sees the rows passed as ``X_train``;
evaluation on the test years belongs to Steps 5-6.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping

import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.config import RANDOM_STATE
from src.preprocessing import make_pipeline

logger = logging.getLogger(__name__)

# Names of the classifiers (keys of get_classifiers and train_classifiers).
LOGISTIC_REGRESSION = "logistic_regression"
RANDOM_FOREST = "random_forest"
DUMMY = "dummy"

# Name of the attribute that train_classifiers sets on every fitted pipeline:
# the wall-clock seconds of its fit (scaler + model). It is measured once,
# so the log and the Step 4 summary CSV report the same number.
FIT_SECONDS_ATTR = "fit_seconds_"


def get_classifiers(
    random_state: int = RANDOM_STATE,
    include_dummy: bool = False,
) -> dict[str, BaseEstimator]:
    """Return the unfitted classifiers for Step 4, keyed by name.

    Args:
        random_state: seed for every estimator that uses randomness.
        include_dummy: also return a ``DummyClassifier(strategy="most_frequent")``
            as a reference floor. It is not one of the two real classifiers.

    ``class_weight="balanced"`` has no effect on the balanced default split,
    but keeps the models correct if a Step 7 training window is imbalanced.
    """
    classifiers: dict[str, BaseEstimator] = {
        # Linear baseline. lbfgs with L2 (C=1.0) on standardized features;
        # max_iter=1000 leaves room for convergence on 1,848 features.
        LOGISTIC_REGRESSION: LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=random_state,
        ),
        # Non-linear ensemble: 100 fully grown trees, all CPU cores.
        RANDOM_FOREST: RandomForestClassifier(
            n_estimators=100,
            class_weight="balanced",
            n_jobs=-1,
            random_state=random_state,
        ),
    }
    if include_dummy:
        # Reference floor only (always predicts the most frequent class).
        classifiers[DUMMY] = DummyClassifier(strategy="most_frequent")
    return classifiers


def train_classifiers(
    classifiers: Mapping[str, BaseEstimator],
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> dict[str, Pipeline]:
    """Fit one ``StandardScaler`` + classifier pipeline per classifier.

    Each classifier is cloned into a new pipeline (``make_pipeline``), so the
    estimators in ``classifiers`` stay unfitted and no two pipelines share a
    scaler. ``fit`` is called only with ``X_train``/``y_train`` (leakage
    guard 3). The fit time of each pipeline is measured once, logged, and
    attached to the pipeline as ``FIT_SECONDS_ATTR`` (``fit_seconds_``), so
    callers can report it without timing the fit again.

    Returns:
        The fitted pipelines, keyed by the same names as ``classifiers``.

    Raises:
        ValueError: if ``classifiers`` is empty or ``X_train`` and ``y_train``
            have different lengths.
    """
    if not classifiers:
        raise ValueError("classifiers must not be empty")
    if len(X_train) != len(y_train):
        raise ValueError(
            f"X_train has {len(X_train)} rows but y_train has {len(y_train)}"
        )

    fitted: dict[str, Pipeline] = {}
    for name, classifier in classifiers.items():
        # New pipeline (unfitted scaler + clone of the classifier), fitted on
        # the training rows only.
        pipeline = make_pipeline(classifier)
        start = time.perf_counter()
        pipeline.fit(X_train, y_train)
        elapsed = time.perf_counter() - start
        logger.info(
            "Step 4: trained %s on %d rows x %d features in %.1f s",
            name, X_train.shape[0], X_train.shape[1], elapsed,
        )
        setattr(pipeline, FIT_SECONDS_ATTR, elapsed)
        fitted[name] = pipeline
    return fitted
