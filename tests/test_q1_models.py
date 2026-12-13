import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiwstudy.q1.config import Q1Config
from aiwstudy.q1.models import (MethodScorer, decoder_features, fit_logistic,
                                gate_weight, payload_agreement,
                                predict_logistic)

CFG = Q1Config()


def test_gate_v2_dead_zone_and_saturation():
    assert gate_weight(0.5, 0.1, 2.0) == 0.0
    assert gate_weight(0.54, 0.1, 2.0) == 0.0  # inside dead zone
    assert gate_weight(1.0, 0.1, 2.0) == 1.0
    assert gate_weight(0.0, 0.1, 2.0) == 1.0
    assert 0.0 < gate_weight(0.75, 0.1, 1.0) < 1.0


def test_payload_agreement():
    assert payload_agreement(CFG.payload, CFG.payload) == 1.0
    assert payload_agreement("", CFG.payload) == 0.5
    assert payload_agreement("XXXXXXXX", CFG.payload) < 0.9


def test_logistic_separates():
    m = fit_logistic([[0.0], [0.1], [2.0], [2.1]], [0, 0, 1, 1],
                     l2=0.01, epochs=500)
    assert predict_logistic(m, [2.0]) > 0.8
    assert predict_logistic(m, [0.0]) < 0.2


def _row(zp=0.0, a=0.5, exact=0, schema="1", present=1):
    return {"ufd_logit": zp, "agreement": a, "exact": exact,
            "schema": schema, "present": present}


def test_method_scorer_baselines():
    static = fit_logistic([[0.0, 0.0], [2.0, 1.0]], [0, 1], l2=0.01, epochs=200)
    rescue = fit_logistic([[0.5] * 7, [1.0] * 7], [0, 1], l2=0.01, epochs=200)
    scorer = MethodScorer(static, rescue, delta=0.1, gamma=1.0,
                          confidence_B=4.0, rescue_B=2.0)
    assert scorer.score("ufd_only", _row(zp=1.5)) == 1.5
    # Confidence union adds nothing at chance agreement.
    assert scorer.score("tuned_confidence_union", _row(zp=1.0, a=0.5)) == 1.0
    assert scorer.score("tuned_confidence_union", _row(zp=1.0, a=1.0)) == 5.0
    # Complete-message union: exact payload dominates.
    assert scorer.score("complete_message_union",
                        _row(zp=-3.0, a=1.0, exact=1)) == 2.0
    assert scorer.score("complete_message_union",
                        _row(zp=-3.0, a=0.5, exact=0)) < 0.1
    # Gate closed at chance: gated score equals detector logit.
    assert scorer.score("gate_v2", _row(zp=0.7, a=0.5)) == 0.7
    # Rescue is a bounded positive correction.
    s = scorer.score("rescue", _row(zp=0.0, a=1.0, exact=1))
    assert 0.0 < s <= 2.0
    assert len(decoder_features(_row())) == 7
