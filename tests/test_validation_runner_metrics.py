from __future__ import annotations

import warnings

import numpy as np
from sklearn.metrics import balanced_accuracy_score

from ztf_classifier.validation.runner import _balanced_accuracy


def test_single_class_balanced_accuracy_is_warning_free_and_unchanged() -> None:
    y_true = np.asarray(["AGN", "AGN", "AGN"])
    y_pred = np.asarray(["AGN", "AGN", "SN"])

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        actual = _balanced_accuracy(y_true, y_pred)

    assert actual == balanced_accuracy_score(y_true, y_pred)
    assert not caught


def test_multiclass_balanced_accuracy_matches_scikit_learn() -> None:
    y_true = np.asarray(["AGN", "AGN", "SN", "SN", "Variable", "Variable"])
    y_pred = np.asarray(["AGN", "SN", "SN", "SN", "Variable", "AGN"])

    assert _balanced_accuracy(y_true, y_pred) == balanced_accuracy_score(y_true, y_pred)
