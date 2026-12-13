"""Gate v2, learned rescue, fusion baselines and the logistic fitter.

The paper's original psi-gamma gate closed form is missing from all records
(original data deleted 13 Dec 2026). Gate v2 below is a labelled REPLACEMENT
with an explicit closed form; paper text must describe gate v2, not the
missing original gate:

    w(a) = clip((|2a-1| - delta) / (1 - delta), 0, 1) ** gamma
    F    = sigmoid(b0 + b1*zp + b2*(2a-1))     (static fusion, fit split)
    zg   = (1-w(a))*zp + w(a)*logit(F)          (gated score, logit space)

where zp is the detector (UniversalFakeDetect) logit and a is decoded
payload bit agreement in [0,1]. delta/gamma are tuned on the tune split only.

Rescue: bounded positive correction zp + B * p_rescue, where p_rescue is a
logistic model on decoder features (fit split) and B is tuned (tune split).

Baselines: ufd_only, static_fusion, tuned_confidence_union
(zp + B*max(0,2a-1)), complete_message_union (score 2 on exact payload +
present + schema==BCH_5, else sigmoid(zp)).
"""
from __future__ import annotations

import math

from .io_utils import die
from .metrics import logit, sigmoid


def gate_weight(a: float, delta: float, gamma: float) -> float:
    """Replacement gate v2 weight: 0 in the dead zone around a=0.5."""
    x = (abs(2.0 * a - 1.0) - delta) / max(1.0 - delta, 1e-9)
    x = min(max(x, 0.0), 1.0)
    return x ** gamma


def payload_agreement(decoded: str, expected: str) -> float:
    """Bit agreement over 7-bit ASCII of the expected payload.

    An empty decode carries no information and returns chance level 0.5,
    which keeps the gate closed.
    """
    if not decoded:
        return 0.5
    dec = (decoded + "\x00" * len(expected))[:len(expected)]
    agree = total = 0
    for dc, ec in zip(dec, expected):
        for b in range(7):
            total += 1
            if ((ord(dc) >> b) & 1) == ((ord(ec) >> b) & 1):
                agree += 1
    return agree / total


def fit_logistic(X, y, l2: float = 1.0, epochs: int = 300, lr: float = 0.5):
    """Small L2 logistic regression (full-batch GD, standardised features).

    Pure python by design: the fitted models stay inspectable and the unit
    tests need no numpy/torch. Returns dict(w, b, mean, std).
    """
    n, d = len(X), len(X[0])
    mean = [sum(row[j] for row in X) / n for j in range(d)]
    std = []
    for j in range(d):
        var = sum((row[j] - mean[j]) ** 2 for row in X) / n
        std.append(math.sqrt(var) or 1.0)
    Z = [[(row[j] - mean[j]) / std[j] for j in range(d)] for row in X]
    w, b = [0.0] * d, 0.0
    for _ in range(epochs):
        gw, gb = [0.0] * d, 0.0
        for zi, yi in zip(Z, y):
            p = sigmoid(sum(wj * zj for wj, zj in zip(w, zi)) + b)
            err = p - yi
            for j in range(d):
                gw[j] += err * zi[j]
            gb += err
        for j in range(d):
            w[j] -= lr * (gw[j] / n + l2 * w[j] / n)
        b -= lr * gb / n
    return {"w": w, "b": b, "mean": mean, "std": std}


def predict_logistic(model, x) -> float:
    z = [(x[j] - model["mean"][j]) / model["std"][j] for j in range(len(x))]
    return sigmoid(sum(wj * zj for wj, zj in zip(model["w"], z)) + model["b"])


def decoder_features(row) -> list:
    """Rescue features from one raw-score row (see docs/results-schema.md)."""
    a = float(row["agreement"])
    return [a, max(0.0, 2 * a - 1), float(row["present"]), float(row["exact"]),
            1.0 if str(row["schema"]) == "1" else 0.0,
            a * a, float(row["ufd_logit"]) * max(0.0, 2 * a - 1)]


class MethodScorer:
    """Scores raw rows under every method, given fitted/tuned parameters."""

    def __init__(self, static_model, rescue_model, delta, gamma,
                 confidence_B, rescue_B):
        self.static_model = static_model
        self.rescue_model = rescue_model
        self.delta, self.gamma = delta, gamma
        self.confidence_B, self.rescue_B = confidence_B, rescue_B

    def static_logit(self, row) -> float:
        p = predict_logistic(
            self.static_model,
            [float(row["ufd_logit"]), 2 * float(row["agreement"]) - 1])
        return logit(p)

    def score(self, method: str, row) -> float:
        zp, a = float(row["ufd_logit"]), float(row["agreement"])
        if method == "ufd_only":
            return zp
        if method == "static_fusion":
            return self.static_logit(row)
        if method == "tuned_confidence_union":
            return zp + self.confidence_B * max(0.0, 2 * a - 1)
        if method == "complete_message_union":
            return 2.0 if (int(row["exact"]) == 1
                           and str(row["schema"]) == "1") else sigmoid(zp)
        if method == "gate_v2":
            w = gate_weight(a, self.delta, self.gamma)
            return (1 - w) * zp + w * self.static_logit(row)
        if method == "rescue":
            return zp + self.rescue_B * predict_logistic(
                self.rescue_model, decoder_features(row))
        die(f"unknown method {method}")
