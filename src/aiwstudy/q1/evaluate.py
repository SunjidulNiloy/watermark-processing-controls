"""Fit / tune / calibrate / lockbox evaluation from cached raw scores.

Protocol (frozen before test scoring):
- static fusion and rescue are fitted on the fit split only;
- gate delta/gamma and bound B values are tuned on the tune split only,
  objective = marked-arm any-view TPR at FPR <= tune_fpr;
- thresholds come ONLY from calibrate-split real any-view scores;
- the test split is the lockbox, evaluated once with frozen choices.
Primary endpoint: any-view (max over views) source-level score.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

from .config import Q1Config
from .io_utils import log
from .metrics import (auc_score, paired_bootstrap_diff, threshold_at_fpr,
                      tpr_at_fpr, wilson_ci)
from .models import (MethodScorer, decoder_features, fit_logistic,
                     gate_weight, predict_logistic)


def any_view(rows, score_fn):
    """Max score per (source, arm); returns dict key -> (meta_row, score)."""
    best = {}
    for r in rows:
        key = (r["source_id"], r["arm"])
        s = score_fn(r)
        if key not in best or s > best[key][1]:
            best[key] = (r, s)
    return best


def _fit_models(fit_rows):
    static_model = fit_logistic(
        [[float(r["ufd_logit"]), 2 * float(r["agreement"]) - 1] for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    rescue_model = fit_logistic(
        [decoder_features(r) for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    return static_model, rescue_model


def _tune(tune_rows, static_model, rescue_model, cfg: Q1Config):
    probe = MethodScorer(static_model, rescue_model, 0.1, 1.0, 1.0, 1.0)

    def objective(score_fn):
        best = any_view(tune_rows, score_fn)
        items = [(arm, v[1]) for (_, arm), v in best.items()
                 if arm in ("ai_marked", "real")]
        return tpr_at_fpr([1 if a == "ai_marked" else 0 for a, _ in items],
                          [s for _, s in items], cfg.tune_fpr)[0]

    best_gate, best_obj = (0.1, 1.0), -1.0
    for delta in cfg.gate_deltas:
        for gamma in cfg.gate_gammas:
            def gate_fn(r, d=delta, g=gamma):
                w = gate_weight(float(r["agreement"]), d, g)
                return (1 - w) * float(r["ufd_logit"]) + w * probe.static_logit(r)
            obj = objective(gate_fn)
            if obj > best_obj:
                best_obj, best_gate = obj, (delta, gamma)
    delta, gamma = best_gate
    log(f"tuned gate v2: delta={delta} gamma={gamma} tune TPR={best_obj:.4f}")

    def tune_B(make_fn):
        best_b, best_o = None, -1.0
        for B in cfg.bound_grid:
            obj = objective(make_fn(B))
            if obj > best_o:
                best_o, best_b = obj, B
        return best_b, best_o

    conf_B, conf_obj = tune_B(
        lambda B: (lambda r: float(r["ufd_logit"])
                   + B * max(0.0, 2 * float(r["agreement"]) - 1)))
    rescue_B, rescue_obj = tune_B(
        lambda B: (lambda r: float(r["ufd_logit"])
                   + B * predict_logistic(rescue_model, decoder_features(r))))
    log(f"tuned confidence B={conf_B} (tune TPR={conf_obj:.4f}); "
        f"rescue B={rescue_B} (tune TPR={rescue_obj:.4f})")
    return MethodScorer(static_model, rescue_model, delta, gamma,
                        conf_B, rescue_B)


def evaluate(raw_path, out_dir: Path, cfg: Q1Config):
    with open(raw_path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["label"] = int(r["label"])
    by_split = {s: [r for r in rows if r["split"] == s]
                for s in ("fit", "tune", "calibrate", "test")}
    log("rows " + " ".join(f"{s}={len(v)}" for s, v in by_split.items()))

    fit_rows = [r for r in by_split["fit"]
                if r["arm"] in ("real", "ai_marked", "ai_unmarked")]
    static_model, rescue_model = _fit_models(fit_rows)
    scorer = _tune(by_split["tune"], static_model, rescue_model, cfg)

    thresholds = {}
    for method in cfg.methods:
        cal_best = any_view([r for r in by_split["calibrate"]
                             if r["arm"] == "real"],
                            lambda r, m=method: scorer.score(m, r))
        neg = [v[1] for v in cal_best.values()]
        thresholds[method] = {
            "fpr05": threshold_at_fpr(neg, 0.05),
            "fpr01": threshold_at_fpr(neg, 0.01),
            "n_cal_real": len(neg),
        }
        log(f"calibrate {method}: thr@5%={thresholds[method]['fpr05']:.4f} "
            f"thr@1%={thresholds[method]['fpr01']:.4f} (n={len(neg)})")

    test = by_split["test"]
    results = {
        "gate_v2_params": {
            "delta": scorer.delta, "gamma": scorer.gamma,
            "definition": "w=clip((|2a-1|-delta)/(1-delta),0,1)^gamma; "
                          "zg=(1-w)*zp+w*logit(F_static)"},
        "tuned": {"confidence_B": scorer.confidence_B,
                  "rescue_B": scorer.rescue_B},
        "thresholds": thresholds, "methods": {},
    }
    per_source = {}
    for method in cfg.methods:
        best = any_view(test, lambda r, m=method: scorer.score(m, r))
        per_source[method] = best
        entry = {}
        for arm in ["ai_marked", "ai_unmarked"]:
            items = [(a2, v[1]) for (_, a2), v in best.items()
                     if a2 in (arm, "real")]
            y = [1 if a2 == arm else 0 for a2, _ in items]
            s = [v for _, v in items]
            entry[arm] = {"auc_vs_real": auc_score(y, s),
                          "tpr_at_fpr_le_0.05": tpr_at_fpr(y, s, 0.05)[0],
                          "tpr_at_fpr_le_0.01": tpr_at_fpr(y, s, 0.01)[0]}
        for tag in ["fpr05", "fpr01"]:
            thr = thresholds[method][tag]
            for arm in ["ai_marked", "ai_unmarked", "real"]:
                vals = [v[1] for (_, a2), v in best.items() if a2 == arm]
                k = sum(1 for v in vals if v >= thr)
                entry[f"{arm}_rate_at_cal_{tag}"] = {
                    "rate": k / len(vals) if vals else float("nan"),
                    "k": k, "n": len(vals), "wilson95": wilson_ci(k, len(vals))}
        thr = thresholds[method]["fpr05"]
        gen = defaultdict(lambda: [0, 0])
        for (_, arm), (meta, s) in best.items():
            if arm == "ai_marked":
                gen[meta["generator"]][1] += 1
                gen[meta["generator"]][0] += int(s >= thr)
        entry["marked_recall_by_generator_at_cal_fpr05"] = {
            g: {"recall": k / n, "k": k, "n": n}
            for g, (k, n) in sorted(gen.items())}
        entry["per_view_auc_marked_vs_real"] = {}
        for view in cfg.views:
            vr = [r for r in test if r["view"] == view
                  and r["arm"] in ("ai_marked", "real")]
            entry["per_view_auc_marked_vs_real"][view] = auc_score(
                [r["label"] for r in vr],
                [scorer.score(method, r) for r in vr])
        results["methods"][method] = entry
        log(f"test {method}: marked AUC={entry['ai_marked']['auc_vs_real']:.4f} "
            f"unmarked AUC={entry['ai_unmarked']['auc_vs_real']:.4f} "
            f"marked recall@cal5%={entry['ai_marked_rate_at_cal_fpr05']['rate']:.4f} "
            f"photo FPR@cal5%={entry['real_rate_at_cal_fpr05']['rate']:.4f}")

    def recall_diff(sample, m1, m2):
        out = []
        for m in (m1, m2):
            thr = thresholds[m]["fpr05"]
            vals = [per_source[m][k][1] for k in sample if k[1] == "ai_marked"]
            out.append(sum(1 for v in vals if v >= thr) / max(len(vals), 1))
        return out[0] - out[1]

    test_keys = list(per_source["rescue"].keys())
    results["bootstrap_marked_recall_diff_at_cal_fpr05"] = {
        "rescue_minus_tuned_confidence_union": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "rescue",
                                             "tuned_confidence_union"),
            n_boot=cfg.bootstrap, seed=cfg.seed),
        "rescue_minus_ufd_only": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "rescue", "ufd_only"),
            n_boot=cfg.bootstrap, seed=cfg.seed),
        "gate_v2_minus_static_fusion": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "gate_v2", "static_fusion"),
            n_boot=cfg.bootstrap, seed=cfg.seed),
    }

    rec = {}
    for arm in ["ai_marked", "ai_unmarked", "real"]:
        for view in cfg.views:
            vr = [r for r in test if r["arm"] == arm and r["view"] == view]
            rec[f"{arm}/{view}"] = {
                "exact_rate": sum(int(r["exact"]) for r in vr) / max(len(vr), 1),
                "present_rate": sum(int(r["present"]) for r in vr) / max(len(vr), 1),
                "mean_agreement": sum(float(r["agreement"]) for r in vr)
                / max(len(vr), 1),
                "n": len(vr)}
    results["trustmark_recovery_test"] = rec

    with open(out_dir / "scores_by_method.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source_id", "split", "arm", "label", "generator",
                    "method", "any_view_score"])
        for method in cfg.methods:
            for (sid, arm), (meta, s) in sorted(per_source[method].items()):
                w.writerow([sid, meta["split"], arm, meta["label"],
                            meta["generator"], method, f"{s:.6f}"])
    with open(out_dir / "results.json", "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    return results


def write_summary(out_dir: Path, results, manifest, cfg: Q1Config):
    lines = [
        "# UFD + TrustMark strong-detector validation — SUMMARY",
        "",
        "Fresh rebuild on public cohort (original data deleted; draft numbers",
        "must be replaced by these). Cohort: Defactify/MS-COCOAI validation",
        "split, caption-group source-disjoint fit/tune/calibrate/test.",
        f"Sources: {len(manifest)} "
        f"(real={sum(1 for r in manifest if int(r['label']) == 0)}, "
        f"AI={sum(1 for r in manifest if int(r['label']) == 1)}).",
        "Detector: official UniversalFakeDetect fc probe on CLIP ViT-L/14.",
        "Watermark: TrustMark Q BCH_5. Gate: replacement gate v2 (explicit",
        "closed form in results.json); original psi-gamma form is missing.",
        "",
        "| Method | Marked AUC | Unmarked AUC | Marked recall@cal5% | "
        "Unmarked recall@cal5% | Photo FPR@cal5% | Photo FPR@cal1% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in cfg.methods:
        e = results["methods"][m]
        lines.append(
            f"| {m} | {e['ai_marked']['auc_vs_real']:.4f} | "
            f"{e['ai_unmarked']['auc_vs_real']:.4f} | "
            f"{e['ai_marked_rate_at_cal_fpr05']['rate']:.4f} | "
            f"{e['ai_unmarked_rate_at_cal_fpr05']['rate']:.4f} | "
            f"{e['real_rate_at_cal_fpr05']['rate']:.4f} | "
            f"{e['real_rate_at_cal_fpr01']['rate']:.4f} |")
    lines += ["", "Bootstrap marked-recall differences (cal 5% thresholds):", ""]
    for k, v in results["bootstrap_marked_recall_diff_at_cal_fpr05"].items():
        lines.append(f"- {k}: mean {v['mean']:.4f}, 95% CI "
                     f"[{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}] "
                     f"({v['n_boot']} resamples)")
    lines += ["", "Full metrics, per-generator and per-view breakdowns,",
              "thresholds and TrustMark recovery: results.json.",
              "Per-source scores: scores_raw.csv, scores_by_method.csv.",
              "Manifest + hashes: manifest.csv, SHA256SUMS.txt, run_record.json."]
    (out_dir / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    log(f"summary written -> {out_dir / 'SUMMARY.md'}")
