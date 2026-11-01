"""Step 5: metric functions for binary malware classification.

Pure functions with no project imports (PLAN.md, P2), so Steps 5, 6 and 7
all compute the metrics the same way. Malware (1) is the positive class.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Malware is the positive class (AGENTS.md: benign = 0, malware = 1). Kept
# here instead of importing config.POSITIVE_LABEL, so this module has no
# project imports.
POSITIVE_LABEL = 1
LABELS = (0, 1)

# Column order of the metric tables written by Steps 5-7.
METRIC_NAMES = ("accuracy", "precision", "recall", "f1")
CONFUSION_NAMES = ("tn", "fp", "fn", "tp")


def compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]:
    """Return accuracy, precision, recall and F1 with malware (1) as positive.

    Accuracy is the primary metric (AGENTS.md). Precision, recall and F1 use
    ``pos_label=1`` and ``zero_division=0``, so a model that never predicts
    malware gets 0 instead of a warning or a crash.

    Raises:
        ValueError: if ``y_true`` and ``y_pred`` are empty, differ in length
            or contain a label outside {0, 1}.
    """
    _check_lengths(y_true, y_pred)
    _check_labels(y_true, y_pred)
    # Binary metrics for the malware class only (average="binary").
    kwargs = {"pos_label": POSITIVE_LABEL, "zero_division": 0}
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, **kwargs)),
        "recall": float(recall_score(y_true, y_pred, **kwargs)),
        "f1": float(f1_score(y_true, y_pred, **kwargs)),
    }


def confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]:
    """Return the confusion-matrix counts ``tn``, ``fp``, ``fn``, ``tp``.

    ``labels=[0, 1]`` fixes the order, so the result is always 2 x 2 even if
    only one class appears in ``y_true`` or ``y_pred``.

    Raises:
        ValueError: if ``y_true`` and ``y_pred`` are empty, differ in length
            or contain a label outside {0, 1}.
    """
    _check_lengths(y_true, y_pred)
    # Labels outside {0, 1} would be silently dropped by labels=[0, 1], so
    # the four counts would no longer add up to the number of rows.
    _check_labels(y_true, y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=list(LABELS)).ravel()
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}


def _check_lengths(y_true: ArrayLike, y_pred: ArrayLike) -> None:
    """Raise ValueError if the label arrays are empty or differ in length."""
    n_true, n_pred = len(y_true), len(y_pred)  # type: ignore[arg-type]
    if n_true == 0:
        raise ValueError("y_true must not be empty")
    if n_true != n_pred:
        raise ValueError(f"y_true has {n_true} labels but y_pred has {n_pred}")


def _check_labels(y_true: ArrayLike, y_pred: ArrayLike) -> None:
    """Raise ValueError if ``y_true`` or ``y_pred`` has a label outside {0, 1}."""
    for name, values in (("y_true", y_true), ("y_pred", y_pred)):
        unexpected = set(np.unique(np.asarray(values)).tolist()) - set(LABELS)
        if unexpected:
            raise ValueError(
                f"{name} contains labels outside {set(LABELS)}: "
                f"{sorted(map(repr, unexpected))}"
            )
