"""Pure-python metrics: unit-testable without numpy/torch.

Conventions: labels y in {0,1} (1 = AI-generated), higher score = more
AI-like, predict positive iff score >= threshold. Source-level (any-view)
scores are the primary endpoint; see ``evaluate.py``.
"""
from __future__ import annotations

import math
import random

from .io_utils import die


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def logit(p: float, eps: float = 1e-9) -> float:
    p = min(max(p, eps), 1.0 - eps)
    return math.log(p / (1.0 - p))


def auc_score(y, s) -> float:
    """Rank AUC with average-rank tie handling."""
    pos = [si for yi, si in zip(y, s) if yi == 1]
    neg = [si for yi, si in zip(y, s) if yi == 0]
    if not pos or not neg:
        return float("nan")
    order = sorted(zip(s, y))
    sorted_s = [v for v, _ in order]
    avg_rank = [0.0] * len(order)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and sorted_s[j + 1] == sorted_s[i]:
            j += 1
        r = (i + j) / 2.0 + 1.0  # 1-based average rank
        for k in range(i, j + 1):
            avg_rank[k] = r
        i = j + 1
    rank_sum_pos = sum(r for (_, yi), r in zip(order, avg_rank) if yi == 1)
    n1, n0 = len(pos), len(neg)
    return (rank_sum_pos - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def tpr_at_fpr(y, s, max_fpr: float):
    """Max TPR over thresholds whose achieved FPR <= max_fpr.

    Returns (tpr, achieved_fpr). Candidate thresholds are distinct scores.
    """
    pos = [si for yi, si in zip(y, s) if yi == 1]
    neg = [si for yi, si in zip(y, s) if yi == 0]
    if not pos or not neg:
        return float("nan"), float("nan")
    best_tpr, best_fpr = 0.0, 0.0
    for thr in sorted(set(s), reverse=True):
        fpr = sum(1 for v in neg if v >= thr) / len(neg)
        if fpr <= max_fpr:
            tpr = sum(1 for v in pos if v >= thr) / len(pos)
            if tpr > best_tpr:
                best_tpr, best_fpr = tpr, fpr
    return best_tpr, best_fpr


def threshold_at_fpr(neg_scores, target_fpr: float) -> float:
    """Smallest threshold with FPR <= target on calibration negatives.

    With n negatives at most floor(target_fpr*n) may pass. Ties at the
    boundary are handled conservatively: the threshold moves above tied
    scores if including them would break the budget.
    """
    if not neg_scores:
        die("threshold_at_fpr: no calibration negatives")
    desc = sorted(neg_scores, reverse=True)
    k = int(math.floor(target_fpr * len(desc)))
    if k >= len(desc):
        return desc[-1]
    thr = desc[k]
    while sum(1 for v in desc if v >= thr) > k:
        higher = [v for v in desc if v > thr]
        if not higher:
            return thr + 1e-9
        thr = min(higher)
        if sum(1 for v in desc if v >= thr) <= k:
            return thr
    return thr


def wilson_ci(k: int, n: int, z: float = 1.959964):
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def paired_bootstrap_diff(units, stat_fn, n_boot: int = 1000, seed: int = 20261213):
    """Source-level paired bootstrap of ``stat_fn(sample)`` (a difference).

    ``units`` are resampling units (source/arm keys); resampling preserves
    pairing because every method is scored on the same resampled units.
    """
    rng = random.Random(seed)
    vals, n = [], len(units)
    for _ in range(n_boot):
        sample = [units[rng.randrange(n)] for _ in range(n)]
        try:
            v = stat_fn(sample)
        except Exception:
            continue
        if v == v:  # not NaN
            vals.append(v)
    if not vals:
        return {"mean": float("nan"), "ci95": [float("nan")] * 2, "n_boot": 0}
    vals.sort()
    return {"mean": sum(vals) / len(vals),
            "ci95": [vals[int(0.025 * len(vals))],
                     vals[min(len(vals) - 1, int(0.975 * len(vals)))]],
            "n_boot": len(vals)}
