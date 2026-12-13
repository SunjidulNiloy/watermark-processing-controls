"""Synthetic unit tests: no downloads, no torch/numpy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiwstudy.q1.metrics import (auc_score, paired_bootstrap_diff,
                                 threshold_at_fpr, tpr_at_fpr, wilson_ci)


def test_auc_known_values_and_ties():
    assert abs(auc_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) - 0.75) < 1e-9
    assert auc_score([0, 1], [0.0, 1.0]) == 1.0
    assert auc_score([0, 1], [1.0, 0.0]) == 0.0
    assert auc_score([0, 1], [0.5, 0.5]) == 0.5


def test_tpr_at_fpr_respects_budget():
    tpr, fpr = tpr_at_fpr([0] * 20 + [1] * 20,
                          [i / 100 for i in range(20)] + [0.9] * 20, 0.05)
    assert tpr == 1.0 and fpr <= 0.05


def test_threshold_at_fpr_budget_and_ties():
    thr = threshold_at_fpr([float(i) for i in range(100)], 0.05)
    assert sum(1 for i in range(100) if i >= thr) <= 5
    thr = threshold_at_fpr([1.0] * 50 + [0.0] * 50, 0.05)
    assert sum(1 for v in [1.0] * 50 + [0.0] * 50 if v >= thr) <= 5


def test_wilson_ci_brackets_rate():
    lo, hi = wilson_ci(5, 100)
    assert 0.0 <= lo < 0.05 < hi <= 1.0
    lo, hi = wilson_ci(0, 100)
    assert lo == 0.0 and hi > 0.0


def test_paired_bootstrap_centred_on_zero():
    boot = paired_bootstrap_diff(list(range(50)),
                                 lambda s: sum(s) / len(s) - 24.5, n_boot=200)
    assert boot["ci95"][0] < 0 < boot["ci95"][1]
    assert boot["n_boot"] == 200
