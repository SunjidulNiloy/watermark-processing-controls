"""End-to-end evaluate() on synthetic raw scores (no downloads/GPU)."""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiwstudy.q1.config import Q1Config
from aiwstudy.q1.evaluate import evaluate, write_summary
from aiwstudy.q1.scoring import RAW_FIELDS


def _synthetic_raw(path: Path, cfg: Q1Config):
    rng = random.Random(0)
    rows = []
    for split in ("fit", "tune", "calibrate", "test"):
        for i in range(120):
            for label, arm in ((0, "real"), (1, "ai_unmarked"), (1, "ai_marked")):
                sid = f"{split}-{arm}-{i}"
                base_zp = rng.gauss(1.0 if label else -1.0, 1.0)
                for view in cfg.views:
                    marked = arm == "ai_marked" and view == "identity"
                    rows.append({
                        "source_id": sid, "split": split, "arm": arm,
                        "label": label,
                        "generator": "sd21" if label else "real_coco",
                        "view": view,
                        "ufd_logit": f"{base_zp + rng.gauss(0, 0.1):.6f}",
                        "agreement": "1.000000" if marked else "0.500000",
                        "present": 1 if marked else 0,
                        "schema": "1",
                        "exact": 1 if marked else 0,
                        "decoded": cfg.payload if marked else "",
                    })
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=RAW_FIELDS)
        w.writeheader()
        w.writerows(rows)
    return rows


def test_evaluate_synthetic_end_to_end(tmp_path=None):
    import tempfile
    cfg = Q1Config(bootstrap=50)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        _synthetic_raw(out / "scores_raw.csv", cfg)
        results = evaluate(out / "scores_raw.csv", out, cfg)
        assert set(results["methods"]) == set(cfg.methods)
        for entry in results["methods"].values():
            assert 0.0 <= entry["ai_marked"]["auc_vs_real"] <= 1.0
            assert entry["ai_marked_rate_at_cal_fpr05"]["n"] == 120
            assert entry["real_rate_at_cal_fpr05"]["n"] == 120
        # Exact-payload union must recover every marked identity view.
        cmu = results["methods"]["complete_message_union"]
        assert cmu["ai_marked_rate_at_cal_fpr05"]["rate"] == 1.0
        boot = results["bootstrap_marked_recall_diff_at_cal_fpr05"]
        assert set(boot) == {"rescue_minus_tuned_confidence_union",
                             "rescue_minus_ufd_only",
                             "gate_v2_minus_static_fusion"}
        assert (out / "scores_by_method.csv").is_file()
        assert json.loads((out / "results.json").read_text())
        write_summary(out, results, [], cfg)
        assert "gate_v2" in (out / "SUMMARY.md").read_text()
