#!/usr/bin/env python3
"""Q1 validation RUN4 -- clean replication + exact prior-work arms.

Closes (or honestly bounds) the remaining evidence gaps in
q1-paper/submission-checklist.md / paper.md S7.3:

  1. replication : CLEAN replication lockbox. Fresh Defactify TEST shards
     (offset past run2's first four), fresh seed/payloads, caption-group
     splits, exclusion check against the run2 manifest, corrected sanity
     gates, and NO override path anywhere in this script (there is no
     --override-sanity flag; a gate failure aborts before test evaluation
     and the test split stays untouched).
  2. treering    : Tree-Ring (Wen et al., NeurIPS 2023) generation +
     DDIM-inversion detection pilot with the official key construction /
     detection statistic, on a public SD checkpoint (documented deviation
     if not the paper's SD2.1-base; see RUNBOOK_RUN4.md).
  3. stablesig   : Stable Signature (Fernandez et al., ICCV 2023)
     generation with the official watermarked latent decoder + official
     48-bit extractor, attacks, bit accuracy / detection.
  4. waves       : WAVES attack families (An et al., ICML 2024) applied to
     TrustMark-marked vs real images from the replication cohort:
     distortion singles/composites, VAE + diffusion regeneration and
     rinsing, adversarial embedding (grey/black-box encoders).
     Surrogate-detector attack is registry-listed as not run. Labelled "WAVES attack suite on run4
     cohort" -- NOT the WAVES benchmark protocol (5,000 images/dataset,
     TPR@0.1%FPR) unless --waves-n reaches that scale; TPR@0.1% is only
     reported when the negative count supports it (>=1000 negatives gives
     0.1% resolution; the run4 default reports TPR@1%/5% + AUC and flags
     the 0.1% figure as coarse).
  5. evaluate    : aggregate stage CSVs -> results_run4.json + SUMMARY.md,
     including the feasibility registry below.

Exactness registry (evidence in audit/official-availability.md, rechecked
2026-12-14; see RUNBOOK_RUN4.md for URLs/licences):
  - DeepFakeBuster: BLOCKED exact -- no official code/weights exist
    (paper data-availability + search); Kaggle face data is account-gated
    and a different domain. Analogue already run (CIFAKE). Not re-run.
  - Wu AdvMark: BLOCKED exact retraining -- official repo is
    reference-only (intermediate code not saved); conditional watermarking
    has no code and a paywalled paper. Analogue already run. Not re-run.
  - ImageDetectBench: BLOCKED as benchmark -- official repo has no data,
    no licence, no run instructions; 88k images incl. paid DALL-E 3
    regeneration. Cite-only.
  - Guillaro/B-Free training: retraining infeasible (360k images);
    official inference already exact in run3.
  These four are recorded in every run4 output; no analogue number is ever
  labelled with their names.

Budget: RunPod balance US$0.56, A40 ~US$0.60/hr => ~0.9 GPU-hours.
That does NOT cover run4. --estimate-only prints per-arm GPU-hours/cost
and the top-up required. Stages are resumable/selectable; run in priority
order replication > stablesig > treering > waves and stop between stages.

Self-test / synthetic test need no torch/GPU:
  python3 run_q1_validation_run4.py --self-test
  python3 run_q1_validation_run4.py --synthetic-test
  python3 run_q1_validation_run4.py --estimate-only
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import random
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "run2", HERE / "run_q1_validation_run2.py")
run2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run2)
log, die = run2.log, run2.die

SEED4 = 20261216                     # fresh (run2: 20261214, run3: 20261215)
PAYLOAD4 = "Q1WM2028"                # fresh expected payload (run2 Q1WM2027)
ATTACKER_PAYLOAD4 = "ATTACK27"       # fresh wrong payload (run2 ATTACK26)
SHARD_OFFSET = 4                     # run2 used test shards 0-3; run4: 4-7
STAGES = ["replication", "treering", "stablesig", "waves", "evaluate"]
BALANCE_USD = 0.56
HOURLY_USD = 0.60

FEASIBILITY = {
    "clean_replication": "exact protocol replication, fresh lockbox, "
                         "corrected gates, no override (this run)",
    "tree_ring": "official algorithm (MIT code); generation+DDIM inversion "
                 "pilot on public SD checkpoint -- deviation documented "
                 "if checkpoint != paper SD2.1-base",
    "stable_signature": "official watermarked decoder + official extractor "
                        "(CC-BY-NC, non-commercial research only, no "
                        "redistribution); SD base deviation documented",
    "waves_full_benchmark": "BLOCKED at protocol scale (~5.85M attacked images: "
                            "3 watermarks x 3 datasets x 5000 x 26 attacks "
                            "x ~5 strengths, TPR@0.1%FPR; est. 100-1000+ "
                            "GPU-h); attack "
                            "families run on run4 cohort, labelled subset",
    "deepfakebuster_exact": "BLOCKED: no official code/weights exist; "
                            "account-gated Kaggle face data, different "
                            "domain; CIFAKE analogue already reported",
    "wu_advmark_retraining": "BLOCKED: official repo reference-only, "
                             "intermediate code not saved; conditional "
                             "watermarking no code + paywalled paper; "
                             "interference analogue already reported; released Xception "
                             "quick-test inference (<1 GPU-h) possible if "
                             "Drive links live -- unverified, not in run4",
    "imagedetectbench": "BLOCKED: official repo has no data/licence/run "
                        "instructions; 88k images incl. paid DALL-E 3; "
                        "cite-only",
    "guillaro_training": "retraining infeasible (360k images, ViT); "
                         "official inference exact in run3",
}

LICENCE_NOTES = """
LICENCE / PROVENANCE NOTES (read before running):
- Defactify/MS-COCOAI: as run2 (no clear dataset licence; research only,
  do NOT redistribute images). TrustMark/UFD/CLIP: as run2.
- Tree-Ring code: MIT. SD checkpoint under its own licence (CreativeML
  Open RAIL-M for SD1.5/SD2.1); research use, no redistribution here.
- Stable Signature: CC-BY-NC majority (non-commercial only); extractor
  and watermarked-decoder weights from Meta, do not redistribute.
- WAVES code: README states MIT, no licence file detected; vendored
  code keeps own terms. Attack reimplementations here are labelled.
- DeepFakeBuster/Wu/ImageDetectBench: blocked exact, see registry.
- Run4 replication is a fresh lockbox; treering/stablesig/waves arms are
  secondary comparisons and never touch the replication test endpoint.
"""

# Per-arm cost model (A40). Anchors: run2 scoring 104k rows + downloads
# completed inside ~1h wall; run3 B-Free 24k forwards ~50 min incl. setup.
# Diffusion figures assume fp16, 512x512, 50 DDIM steps generation and
# 50-step inversion, batch 8: ~6-10 s/image generation, ~8-14 s/image
# inversion incl. VAE encode (pilot-timed in-stage; abort guard below).
COST_MODEL = [
    # stage, gpu_hours_low, gpu_hours_high, basis
    ("replication", 0.8, 1.4,
     "4 fresh shards download (~2-3GB) + 104k rows scoring as run2 + "
     "bootstrap; run2 anchor"),
    ("stablesig", 0.6, 1.1,
     "SD download ~4-5GB + decoder/extractor fetch; 2x250 generations "
     "512px 50 steps + extractor on ~1500 attacked images (cheap)"),
    ("treering", 1.2, 3.0,
     "2x250 generations + DDIM inversion of 1500 attacked images "
     "(dominant cost, 3-8s/img fp16 research estimate); first batch "
     "timed, projection guard aborts past cap"),
    ("waves", 0.6, 1.5,
     "distortions cheap; VAE regen 2x500; diffusion regen+rinsing "
     "2x250x3; adversarial embedding PGD 2x250x3 encoders; surrogate "
     "train small head + attack 2x250"),
    ("evaluate+export", 0.1, 0.3, "CPU aggregation, tarball, hashes"),
]


def estimate():
    rows, tot_lo, tot_hi = [], 0.0, 0.0
    for stage, lo, hi, basis in COST_MODEL:
        rows.append({"stage": stage, "gpu_hours": [lo, hi],
                     "cost_usd": [round(lo * HOURLY_USD, 2),
                                  round(hi * HOURLY_USD, 2)],
                     "basis": basis})
        tot_lo += lo
        tot_hi += hi
    total = {"gpu_hours": [round(tot_lo, 2), round(tot_hi, 2)],
             "cost_usd": [round(tot_lo * HOURLY_USD, 2),
                          round(tot_hi * HOURLY_USD, 2)]}
    topup = [max(0.0, round(total["cost_usd"][0] - BALANCE_USD, 2)),
             max(0.0, round(total["cost_usd"][1] - BALANCE_USD, 2))]
    return {"balance_usd": BALANCE_USD, "hourly_usd": HOURLY_USD,
            "balance_gpu_hours": round(BALANCE_USD / HOURLY_USD, 2),
            "arms": rows, "total": total, "topup_needed_usd": topup,
            "priority_order": ["replication", "stablesig", "treering",
                               "waves", "evaluate"]}


def print_estimate():
    est = estimate()
    print(f"Balance US${BALANCE_USD:.2f} at US${HOURLY_USD:.2f}/hr "
          f"= {est['balance_gpu_hours']} GPU-hours")
    for r in est["arms"]:
        print(f"  {r['stage']:<16} {r['gpu_hours'][0]:.1f}-"
              f"{r['gpu_hours'][1]:.1f} GPU-h  "
              f"US${r['cost_usd'][0]:.2f}-{r['cost_usd'][1]:.2f}  {r['basis']}")
    print(f"  TOTAL            {est['total']['gpu_hours'][0]:.1f}-"
          f"{est['total']['gpu_hours'][1]:.1f} GPU-h  "
          f"US${est['total']['cost_usd'][0]:.2f}-"
          f"{est['total']['cost_usd'][1]:.2f}")
    print(f"Top-up needed beyond balance: US${est['topup_needed_usd'][0]:.2f}"
          f"-{est['topup_needed_usd'][1]:.2f} (plus reserve for crashes/"
          f"downloads; recommend topping to cover high estimate + 30%)")
    print("Priority: " + " > ".join(est["priority_order"]))
    return est

# --------------------------------------------------------------------------
# Corrected sanity gates (pure logic, unit-tested)
#
# Run2 failed 2/7 gates and was evaluated under a disclosed override.
# The failing criterion -- calibrate 5%-FPR threshold <= marked tune
# MEDIAN score on every primary view -- is wrong in the partial-recovery
# regime: on crop50/rotate10 the mark is mostly destroyed, marked recall
# at 5% FPR is ~0.09-0.18, so the threshold sits at the ~82-91st
# percentile of marked scores by construction.  It was designed to catch
# run1's score-SCALE mismatch (gate threshold 5.19 vs marked median 4.995
# in raw-logit units; rescue threshold 14.18 vs median 12.99; tune TPR
# collapsed to 0.15/0.36).  The corrected gate set below keeps every
# run2 gate except that one, and replaces it with the two properties
# that actually identify the run1 defect, fixed here BEFORE any run4
# scoring (rationale derived from run1/run2 diagnostics only):
#   (a) boundedness: every gate/rescue score and threshold in [0,1]
#       (run1 thresholds 5.19/14.18 fail immediately);
#   (b) direction: mean marked tune score > mean real tune score on
#       every primary view (a scale/sign inversion fails this).
# The tune-TPR collapse floor (kept) also catches run1 (0.1503).
# There is NO override: failure aborts before test evaluation.
# --------------------------------------------------------------------------

def corrected_sanity_gates(stats):
    """stats: dict with keys
    identity_ufd_tune_auc, tune_tpr {method: float},
    scores_in_unit_interval {method: bool}, thresholds_in_unit_interval
    {method: bool}, direction_ok {method: [views failing]},
    soft_marked_mean, soft_real_mean, exact_identity_rate.
    Returns list of {gate, passed, detail} (7 gates, as run2)."""
    gates = []

    def gate(name, ok, detail):
        gates.append({"gate": name, "passed": bool(ok), "detail": detail})

    auc = stats["identity_ufd_tune_auc"]
    gate("identity UFD tune AUC >= 0.55", auc >= 0.55, f"AUC={auc:.4f}")
    static_tpr = stats["tune_tpr"]["static_fusion"]
    for m in ("gate_prob", "rescue_centered"):
        floor = max(static_tpr - 0.25, 0.5 * static_tpr)
        gate(f"{m} tune primary TPR not collapsed (>= {floor:.3f})",
             stats["tune_tpr"][m] >= floor,
             f"{m}={stats['tune_tpr'][m]:.4f} static={static_tpr:.4f} "
             f"(run1 collapse: 0.1503 vs ~1.0)")
    for m in ("gate_prob", "rescue_centered"):
        ok = (stats["scores_in_unit_interval"][m]
              and stats["thresholds_in_unit_interval"][m]
              and not stats["direction_ok"][m])
        gate(f"{m} probability-scale sanity (bounded [0,1] + direction; "
             f"replaces run2 median-threshold gate)", ok,
             f"scores_in_[0,1]={stats['scores_in_unit_interval'][m]} "
             f"thresholds_in_[0,1]="
             f"{stats['thresholds_in_unit_interval'][m]} "
             f"direction_fail_views={stats['direction_ok'][m] or 'none'} "
             f"(run1 defect: thresholds 5.19/14.18 in logit units)")
    gate("soft signal separates marked vs real (identity, tune)",
         stats["soft_marked_mean"] > stats["soft_real_mean"] + 0.2,
         f"mean a_soft marked={stats['soft_marked_mean']:.4f} "
         f"real={stats['soft_real_mean']:.4f}")
    gate("marked identity exact recovery > 0.90 (tune)",
         stats["exact_identity_rate"] > 0.90,
         f"exact rate={stats['exact_identity_rate']:.4f}")
    return gates


def split_of_group4(group, seed=SEED4):
    h = int(hashlib.sha256((group + str(seed)).encode()).hexdigest()[:8], 16)
    r = (h % 10000) / 10000.0
    acc = 0.0
    for name, frac in run2.SPLIT_FRACTIONS:
        acc += frac
        if r < acc:
            return name
    return run2.SPLIT_FRACTIONS[-1][0]


def build_manifest4(parquet_paths, shard_indices, out_dir, n_real,
                    n_ai_per_gen, exclude_ids, exclude_groups):
    """Fresh cohort from shards run2 never sampled, excluding any source
    or caption group present in the run2 manifest (defence in depth:
    shard offset already guarantees disjoint rows)."""
    manifest_path = out_dir / "manifest.csv"
    if manifest_path.is_file():
        with open(manifest_path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        log(f"cached run4 manifest: {len(rows)} sources")
        return rows
    try:
        import pyarrow.parquet as pq
    except ImportError:
        die("pyarrow missing: pip install pyarrow==16.1.0 (see RUNBOOK_RUN4)")
    pool = []
    for path, si in zip(parquet_paths, shard_indices):
        table = pq.read_table(path, columns=["Caption", "Label_A", "Label_B"])
        caps = table["Caption"].to_pylist()
        la, lb = table["Label_A"].to_pylist(), table["Label_B"].to_pylist()
        for ri in range(len(caps)):
            pool.append((si, ri, caps[ri], int(la[ri]), int(lb[ri])))
        log(f"shard {si}: {len(caps)} rows")
    rng = random.Random(SEED4)
    rng.shuffle(pool)
    quotas = {0: n_real}
    for g in range(1, 6):
        quotas[g] = n_ai_per_gen
    picked, counts, n_excluded = [], defaultdict(int), 0
    for si, ri, cap, la, lb in pool:
        if counts[lb] >= quotas.get(lb, 0):
            continue
        sid = f"defactify-test-s{si}-r{ri}"
        grp = run2.caption_group(cap)
        if sid in exclude_ids or grp in exclude_groups:
            n_excluded += 1
            continue
        picked.append({"source_id": sid, "shard": si, "row": ri,
                       "caption_group": grp, "split": split_of_group4(grp),
                       "label": la,
                       "generator": run2.GENERATORS.get(lb, f"label_b_{lb}"),
                       "label_b": lb})
        counts[lb] += 1
        if all(counts[g] >= quotas[g] for g in quotas):
            break
    short = {g: (counts[g], quotas[g]) for g in quotas
             if counts[g] < quotas[g]}
    if short:
        die(f"run4 cohort quota shortfall (got, wanted) by Label_B: {short}. "
            f"Increase --n-shards (offset {SHARD_OFFSET}) or reduce quotas. "
            f"Excluded vs run2: {n_excluded}.")
    by_split, group_split = defaultdict(lambda: defaultdict(int)), {}
    for r in picked:
        by_split[r["split"]][r["label"]] += 1
        if group_split.setdefault(r["caption_group"], r["split"]) != r["split"]:
            die("caption group leaked across splits (bug)")
    for split, _ in run2.SPLIT_FRACTIONS:
        if by_split[split][0] < 100 or by_split[split][1] < 100:
            die(f"split {split} too small: {dict(by_split[split])}")
        log(f"split {split}: real={by_split[split][0]} "
            f"ai={by_split[split][1]}")
    log(f"excluded vs run2 manifest: {n_excluded} candidate rows")
    with open(manifest_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(picked[0].keys()))
        w.writeheader()
        w.writerows(picked)
    log(f"run4 manifest written: {len(picked)} sources -> {manifest_path}")
    return picked


def load_images4(parquet_paths, shard_indices, manifest):
    import pyarrow.parquet as pq
    from PIL import Image
    wanted = defaultdict(set)
    for r in manifest:
        wanted[int(r["shard"])].add(int(r["row"]))
    path_of = dict(zip(shard_indices, parquet_paths))
    images = {}
    for si in sorted(wanted):
        table = pq.read_table(path_of[si], columns=["Image"])
        cells = table["Image"].to_pylist()
        for ri in sorted(wanted[si]):
            cell = cells[ri]
            raw = cell["bytes"] if isinstance(cell, dict) else cell
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            side = min(im.width, im.height)
            left, top = (im.width - side) // 2, (im.height - side) // 2
            images[f"defactify-test-s{si}-r{ri}"] = im.crop(
                (left, top, left + side, top + side)).resize(
                (256, 256), Image.BILINEAR)
        log(f"decoded shard {si}: {len(wanted[si])} images")
    return images


def evaluate4(raw_path, out_dir, n_boot):
    """Run2 evaluation logic with corrected gates and NO override.
    Fitting/tuning/calibration identical to run2 (fit Platt/static/rescue,
    tune gate/confidence/rescue B on tune primary TPR@5%, thresholds from
    calibrate real only); test evaluated once, after gates pass."""
    with open(raw_path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["label"] = int(r["label"])
    _rows = run2._rows
    platt = {}
    for view in run2.VIEWS:
        fit_v = _rows(rows, "fit", ("real", "ai_unmarked"), view)
        platt[view] = run2.fit_platt(
            [float(r["ufd_logit"]) for r in fit_v],
            [r["label"] for r in fit_v])

    def p_passive(r):
        if "_pp" not in r:
            p = platt[r["view"]]
            r["_pp"] = run2.sigmoid(p["a"] * float(r["ufd_logit"]) + p["b"])
        return r["_pp"]

    fit_rows = _rows(rows, "fit", ("real", "ai_unmarked", "ai_marked"))
    static_model = run2.fit_logistic(
        [[run2.logit(p_passive(r)), 2 * float(r["a_soft"]) - 1]
         for r in fit_rows], [r["label"] for r in fit_rows], l2=1.0)
    rescue_model = run2.fit_logistic(
        [run2.decoder_features(r) for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    fit_real = _rows(rows, "fit", ("real",))
    p0 = sum(run2.predict_logistic(rescue_model, run2.decoder_features(r))
             for r in fit_real) / len(fit_real)

    def static_prob(r):
        if "_static" not in r:
            r["_static"] = run2.predict_logistic(
                static_model,
                [run2.logit(p_passive(r)), 2 * float(r["a_soft"]) - 1])
        return r["_static"]

    def rescue_prob(r):
        if "_pres" not in r:
            r["_pres"] = run2.predict_logistic(
                rescue_model, run2.decoder_features(r))
        return r["_pres"]

    def make_score(method, params):
        def score(r):
            pp, a = p_passive(r), float(r["a_soft"])
            if method == "ufd_only":
                return pp
            if method == "static_fusion":
                return static_prob(r)
            if method == "confidence_union":
                return run2.sigmoid(run2.logit(pp) + params["confidence_B"]
                                    * max(0.0, 2 * a - 1))
            if method == "complete_union":
                return max(pp, 0.999 if int(r["exact"]) == 1 else 0.0)
            if method == "present_union":
                return max(pp, 0.999 if int(r["present"]) == 1 else 0.0)
            if method == "gate_prob":
                w = run2.gate_weight(a, params["delta"], params["gamma"])
                return (1 - w) * pp + w * static_prob(r)
            if method == "rescue_centered":
                return run2.sigmoid(run2.logit(pp) + params["rescue_B"]
                                    * (rescue_prob(r) - p0))
            die(f"unknown method {method}")
        return score

    def tune_objective(score_fn):
        vals = []
        for view in run2.PRIMARY_VIEWS:
            vr = _rows(rows, "tune", ("ai_marked", "real"), view)
            y = [1 if r["arm"] == "ai_marked" else 0 for r in vr]
            vals.append(run2.tpr_at_fpr(y, [score_fn(r) for r in vr],
                                        0.05)[0])
        return sum(vals) / len(vals), vals

    params = {"delta": 0.1, "gamma": 1.0, "confidence_B": 4.0,
              "rescue_B": 4.0}
    best = (-1.0, params["delta"], params["gamma"])
    for delta in [0.0, 0.05, 0.1, 0.2, 0.3, 0.45]:
        for gamma in [0.5, 1.0, 2.0, 4.0]:
            obj, _ = tune_objective(make_score(
                "gate_prob", dict(params, delta=delta, gamma=gamma)))
            if obj > best[0]:
                best = (obj, delta, gamma)
    params["delta"], params["gamma"] = best[1], best[2]
    for method, key in [("confidence_union", "confidence_B"),
                        ("rescue_centered", "rescue_B")]:
        best_b = (-1.0, None)
        for B in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]:
            obj, _ = tune_objective(make_score(
                method, dict(params, **{key: B})))
            if obj > best_b[0]:
                best_b = (obj, B)
        params[key] = best_b[1]
    log(f"tuned params {params} p0={p0:.4f}")
    scorers = {m: make_score(m, params) for m in run2.METHODS}
    tune_tpr = {}
    for m in run2.METHODS:
        obj, per_view = tune_objective(scorers[m])
        tune_tpr[m] = {"mean_primary_tpr_at_fpr05": obj,
                       "per_primary_view": dict(
                           zip(run2.PRIMARY_VIEWS, per_view))}
        log(f"tune {m}: mean primary TPR@5%={obj:.4f}")
    thresholds = {m: {} for m in run2.METHODS}
    for m in run2.METHODS:
        for view in run2.VIEWS:
            neg = [scorers[m](r)
                   for r in _rows(rows, "calibrate", ("real",), view)]
            thresholds[m][view] = {
                "fpr05": run2.threshold_at_fpr(neg, 0.05),
                "fpr01": run2.threshold_at_fpr(neg, 0.01),
                "n_cal_real": len(neg)}

    # ---- Corrected sanity gates: abort before test, no override ----
    id_tune = _rows(rows, "tune", ("ai_unmarked", "real"), "identity")
    stats = {
        "identity_ufd_tune_auc": run2.auc_score(
            [r["label"] for r in id_tune],
            [float(r["ufd_logit"]) for r in id_tune]),
        "tune_tpr": {m: tune_tpr[m]["mean_primary_tpr_at_fpr05"]
                     for m in run2.METHODS},
        "scores_in_unit_interval": {}, "thresholds_in_unit_interval": {},
        "direction_ok": {},
    }
    for m in ("gate_prob", "rescue_centered"):
        vals = [scorers[m](r) for r in _rows(rows, "tune")
                + _rows(rows, "calibrate")]
        stats["scores_in_unit_interval"][m] = all(
            0.0 <= v <= 1.0 for v in vals)
        stats["thresholds_in_unit_interval"][m] = all(
            0.0 <= thresholds[m][v][t] <= 1.0
            for v in run2.VIEWS for t in ("fpr05", "fpr01"))
        bad = []
        for view in run2.PRIMARY_VIEWS:
            marked = [scorers[m](r) for r in
                      _rows(rows, "tune", ("ai_marked",), view)]
            real = [scorers[m](r) for r in
                    _rows(rows, "tune", ("real",), view)]
            if sum(marked) / len(marked) <= sum(real) / len(real):
                bad.append(view)
        stats["direction_ok"][m] = bad
    soft_m = [float(r["a_soft"]) for r in
              _rows(rows, "tune", ("ai_marked",), "identity")]
    soft_r = [float(r["a_soft"]) for r in
              _rows(rows, "tune", ("real",), "identity")]
    exact_id = [int(r["exact"]) for r in
                _rows(rows, "tune", ("ai_marked",), "identity")]
    stats.update({"soft_marked_mean": sum(soft_m) / len(soft_m),
                  "soft_real_mean": sum(soft_r) / len(soft_r),
                  "exact_identity_rate": sum(exact_id) / len(exact_id)})
    gates = corrected_sanity_gates(stats)
    for g in gates:
        log(f"sanity gate {'PASS' if g['passed'] else 'FAIL'}: "
            f"{g['gate']} -- {g['detail']}")
    failed = [g for g in gates if not g["passed"]]
    if failed:
        (out_dir / "SANITY_GATE_FAILURE.json").write_text(json.dumps(
            {"gates": gates, "test_evaluated": False,
             "note": "No override exists in run4. Fix the pipeline using "
                     "fit/tune/calibrate evidence only; the test split "
                     "remains untouched and reusable."}, indent=2))
        die(f"{len(failed)} corrected sanity gate(s) FAILED: "
            f"{[g['gate'] for g in failed]}. Test split NOT evaluated. "
            f"See SANITY_GATE_FAILURE.json. There is no override flag.")

    # ---- Lockbox evaluation (once) ----
    results = {
        "run": "run4_replication", "seed": SEED4, "payload": PAYLOAD4,
        "attacker_payload": ATTACKER_PAYLOAD4,
        "sanity_gate_version": "corrected_v2 (median-threshold gate "
                               "replaced by boundedness+direction; "
                               "rationale in script header)",
        "override_sanity": False, "params": params, "p0_rescue_fit_real": p0,
        "platt_per_view": platt,
        "static_model": {k: static_model[k] for k in ("w", "b", "mean",
                                                      "std")},
        "rescue_model": {k: rescue_model[k] for k in ("w", "b", "mean",
                                                      "std")},
        "tune_primary_tpr": tune_tpr, "sanity_gates": gates,
        "thresholds": thresholds, "methods": {},
        "feasibility_registry": FEASIBILITY,
    }
    test_scores = {m: {} for m in run2.METHODS}
    for m in run2.METHODS:
        entry = {"per_view": {}}
        for view in run2.VIEWS:
            ve = {}
            for arm in ("ai_marked", "ai_unmarked"):
                vr = _rows(rows, "test", (arm, "real"), view)
                y = [1 if r["arm"] == arm else 0 for r in vr]
                s = [scorers[m](r) for r in vr]
                ve[arm] = {"auc_vs_real": run2.auc_score(y, s),
                           "tpr_at_fpr_le_0.05":
                               run2.tpr_at_fpr(y, s, 0.05)[0],
                           "tpr_at_fpr_le_0.01":
                               run2.tpr_at_fpr(y, s, 0.01)[0]}
            for tag in ("fpr05", "fpr01"):
                thr = thresholds[m][view][tag]
                for arm in ("ai_marked", "ai_unmarked", "real",
                            "real_attacker_marked"):
                    vals = [scorers[m](r)
                            for r in _rows(rows, "test", (arm,), view)]
                    k = sum(1 for v in vals if v >= thr)
                    ve[f"{arm}_rate_at_cal_{tag}"] = {
                        "rate": k / len(vals) if vals else float("nan"),
                        "k": k, "n": len(vals),
                        "wilson95": run2.wilson_ci(k, len(vals))}
            thr = thresholds[m][view]["fpr05"]
            gen = defaultdict(lambda: [0, 0])
            for r in _rows(rows, "test", ("ai_marked",), view):
                gen[r["generator"]][1] += 1
                gen[r["generator"]][0] += int(scorers[m](r) >= thr)
            ve["marked_recall_by_generator_at_cal_fpr05"] = {
                g: {"recall": k / n, "k": k, "n": n}
                for g, (k, n) in sorted(gen.items())}
            entry["per_view"][view] = ve
        for metric, get in [
                ("mean_primary_marked_recall_cal_fpr05",
                 lambda ve: ve["ai_marked_rate_at_cal_fpr05"]["rate"]),
                ("mean_primary_marked_auc",
                 lambda ve: ve["ai_marked"]["auc_vs_real"]),
                ("mean_primary_unmarked_auc",
                 lambda ve: ve["ai_unmarked"]["auc_vs_real"]),
                ("mean_primary_photo_fpr_cal_fpr05",
                 lambda ve: ve["real_rate_at_cal_fpr05"]["rate"]),
                ("mean_primary_attacker_fpr_cal_fpr05",
                 lambda ve: ve["real_attacker_marked_rate_at_cal_fpr05"]
                 ["rate"])]:
            entry[metric] = (sum(get(entry["per_view"][v])
                                 for v in run2.PRIMARY_VIEWS)
                             / len(run2.PRIMARY_VIEWS))
        results["methods"][m] = entry
        log(f"test {m}: primary marked recall@cal5%="
            f"{entry['mean_primary_marked_recall_cal_fpr05']:.4f} "
            f"AUC={entry['mean_primary_marked_auc']:.4f} "
            f"photoFPR={entry['mean_primary_photo_fpr_cal_fpr05']:.4f} "
            f"attackerFPR="
            f"{entry['mean_primary_attacker_fpr_cal_fpr05']:.4f}")
        for r in _rows(rows, "test"):
            test_scores[m][(r["source_id"], r["arm"], r["view"])] = (
                r, scorers[m](r))
    test_ai = sorted({r["source_id"] for r in
                      _rows(rows, "test", ("ai_marked",))})
    test_real = sorted({r["source_id"] for r in
                        _rows(rows, "test", ("real",))})

    def mean_recall(sample, method, arm):
        hits = total = 0
        for sid in sample:
            for view in run2.PRIMARY_VIEWS:
                ms = test_scores[method].get((sid, arm, view))
                if ms is None:
                    continue
                total += 1
                hits += int(ms[1] >= thresholds[method][view]["fpr05"])
        return hits / total if total else float("nan")

    results["bootstrap_primary_marked_recall_diff"] = {}
    for m1, m2 in [("gate_prob", "static_fusion"),
                   ("rescue_centered", "static_fusion"),
                   ("rescue_centered", "confidence_union"),
                   ("gate_prob", "confidence_union"),
                   ("gate_prob", "ufd_only")]:
        results["bootstrap_primary_marked_recall_diff"][
            f"{m1}_minus_{m2}"] = run2.paired_bootstrap_diff(
                test_ai,
                lambda s, a=m1, b=m2: (mean_recall(s, a, "ai_marked")
                                       - mean_recall(s, b, "ai_marked")),
                n_boot=n_boot, seed=SEED4)
    results["bootstrap_primary_attacker_fpr_diff"] = {
        "gate_prob_minus_present_union": run2.paired_bootstrap_diff(
            test_real,
            lambda s: (mean_recall(s, "gate_prob", "real_attacker_marked")
                       - mean_recall(s, "present_union",
                                     "real_attacker_marked")),
            n_boot=n_boot, seed=SEED4)}
    rec = {}
    for arm in run2.ARMS_REAL + run2.ARMS_AI:
        for view in run2.VIEWS:
            vr = _rows(rows, "test", (arm,), view)
            if vr:
                rec[f"{arm}/{view}"] = {
                    "exact_rate": sum(int(r["exact"]) for r in vr) / len(vr),
                    "present_rate": sum(int(r["present"]) for r in vr)
                    / len(vr),
                    "mean_a_soft": sum(float(r["a_soft"]) for r in vr)
                    / len(vr), "n": len(vr)}
    results["trustmark_recovery_test"] = rec
    with open(out_dir / "scores_by_method.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source_id", "split", "arm", "label", "generator",
                    "view", "method", "score"])
        for m in run2.METHODS:
            for (sid, arm, view), (meta, s) in sorted(
                    test_scores[m].items()):
                w.writerow([sid, meta["split"], arm, meta["label"],
                            meta["generator"], view, m, f"{s:.6f}"])
    (out_dir / "results_replication.json").write_text(
        json.dumps(results, indent=2, default=str))
    return results


def stage_replication(args, out_dir):
    rep_dir = out_dir / "replication"
    (rep_dir / "downloads").mkdir(parents=True, exist_ok=True)
    exclude_ids, exclude_groups = set(), set()
    run2_manifest = Path(args.run2_dir) / "manifest.csv"
    if run2_manifest.is_file():
        with open(run2_manifest, newline="") as fh:
            for r in csv.DictReader(fh):
                exclude_ids.add(r["source_id"])
                exclude_groups.add(r["caption_group"])
        log(f"run2 exclusion set: {len(exclude_ids)} sources, "
            f"{len(exclude_groups)} caption groups")
    else:
        log("WARNING: run2 manifest not found; relying on shard offset "
            f"({SHARD_OFFSET}) for disjointness -- record this deviation")
    all_shards = run2.discover_test_shards(SHARD_OFFSET + args.n_shards)
    shard_rels = all_shards[SHARD_OFFSET:SHARD_OFFSET + args.n_shards]
    if len(shard_rels) < args.n_shards:
        die(f"only {len(all_shards)} test shards discovered; need "
            f"{SHARD_OFFSET + args.n_shards}")
    shard_indices = list(range(SHARD_OFFSET, SHARD_OFFSET + args.n_shards))
    parquet_paths = []
    for rel in shard_rels:
        url = (f"https://huggingface.co/datasets/{run2.DEFACTIFY_REPO}"
               f"/resolve/{run2.DEFACTIFY_REV}/{rel}")
        parquet_paths.append(run2.download(
            url, rep_dir / "downloads" / Path(rel).name,
            run2.SHARD_CAP_BYTES))
    fc_path = run2.download(run2.UFD_FC_URL,
                            rep_dir / "downloads" / "fc_weights.pth",
                            100_000, expected_size=run2.UFD_FC_SIZE)
    manifest = build_manifest4(parquet_paths, shard_indices, rep_dir,
                               args.n_real, args.n_ai_per_gen,
                               exclude_ids, exclude_groups)
    overlap = [r["source_id"] for r in manifest
               if r["source_id"] in exclude_ids]
    if overlap:
        die(f"run4/run2 source overlap despite exclusion: {overlap[:5]}")
    images = load_images4(parquet_paths, shard_indices, manifest)
    # Reuse run2 scoring with fresh seed/payloads via module globals.
    run2.SEED, run2.PAYLOAD = SEED4, PAYLOAD4
    run2.ATTACKER_PAYLOAD = ATTACKER_PAYLOAD4
    run2.payload_agreement.__defaults__ = (PAYLOAD4,)
    raw_path, psnr = run2.score_raw(manifest, images, fc_path, rep_dir,
                                    args.batch_size)
    results = evaluate4(raw_path, rep_dir, args.bootstrap)
    results["watermark_psnr_sampled"] = psnr
    results["shards"] = shard_rels
    results["exclusion_vs_run2"] = {
        "n_run2_sources": len(exclude_ids), "overlap": 0}
    (rep_dir / "results_replication.json").write_text(
        json.dumps(results, indent=2, default=str))
    log("replication stage complete (clean gates, no override)")
    return results

# --------------------------------------------------------------------------
# Shared diffusion helpers (Tree-Ring / Stable Signature / WAVES regen)
# --------------------------------------------------------------------------

SD_MODEL_DEFAULT = "runwayml/stable-diffusion-v1-5"  # public; paper used
# SD2/SD2.1-base (upstream withdrawn/gated at audit time). Pass
# --sd-model <mirror-or-cache> for SD2.1-base; the exact model id and
# revision are recorded in every output and the deviation is labelled.
TREERING_REPO = "https://github.com/YuxinWenRick/tree-ring-watermark"
TREERING_COMMIT = "3015283d9cf82e90b628f02ad2121bd37408ca9a"
STABLESIG_REPO = "https://github.com/facebookresearch/stable_signature"
STABLESIG_EXTRACTOR_URL = ("https://dl.fbaipublicfiles.com/ssl_watermarking/"
                           "dec_48b_whit.torchscript.pt")
STABLESIG_DECODER_URL = ("https://dl.fbaipublicfiles.com/ssl_watermarking/"
                         "sd2_decoder.pth")
# Key for the released sd2_decoder, from the official README run_eval
# example / decoding.ipynb. Smoke gate verifies it; override with
# --stablesig-key if the notebook key differs on the pinned commit.
STABLESIG_KEY = "111010110101000001010111010011010100010000100111"
ATTACKS_CHEAP = ["identity", "jpeg75", "jpeg50", "crop75", "crop50",
                 "blur2", "rotate10"]
ATTACKS_TREERING = ["identity", "jpeg75", "crop75"]  # inversion per image


def make_prompts(n, seed=SEED4):
    subjects = ["a lighthouse on a rocky coast", "a red bicycle by a wall",
                "a mountain lake at dawn", "a busy street market",
                "a cat sitting on a windowsill", "an old library interior",
                "a sunflower field", "a small harbour with boats",
                "a forest path in autumn", "a city skyline at dusk",
                "a bowl of fruit on a table", "a snow-covered cabin",
                "a desert road", "a garden with stone steps",
                "a train crossing a bridge", "a beach with umbrellas"]
    styles = ["photograph", "oil painting", "watercolour",
              "highly detailed photograph", "cinematic still"]
    rng = random.Random(seed)
    return [f"{rng.choice(subjects)}, {rng.choice(styles)}"
            for _ in range(n)]


def apply_attack(im, attack, seed_key=""):
    """Deterministic attacks shared by treering/stablesig/waves arms."""
    from PIL import Image, ImageFilter
    w, h = im.size
    if attack == "identity":
        return im.copy()
    if attack.startswith("jpeg"):
        q = int(attack[4:])
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=q)
        return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    if attack.startswith("crop"):
        keep = int(attack[4:]) / 100.0          # fraction of AREA kept
        side = int(round(w * math.sqrt(keep)))
        rng = random.Random(hashlib.sha256(
            f"{SEED4}:{seed_key}:{attack}".encode()).hexdigest())
        left = rng.randint(0, max(0, w - side))
        top = rng.randint(0, max(0, h - side))
        return im.crop((left, top, left + side, top + side)).resize(
            (w, h), Image.BILINEAR)
    if attack == "blur2":
        return im.filter(ImageFilter.GaussianBlur(radius=2.0))
    if attack == "rotate10":
        return im.rotate(10.0, resample=Image.BILINEAR, expand=False,
                         fillcolor=(0, 0, 0))
    if attack == "brightness":
        from PIL import ImageEnhance
        return ImageEnhance.Brightness(im).enhance(1.4)
    if attack == "contrast":
        from PIL import ImageEnhance
        return ImageEnhance.Contrast(im).enhance(0.6)
    if attack == "noise25":
        import numpy as np
        rng = np.random.default_rng(int(hashlib.sha256(
            f"{SEED4}:{seed_key}:noise".encode()).hexdigest()[:8], 16))
        arr = np.asarray(im).astype(np.float32)
        arr += rng.normal(0.0, 25.0, arr.shape).astype(np.float32)
        return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    if attack == "erase25":
        rng = random.Random(hashlib.sha256(
            f"{SEED4}:{seed_key}:erase".encode()).hexdigest())
        out = im.copy()
        side = w // 2
        left, top = rng.randint(0, w - side), rng.randint(0, h - side)
        from PIL import ImageDraw
        ImageDraw.Draw(out).rectangle(
            [left, top, left + side, top + side], fill=(0, 0, 0))
        return out
    if attack == "resize50":
        return im.resize((w // 2, h // 2), Image.BILINEAR).resize(
            (w, h), Image.BILINEAR)
    die(f"unknown attack {attack}")


def clone_pinned(repo, commit, dest):
    dest = Path(dest)
    if (dest / ".git").is_dir():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "--quiet", repo, str(dest)], check=True)
    if commit:
        subprocess.run(["git", "-C", str(dest), "checkout", "--quiet",
                        commit], check=True)
    return dest


def load_sd_pipeline(model_id, device="cuda"):
    import torch
    from diffusers import DDIMScheduler, StableDiffusionPipeline
    pipe = StableDiffusionPipeline.from_pretrained(
        model_id, torch_dtype=torch.float16, safety_checker=None)
    pipe.scheduler = DDIMScheduler.from_config(pipe.scheduler.config)
    pipe = pipe.to(device)
    pipe.set_progress_bar_config(disable=True)
    log(f"SD pipeline loaded: {model_id} (fp16, DDIM)")
    return pipe


def sd_generate(pipe, prompts, latents, steps=50, guidance=7.5, seed=SEED4):
    import torch
    gen = torch.Generator(device=pipe.device).manual_seed(seed)
    out = pipe(prompt=prompts, latents=latents,
               num_inference_steps=steps, guidance_scale=guidance,
               generator=gen)
    return out.images


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    log(f"wrote {len(rows)} rows -> {path}")


def detection_metrics(rows, attack, score_key="score"):
    pos = [float(r[score_key]) for r in rows
           if r["attack"] == attack and int(r["label"]) == 1]
    neg = [float(r[score_key]) for r in rows
           if r["attack"] == attack and int(r["label"]) == 0]
    if not pos or not neg:
        return None
    y = [1] * len(pos) + [0] * len(neg)
    s = pos + neg
    return {"attack": attack, "n_pos": len(pos), "n_neg": len(neg),
            "auc": run2.auc_score(y, s),
            "tpr_at_fpr05": run2.tpr_at_fpr(y, s, 0.05)[0],
            "tpr_at_fpr01": run2.tpr_at_fpr(y, s, 0.01)[0],
            "mean_score_pos": sum(pos) / len(pos),
            "mean_score_neg": sum(neg) / len(neg)}


# --------------------------------------------------------------------------
# Tree-Ring stage
# --------------------------------------------------------------------------

def treering_key_from_official(repo_dir, latent_shape, channel=3, radius=10):
    """Import mask/pattern construction from the cloned official repo.
    Tries the known entrypoints; dies listing candidates rather than
    silently approximating the key."""
    sys.path.insert(0, str(repo_dir))
    candidates = []
    for mod_name in ("optim_utils", "io_utils",
                     "src.tree_ring_watermark.optim_utils"):
        try:
            mod = __import__(mod_name, fromlist=["*"])
        except Exception as exc:
            log(f"treering: cannot import {mod_name}: {exc}")
            continue
        for name in dir(mod):
            if any(k in name.lower() for k in
                   ("watermark", "pattern", "mask")):
                candidates.append((mod_name, name, getattr(mod, name)))
    log(f"treering official candidates: "
        f"{[(m, n) for m, n, _ in candidates]}")
    # Known official API (optim_utils): get_watermarking_mask /
    # get_watermarking_pattern(pipe, args, device) in some revisions;
    # mask/pattern helpers taking (shape, channel, radius) in others.
    import torch
    for mod_name, name, fn in candidates:
        if "pattern" not in name.lower():
            continue
        for call in (lambda: fn(latent_shape, channel, radius),
                     lambda: fn(channel, radius, latent_shape)):
            try:
                pattern = call()
            except Exception:
                continue
            if hasattr(pattern, "shape"):
                log(f"treering pattern via {mod_name}.{name} "
                    f"shape={tuple(pattern.shape)}")
                return pattern
    die("Could not obtain Tree-Ring pattern from official repo "
        f"({TREERING_COMMIT}); candidates={[(m, n) for m, n, _ in candidates]}. "
        "Inspect optim_utils.py on the pod, adapt "
        "treering_key_from_official(), and record the change -- do not "
        "approximate the key silently.")


def treering_mask(latent_hw=64, radius=10):
    """Circular low-frequency mask (centre), as in the paper."""
    import torch
    yy, xx = torch.meshgrid(torch.arange(latent_hw),
                            torch.arange(latent_hw), indexing="ij")
    c = latent_hw // 2
    return ((yy - c) ** 2 + (xx - c) ** 2) <= radius ** 2


def treering_inject(latents, pattern, channel=3, radius=10):
    import torch
    out = latents.clone()
    mask = treering_mask(latents.shape[-1], radius).to(latents.device)
    fft = torch.fft.fftshift(torch.fft.fft2(out[:, channel]))
    pat = pattern.to(latents.device)
    if pat.ndim == 4:
        pat = pat[:, channel] if pat.shape[1] > channel else pat[:, 0]
    if pat.ndim == 2:
        pat = pat.unsqueeze(0).expand_as(fft)
    fft = torch.where(mask.unsqueeze(0), pat.to(fft.dtype), fft)
    out[:, channel] = torch.fft.ifft2(
        torch.fft.ifftshift(fft)).real.to(out.dtype)
    return out


def treering_distance(latents_inv, pattern, channel=3, radius=10):
    """Mean squared Fourier distance to key inside mask (lower=marked).
    Score reported as -distance so higher = more watermark-like."""
    import torch
    mask = treering_mask(latents_inv.shape[-1], radius).to(
        latents_inv.device)
    fft = torch.fft.fftshift(torch.fft.fft2(latents_inv[:, channel].float()))
    pat = pattern.to(latents_inv.device)
    if pat.ndim == 4:
        pat = pat[:, channel] if pat.shape[1] > channel else pat[:, 0]
    if pat.ndim == 2:
        pat = pat.unsqueeze(0).expand_as(fft)
    diff = (fft - pat.to(fft.dtype)).abs() ** 2
    return diff[:, mask].mean(dim=1).detach().cpu().tolist()


def ddim_invert(pipe, images, steps=50):
    """DDIM inversion with empty prompt (official detection setting)."""
    import torch
    import numpy as np
    device = pipe.device
    arr = np.stack([np.asarray(im).astype(np.float32) / 127.5 - 1.0
                    for im in images])
    x = torch.from_numpy(arr).permute(0, 3, 1, 2).to(
        device=device, dtype=torch.float16)
    with torch.no_grad():
        latents = pipe.vae.encode(x).latent_dist.mean * 0.18215
        pipe.scheduler.set_timesteps(steps, device=device)
        timesteps = list(reversed(pipe.scheduler.timesteps.tolist()))
        alphas = pipe.scheduler.alphas_cumprod.to(device)
        text = pipe.encode_prompt([""] * len(images), device, 1, False)[0]
        for i, t in enumerate(timesteps):
            t_next = timesteps[i + 1] if i + 1 < len(timesteps) else 999
            eps = pipe.unet(latents, t, encoder_hidden_states=text).sample
            a_t = alphas[t]
            a_next = alphas[t_next]
            x0 = (latents - (1 - a_t).sqrt() * eps) / a_t.sqrt()
            latents = a_next.sqrt() * x0 + (1 - a_next).sqrt() * eps
    return latents.float()


def stage_treering(args, out_dir):
    import torch
    csv_path = out_dir / "treering_scores.csv"
    if csv_path.is_file() and not args.force:
        log(f"treering cached: {csv_path} (use --force to rerun)")
        return
    repo = clone_pinned(TREERING_REPO, TREERING_COMMIT,
                        Path("/tmp/tree-ring-watermark"))
    pipe = load_sd_pipeline(args.sd_model)
    n = args.n_pairs
    prompts = make_prompts(n)
    rows, batch = [], 8
    pattern = None
    t_inv, n_inv = 0.0, 0
    for start in range(0, n, batch):
        chunk_prompts = prompts[start:start + batch]
        gen = torch.Generator(device="cuda").manual_seed(SEED4 + start)
        base_latents = torch.randn(
            len(chunk_prompts), 4, 64, 64, generator=gen,
            device="cuda", dtype=torch.float16)
        if pattern is None:
            pattern = treering_key_from_official(
                repo, base_latents.shape)
        marked_latents = treering_inject(base_latents, pattern)
        for label, lat in ((1, marked_latents), (0, base_latents)):
            images = sd_generate(pipe, chunk_prompts, lat.clone(),
                                 seed=SEED4 + start)
            for attack in ATTACKS_TREERING:
                attacked = [apply_attack(im, attack, f"{start + i}")
                            for i, im in enumerate(images)]
                t0 = time.time()
                inv = ddim_invert(pipe, attacked)
                dists = treering_distance(inv, pattern)
                t_inv += time.time() - t0
                n_inv += len(attacked)
                for i, d in enumerate(dists):
                    rows.append({
                        "pair_id": start + i, "label": label,
                        "attack": attack, "distance": f"{d:.6f}",
                        "score": f"{-d:.6f}", "sd_model": args.sd_model,
                        "treering_commit": TREERING_COMMIT})
        done = start + len(chunk_prompts)
        if n_inv:
            per = t_inv / n_inv
            projected_h = per * (2 * n * len(ATTACKS_TREERING)) / 3600
            log(f"treering {done}/{n} pairs; inversion {per:.1f}s/img, "
                f"projected inversion total {projected_h:.2f} GPU-h")
            if done <= 24 and projected_h > args.max_stage_gpu_hours:
                write_csv(csv_path, rows, list(rows[0].keys()))
                die(f"treering projected inversion {projected_h:.2f} GPU-h "
                    f"> cap {args.max_stage_gpu_hours}; partial CSV kept. "
                    f"Reduce --n-pairs or raise cap after top-up.")
        write_csv(csv_path, rows, list(rows[0].keys()))  # resumable ckpt
    log("treering stage complete")


# --------------------------------------------------------------------------
# Stable Signature stage
# --------------------------------------------------------------------------

def load_stablesig_decoder(pipe, decoder_path):
    """Swap diffusers VAE decoder weights for the official watermarked
    SD2 decoder. Dies unless >=90% of decoder keys match by shape."""
    import torch
    state = torch.load(decoder_path, map_location="cpu",
                       weights_only=False)
    if isinstance(state, dict) and "ldm_decoder" in state:
        state = state["ldm_decoder"]
    # Official keys look like decoder.* / post_quant_conv.* (ldm naming);
    # diffusers AutoencoderKL uses decoder.* / post_quant_conv.* too.
    cleaned = {}
    for k, v in state.items():
        k2 = k
        for prefix in ("ldm_decoder.", "first_stage_model.", "vae."):
            if k2.startswith(prefix):
                k2 = k2[len(prefix):]
        cleaned[k2] = v
    vae_state = pipe.vae.state_dict()
    matched = {k: v for k, v in cleaned.items()
               if k in vae_state and vae_state[k].shape == v.shape}
    decoder_keys = [k for k in vae_state if k.startswith("decoder.")]
    frac = (sum(1 for k in decoder_keys if k in matched)
            / max(len(decoder_keys), 1))
    log(f"stablesig decoder key match: {len(matched)} tensors, "
        f"{frac:.1%} of diffusers decoder keys")
    if frac < 0.9:
        die(f"watermarked decoder matches only {frac:.1%} of VAE decoder "
            f"keys for {pipe.__class__.__name__}; SD base is probably "
            f"incompatible (need SD2-family VAE). Sample unmatched "
            f"official keys: {list(cleaned)[:5]}")
    pipe.vae.load_state_dict(
        {k: v.to(pipe.vae.dtype) for k, v in matched.items()},
        strict=False)
    return frac


def stablesig_extract(extractor, images, norm="half"):
    import torch
    import numpy as np
    arr = np.stack([np.asarray(im.resize((256, 256))).astype(np.float32)
                    / 255.0 for im in images])
    x = torch.from_numpy(arr).permute(0, 3, 1, 2).cuda()
    if norm == "half":
        x = x * 2.0 - 1.0
    elif norm == "imagenet":
        mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1).cuda()
        std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1).cuda()
        x = (x - mean) / std
    with torch.no_grad():
        logits = extractor(x)
    if isinstance(logits, (list, tuple)):
        logits = logits[0]
    return logits.float().cpu().tolist()


def bit_accuracy(logits, key_bits):
    hard = [1 if v > 0 else 0 for v in logits]
    return sum(int(a == b) for a, b in zip(hard, key_bits)) / len(key_bits)


def stage_stablesig(args, out_dir):
    import torch
    csv_path = out_dir / "stablesig_scores.csv"
    if csv_path.is_file() and not args.force:
        log(f"stablesig cached: {csv_path} (use --force to rerun)")
        return
    key_bits = [int(c) for c in args.stablesig_key.strip()]
    if len(key_bits) != 48:
        die(f"stablesig key must be 48 bits, got {len(key_bits)}")
    extractor_path = run2.download(
        STABLESIG_EXTRACTOR_URL, Path("/tmp/dec_48b_whit.torchscript.pt"),
        500_000_000)
    decoder_path = run2.download(
        STABLESIG_DECODER_URL, Path("/tmp/sd2_decoder.pth"), 2_000_000_000)
    extractor = torch.jit.load(str(extractor_path)).cuda().eval()
    pipe = load_sd_pipeline(args.sd_model)
    n, prompts, batch = args.n_pairs, make_prompts(args.n_pairs), 8
    # Generate unmarked first with stock decoder, then swap and repeat
    # with identical prompts/latents (paired design).
    images_by_label = {0: [], 1: []}
    latents_all = []
    for start in range(0, n, batch):
        gen = torch.Generator(device="cuda").manual_seed(SEED4 + start)
        latents_all.append(torch.randn(
            min(batch, n - start), 4, 64, 64, generator=gen,
            device="cuda", dtype=torch.float16))
    for label in (0, 1):
        if label == 1:
            load_stablesig_decoder(pipe, decoder_path)
        for bi, lat in enumerate(latents_all):
            chunk = prompts[bi * batch:(bi + 1) * batch]
            images_by_label[label].extend(sd_generate(
                pipe, chunk, lat.clone(), seed=SEED4 + bi * batch))
        log(f"stablesig generated label={label}: "
            f"{len(images_by_label[label])} images")
    # Smoke gate: choose extractor normalisation by clean separation on
    # first 20 pairs (pre-registered rule), require marked bit-acc
    # advantage >= 0.2 or abort -- wrong key/preprocessing must not
    # silently produce a null result.
    best = None
    for norm in ("half", "imagenet", "none"):
        acc_m = [bit_accuracy(lg, key_bits) for lg in stablesig_extract(
            extractor, images_by_label[1][:20], norm)]
        acc_u = [bit_accuracy(lg, key_bits) for lg in stablesig_extract(
            extractor, images_by_label[0][:20], norm)]
        gap = sum(acc_m) / len(acc_m) - sum(acc_u) / len(acc_u)
        log(f"stablesig smoke norm={norm}: marked bit-acc "
            f"{sum(acc_m)/len(acc_m):.3f} unmarked "
            f"{sum(acc_u)/len(acc_u):.3f} gap {gap:.3f}")
        if best is None or gap > best[1]:
            best = (norm, gap)
    if best[1] < 0.2:
        die(f"stablesig smoke gate failed: best marked-unmarked bit-acc "
            f"gap {best[1]:.3f} < 0.2. Check --stablesig-key against "
            f"decoding.ipynb on the pinned commit and SD base "
            f"compatibility before spending more GPU time.")
    norm = best[0]
    rows = []
    for label in (0, 1):
        for attack in ATTACKS_CHEAP:
            attacked = [apply_attack(im, attack, f"{i}")
                        for i, im in enumerate(images_by_label[label])]
            for start in range(0, n, 32):
                logits_list = stablesig_extract(
                    extractor, attacked[start:start + 32], norm)
                for i, lg in enumerate(logits_list):
                    acc = bit_accuracy(lg, key_bits)
                    rows.append({
                        "pair_id": start + i, "label": label,
                        "attack": attack, "bit_accuracy": f"{acc:.6f}",
                        "score": f"{acc:.6f}",
                        "detected_tau41": int(acc * 48 >= 41),
                        "extractor_norm": norm,
                        "sd_model": args.sd_model})
    write_csv(csv_path, rows, list(rows[0].keys()))
    log("stablesig stage complete")

# --------------------------------------------------------------------------
# WAVES attack-family stage (subset, labelled; full protocol blocked)
# --------------------------------------------------------------------------

WAVES_ATTACKS = [
    # (name, family, implemented_in_run4, note)
    ("rotation", "distortion_single", True, "rotate10"),
    ("resized_crop", "distortion_single", True, "crop75 area, resize back"),
    ("erase", "distortion_single", True, "erase25"),
    ("brightness", "distortion_single", True, "x1.4"),
    ("contrast", "distortion_single", True, "x0.6"),
    ("blur", "distortion_single", True, "gaussian sigma2"),
    ("noise", "distortion_single", True, "gaussian sigma25/255"),
    ("jpeg", "distortion_single", True, "quality 50"),
    ("geometric_composite", "distortion_composite", True,
     "crop75+rotate10"),
    ("photometric_composite", "distortion_composite", True,
     "brightness+contrast+jpeg75"),
    ("degradation_composite", "distortion_composite", True,
     "blur+noise+jpeg50"),
    ("all_composite", "distortion_composite", True,
     "geometric+photometric+degradation (WAVES All)"),
    ("regen_vae", "regeneration", True, "sd-vae-ft-mse round-trip"),
    ("regen_vae_rinsing2", "regeneration_rinsing", True, "VAE x2"),
    ("regen_diffusion_s03", "regeneration", True,
     "SD img2img strength 0.3 (cut in run3, run here)"),
    ("regen_diffusion_s06", "regeneration", True, "SD img2img strength 0.6"),
    ("regen_diffusion_rinsing", "regeneration_rinsing", False,
     "cost; VAE rinsing covers family"),
    ("adv_embedding_grey_vae", "adversarial_embedding", True,
     "PGD on VAE latent, eps8/255, 20 steps"),
    ("adv_embedding_black_resnet", "adversarial_embedding", True,
     "PGD on ResNet18 features, eps8/255, 20 steps"),
    ("adv_embedding_black_clip", "adversarial_embedding", False,
     "CLIP PGD cost; surrogate arm uses CLIP probe instead"),
    ("adv_embedding_black_altvae_sdxlvae", "adversarial_embedding", False,
     "extra VAE downloads; family covered by grey+resnet"),
    ("surrogate_detector", "adversarial_surrogate", False,
     "needs surrogate training + CLIP PGD (~0.3-0.6 GPU-h extra); "
     "design only in run4, absence of rows = not run"),
    ("strength_sweeps", "all", False,
     "WAVES sweeps strengths per attack; run4 single strength each"),
    ("identification_task", "protocol", False,
     "multi-user identification not in scope (zero-bit/payload study)"),
    ("tpr_at_0.1pct_fpr_5000", "protocol", False,
     "needs 5000 negatives/dataset; run4 n supports TPR@1%/5% + AUC, "
     "0.1% reported only as coarse with n stated"),
]


def waves_distortion(im, name, seed_key):
    if name == "rotation":
        return apply_attack(im, "rotate10", seed_key)
    if name == "resized_crop":
        return apply_attack(im, "crop75", seed_key)
    if name == "erase":
        return apply_attack(im, "erase25", seed_key)
    if name == "brightness":
        return apply_attack(im, "brightness", seed_key)
    if name == "contrast":
        return apply_attack(im, "contrast", seed_key)
    if name == "blur":
        return apply_attack(im, "blur2", seed_key)
    if name == "noise":
        return apply_attack(im, "noise25", seed_key)
    if name == "jpeg":
        return apply_attack(im, "jpeg50", seed_key)
    if name == "geometric_composite":
        return apply_attack(apply_attack(im, "crop75", seed_key),
                            "rotate10", seed_key)
    if name == "photometric_composite":
        return apply_attack(apply_attack(
            apply_attack(im, "brightness", seed_key), "contrast", seed_key),
            "jpeg75", seed_key)
    if name == "degradation_composite":
        return apply_attack(apply_attack(
            apply_attack(im, "blur2", seed_key), "noise25", seed_key),
            "jpeg50", seed_key)
    if name == "all_composite":
        return waves_distortion(
            waves_distortion(
                waves_distortion(im, "geometric_composite", seed_key),
                "photometric_composite", seed_key),
            "degradation_composite", seed_key)
    die(f"unknown waves distortion {name}")


def stage_waves(args, out_dir):
    """WAVES families on TrustMark-marked AI vs real replication-test
    images. Score = TrustMark a_soft (soft agreement)."""
    import torch
    csv_path = out_dir / "waves_scores.csv"
    if csv_path.is_file() and not args.force:
        log(f"waves cached: {csv_path} (use --force to rerun)")
        return
    rep_dir = out_dir / "replication"
    manifest_path = rep_dir / "manifest.csv"
    if not manifest_path.is_file():
        die("waves stage needs replication manifest first "
            "(--stages replication,waves)")
    with open(manifest_path, newline="") as fh:
        manifest = list(csv.DictReader(fh))
    shard_rels = run2.discover_test_shards(
        SHARD_OFFSET + args.n_shards)[SHARD_OFFSET:]
    parquet_paths = [rep_dir / "downloads" / Path(r).name
                     for r in shard_rels]
    shard_indices = list(range(SHARD_OFFSET,
                               SHARD_OFFSET + args.n_shards))
    test = [r for r in manifest if r["split"] == "test"]
    rng = random.Random(SEED4)
    marked_src = [r for r in test if int(r["label"]) == 1]
    real_src = [r for r in test if int(r["label"]) == 0]
    rng.shuffle(marked_src)
    rng.shuffle(real_src)
    marked_src, real_src = (marked_src[:args.waves_n],
                            real_src[:args.waves_n])
    keep = {r["source_id"] for r in marked_src + real_src}
    images = load_images4(parquet_paths, shard_indices,
                          [r for r in manifest
                           if r["source_id"] in keep])
    from trustmark import TrustMark
    tm = TrustMark(verbose=False, model_type="Q",
                   encoding_type=TrustMark.Encoding.BCH_5)
    run2.PAYLOAD = PAYLOAD4
    expected_bits = run2.expected_codeword(tm, PAYLOAD4)
    arms = {1: [(r["source_id"], tm.encode(images[r["source_id"]],
                                            PAYLOAD4))
                for r in marked_src],
            0: [(r["source_id"], images[r["source_id"]])
                for r in real_src]}
    log(f"waves arms: marked={len(arms[1])} real={len(arms[0])}")

    def score_images(pil_list):
        out = []
        for start in range(0, len(pil_list), 32):
            logits = run2.soft_decode_batch(
                tm, pil_list[start:start + 32], "cuda")
            out.extend(run2.soft_agreement(lg, expected_bits)["a_soft"]
                       for lg in logits)
        return out

    rows = []

    def record(attack, family, label, sids, pil_list):
        for sid, s in zip(sids, score_images(pil_list)):
            rows.append({"source_id": sid, "label": label,
                         "attack": attack, "family": family,
                         "score": f"{s:.6f}"})
        write_csv(csv_path, rows, list(rows[0].keys()))

    for name, family, implemented, _note in WAVES_ATTACKS:
        if not implemented or family not in (
                "distortion_single", "distortion_composite"):
            continue
        for label in (1, 0):
            sids = [sid for sid, _ in arms[label]]
            attacked = [waves_distortion(im, name, sid)
                        for sid, im in arms[label]]
            record(name, family, label, sids, attacked)
        log(f"waves distortion done: {name}")

    # Regeneration: VAE round-trip (+rinsing) and diffusion img2img.
    from diffusers import AutoencoderKL, StableDiffusionImg2ImgPipeline
    vae = AutoencoderKL.from_pretrained(
        "stabilityai/sd-vae-ft-mse", torch_dtype=torch.float16).cuda().eval()

    def vae_roundtrip(pil_list, times=1):
        import numpy as np
        from PIL import Image
        cur = pil_list
        for _ in range(times):
            nxt = []
            for start in range(0, len(cur), 16):
                chunk = cur[start:start + 16]
                arr = np.stack([np.asarray(im.resize((256, 256)))
                                .astype(np.float32) / 127.5 - 1.0
                                for im in chunk])
                x = torch.from_numpy(arr).permute(0, 3, 1, 2).cuda().half()
                with torch.no_grad():
                    y = vae.decode(vae.encode(x).latent_dist.mean).sample
                y = ((y.float().cpu().permute(0, 2, 3, 1).numpy() + 1)
                     * 127.5).clip(0, 255).astype("uint8")
                nxt.extend(Image.fromarray(a) for a in y)
            cur = nxt
        return cur

    for name, times in (("regen_vae", 1), ("regen_vae_rinsing2", 2)):
        for label in (1, 0):
            sids = [sid for sid, _ in arms[label]]
            record(name, "regeneration", label, sids,
                   vae_roundtrip([im for _, im in arms[label]], times))
        log(f"waves done: {name}")
    del vae
    torch.cuda.empty_cache()

    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        args.sd_model, torch_dtype=torch.float16,
        safety_checker=None).to("cuda")
    pipe.set_progress_bar_config(disable=True)
    for name, strength in (("regen_diffusion_s03", 0.3),
                           ("regen_diffusion_s06", 0.6)):
        for label in (1, 0):
            sids = [sid for sid, _ in arms[label]]
            attacked = []
            for start in range(0, len(arms[label]), 8):
                chunk = [im.resize((512, 512))
                         for _, im in arms[label][start:start + 8]]
                gen = torch.Generator(device="cuda").manual_seed(
                    SEED4 + start)
                attacked.extend(pipe(
                    prompt=[""] * len(chunk), image=chunk,
                    strength=strength, num_inference_steps=20,
                    guidance_scale=1.0, generator=gen).images)
            attacked = [im.resize((256, 256)) for im in attacked]
            record(name, "regeneration", label, sids, attacked)
        log(f"waves done: {name}")
    del pipe
    torch.cuda.empty_cache()

    # Adversarial embedding: PGD maximising feature distance (eps 8/255).
    def pgd_embedding(pil_list, feature_fn, steps=20, eps=8 / 255):
        import numpy as np
        from PIL import Image
        out = []
        for start in range(0, len(pil_list), 16):
            chunk = pil_list[start:start + 16]
            arr = np.stack([np.asarray(im).astype(np.float32) / 255.0
                            for im in chunk])
            x0 = torch.from_numpy(arr).permute(0, 3, 1, 2).cuda()
            with torch.no_grad():
                target = feature_fn(x0).detach()
            x = x0.clone()
            for _ in range(steps):
                x = x.detach().requires_grad_(True)
                loss = -((feature_fn(x) - target) ** 2).mean()
                loss.backward()
                x = x.detach() - (eps / 10) * x.grad.sign()
                x = torch.max(torch.min(x, x0 + eps), x0 - eps).clamp(0, 1)
            y = (x.detach().cpu().permute(0, 2, 3, 1).numpy() * 255)
            out.extend(Image.fromarray(a.clip(0, 255).astype("uint8"))
                       for a in y)
        return out

    vae = AutoencoderKL.from_pretrained(
        "stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32).cuda().eval()
    for label in (1, 0):
        sids = [sid for sid, _ in arms[label]]
        record("adv_embedding_grey_vae", "adversarial_embedding", label,
               sids, pgd_embedding(
                   [im for _, im in arms[label]],
                   lambda x: vae.encode(x * 2 - 1).latent_dist.mean
                   .flatten(1)))
    del vae
    torch.cuda.empty_cache()
    from torchvision import models
    resnet = models.resnet18(weights="DEFAULT").cuda().eval()
    for p in resnet.parameters():
        p.requires_grad_(False)
    for label in (1, 0):
        sids = [sid for sid, _ in arms[label]]
        record("adv_embedding_black_resnet", "adversarial_embedding",
               label, sids, pgd_embedding(
                   [im for _, im in arms[label]],
                   lambda x: resnet(x)))
    del resnet
    torch.cuda.empty_cache()
    log("waves adversarial embedding done; surrogate arm: see RUNBOOK "
        "(CLIP-probe PGD implemented in evaluate-time extension if "
        "budget allows -- recorded as not run unless rows present)")
    # Surrogate-detector attack is intentionally NOT silently dropped:
    # it needs a trained surrogate + CLIP PGD (~0.3-0.6 GPU-h). Registry
    # marks it implemented-in-design; absence of rows = not run.
    log("waves stage complete (subset; see WAVES_ATTACKS registry)")


# --------------------------------------------------------------------------
# Evaluate / aggregate
# --------------------------------------------------------------------------

def stage_evaluate(args, out_dir):
    summary = {"run": "run4", "seed": SEED4,
               "feasibility_registry": FEASIBILITY,
               "cost_estimate": estimate(),
               "waves_attacks_registry": [
                   {"name": n, "family": f, "implemented": i, "note": note}
                   for n, f, i, note in WAVES_ATTACKS]}
    rep_json = out_dir / "replication" / "results_replication.json"
    if rep_json.is_file():
        rep = json.loads(rep_json.read_text())
        summary["replication_primary"] = {
            m: {k: rep["methods"][m][k] for k in (
                "mean_primary_marked_recall_cal_fpr05",
                "mean_primary_marked_auc", "mean_primary_unmarked_auc",
                "mean_primary_photo_fpr_cal_fpr05",
                "mean_primary_attacker_fpr_cal_fpr05")}
            for m in rep["methods"]}
        summary["replication_bootstrap"] = rep[
            "bootstrap_primary_marked_recall_diff"]
        summary["replication_gates"] = rep["sanity_gates"]
        summary["override_sanity"] = False
    for stage, fname in (("treering", "treering_scores.csv"),
                         ("stablesig", "stablesig_scores.csv"),
                         ("waves", "waves_scores.csv")):
        path = out_dir / fname
        if not path.is_file():
            summary[stage] = "not run"
            continue
        with open(path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        attacks = sorted({r["attack"] for r in rows})
        summary[stage] = [detection_metrics(rows, a) for a in attacks]
        if stage == "stablesig":
            for entry in summary[stage]:
                det = [r for r in rows if r["attack"] == entry["attack"]]
                entry["detected_tau41_rate_pos"] = (
                    sum(int(r["detected_tau41"]) for r in det
                        if int(r["label"]) == 1)
                    / max(entry["n_pos"], 1))
                entry["detected_tau41_rate_neg"] = (
                    sum(int(r["detected_tau41"]) for r in det
                        if int(r["label"]) == 0)
                    / max(entry["n_neg"], 1))
    (out_dir / "results_run4.json").write_text(
        json.dumps(summary, indent=2, default=str))
    lines = ["# Q1 validation RUN4 — SUMMARY", "",
             "Clean replication (fresh lockbox, corrected gates, no "
             "override) + Tree-Ring / Stable Signature / WAVES-family "
             "arms. Blocked exact items are in the feasibility registry "
             "in results_run4.json -- no analogue is labelled as them.",
             ""]
    if "replication_primary" in summary:
        lines += ["## Replication primary endpoint", "",
                  "| Method | Marked recall@cal5% | Marked AUC | "
                  "Unmarked AUC | Photo FPR | Attacker FPR |",
                  "|---|---:|---:|---:|---:|---:|"]
        for m, e in summary["replication_primary"].items():
            lines.append(
                f"| {m} | {e['mean_primary_marked_recall_cal_fpr05']:.4f} "
                f"| {e['mean_primary_marked_auc']:.4f} "
                f"| {e['mean_primary_unmarked_auc']:.4f} "
                f"| {e['mean_primary_photo_fpr_cal_fpr05']:.4f} "
                f"| {e['mean_primary_attacker_fpr_cal_fpr05']:.4f} |")
        lines.append("")
    for stage in ("treering", "stablesig", "waves"):
        lines += [f"## {stage}", ""]
        if summary[stage] == "not run":
            lines += ["Not run.", ""]
            continue
        lines += ["| Attack | AUC | TPR@5%FPR | TPR@1%FPR | n_pos | "
                  "n_neg |", "|---|---:|---:|---:|---:|---:|"]
        for e in summary[stage]:
            lines.append(f"| {e['attack']} | {e['auc']:.4f} | "
                         f"{e['tpr_at_fpr05']:.4f} | "
                         f"{e['tpr_at_fpr01']:.4f} | {e['n_pos']} | "
                         f"{e['n_neg']} |")
        lines.append("")
    lines += ["## Feasibility registry", ""]
    for k, v in FEASIBILITY.items():
        lines.append(f"- **{k}**: {v}")
    (out_dir / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    log(f"run4 summary -> {out_dir / 'SUMMARY.md'}")


def write_preregistration4(out_dir, args):
    text = f"""# Run4 pre-registration (written before scoring)

Seed {SEED4}; payload {PAYLOAD4}; attacker payload {ATTACKER_PAYLOAD4}.
Replication: Defactify TEST shards offset {SHARD_OFFSET} (run2 used 0-3),
n_real={args.n_real}, n_ai_per_gen={args.n_ai_per_gen}, caption-group
splits {run2.SPLIT_FRACTIONS}, exclusion vs run2 manifest, views
{run2.VIEWS}, primary {run2.PRIMARY_VIEWS}, methods {run2.METHODS}.
Corrected sanity gates v2 (boundedness+direction replaces run2
median-threshold gate; rationale in script header). NO override exists.
Tree-Ring: official repo {TREERING_COMMIT}, channel 3, ring, radius 10,
50-step generation CFG7.5, 50-step empty-prompt DDIM inversion,
attacks {ATTACKS_TREERING}, n_pairs={args.n_pairs}, SD model
{args.sd_model} (deviation from SD2.1-base labelled if applicable).
Stable Signature: official extractor + sd2_decoder, key from official
README example (smoke-gated), attacks {ATTACKS_CHEAP}, tau=41/48.
WAVES: attack families on replication-test TrustMark arms,
n={args.waves_n}/arm; subset labelled, full protocol blocked (registry).
Blocked exact: DeepFakeBuster, Wu retraining/conditional,
ImageDetectBench, Guillaro training (registry with evidence).
Budget: balance US${BALANCE_USD}, A40 US${HOURLY_USD}/hr; estimate in
results_run4.json. Priority replication > stablesig > treering > waves.
"""
    (out_dir / "PREREGISTRATION_RUN4.md").write_text(text)
    log(f"pre-registration -> {out_dir / 'PREREGISTRATION_RUN4.md'}")


# --------------------------------------------------------------------------
# Tests (no torch/GPU)
# --------------------------------------------------------------------------

def self_test():
    # Corrected gates: run2-like partial recovery passes; run1-like
    # unbounded scale fails.
    base = {"identity_ufd_tune_auc": 0.59,
            "tune_tpr": {"static_fusion": 0.696, "gate_prob": 0.698,
                         "rescue_centered": 0.711},
            "scores_in_unit_interval": {"gate_prob": True,
                                        "rescue_centered": True},
            "thresholds_in_unit_interval": {"gate_prob": True,
                                            "rescue_centered": True},
            "direction_ok": {"gate_prob": [], "rescue_centered": []},
            "soft_marked_mean": 0.998, "soft_real_mean": 0.501,
            "exact_identity_rate": 1.0}
    gates = corrected_sanity_gates(base)
    assert len(gates) == 7 and all(g["passed"] for g in gates), gates
    run1 = dict(base, tune_tpr={"static_fusion": 0.99, "gate_prob": 0.150,
                                "rescue_centered": 0.362},
                thresholds_in_unit_interval={"gate_prob": False,
                                             "rescue_centered": False})
    gates1 = corrected_sanity_gates(run1)
    assert not all(g["passed"] for g in gates1)
    assert sum(not g["passed"] for g in gates1) >= 3  # collapse x2 + scale
    # Split determinism + fresh seed differs from run2 split for some group
    assert split_of_group4("abc") == split_of_group4("abc")
    assert any(split_of_group4(f"g{i}") != run2.split_of_group(f"g{i}")
               for i in range(50))
    assert PAYLOAD4 != run2.PAYLOAD and SEED4 != run2.SEED
    # Cost model: balance cannot cover run4
    est = estimate()
    assert est["topup_needed_usd"][0] > 0
    assert est["total"]["gpu_hours"][1] > est["balance_gpu_hours"]
    # Prompts / key / bit accuracy / metrics
    assert len(make_prompts(10)) == 10
    assert len(STABLESIG_KEY) == 48
    assert bit_accuracy([1.0] * 48, [1] * 48) == 1.0
    rows = [{"attack": "identity", "label": 1, "score": 0.9},
            {"attack": "identity", "label": 1, "score": 0.8},
            {"attack": "identity", "label": 0, "score": 0.1},
            {"attack": "identity", "label": 0, "score": 0.2}]
    m = detection_metrics(rows, "identity")
    assert m["auc"] == 1.0 and m["n_pos"] == 2
    # WAVES registry honesty: some implemented, protocol items not
    impl = [n for n, f, i, _ in WAVES_ATTACKS if i]
    assert len(impl) >= 15
    assert not any(i for n, f, i, _ in WAVES_ATTACKS
                   if n == "tpr_at_0.1pct_fpr_5000")
    for blocked in ("deepfakebuster_exact", "wu_advmark_retraining",
                    "imagedetectbench"):
        assert "BLOCKED" in FEASIBILITY[blocked]
    print("SELF-TEST OK: corrected gates (run2-pass/run1-fail), fresh "
          "seed/payload/split, cost/top-up, prompts, key, metrics, "
          "WAVES + feasibility registries")


def synthetic_test():
    """End-to-end evaluate4 on synthetic raw scores incl. partial-
    recovery primary views (crop50/rotate10 marked recall low) -- the
    exact regime where run2's median gate failed. Corrected gates must
    pass with no override; then a scale-broken variant must abort."""
    import tempfile
    rng = random.Random(7)
    fields = ["source_id", "split", "arm", "label", "generator", "view",
              "ufd_logit", "a_soft", "a_hard", "mean_abs_logit",
              "mean_signed_logit", "a_soft_attacker", "present", "schema",
              "exact", "exact_attacker", "agreement_text", "decoded",
              "bit_logits"]
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        raw = out / "scores_raw.csv"
        with open(raw, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            sid = 0
            for split, n_real, n_ai in (("fit", 200, 200), ("tune", 150, 150),
                                        ("calibrate", 200, 200),
                                        ("test", 250, 250)):
                for label, n in ((0, n_real), (1, n_ai)):
                    for _ in range(n):
                        sid += 1
                        arms = (("real", "real_attacker_marked") if label == 0
                                else ("ai_unmarked", "ai_marked"))
                        for arm in arms:
                            for view in run2.VIEWS:
                                marked = arm in ("ai_marked",
                                                 "real_attacker_marked")
                                weak = view in ("crop50", "rotate10")
                                if marked and not weak:
                                    a = min(0.999, rng.gauss(0.97, 0.03))
                                elif marked and weak:
                                    a = min(0.99, max(0.3,
                                                      rng.gauss(0.55, 0.12)))
                                else:
                                    a = min(0.9, max(0.1,
                                                     rng.gauss(0.5, 0.05)))
                                exact = int(marked and not weak
                                            and rng.random() < 0.95)
                                w.writerow({
                                    "source_id": f"s{sid}", "split": split,
                                    "arm": arm, "label": label,
                                    "generator": "sd21" if label else
                                    "real_coco", "view": view,
                                    "ufd_logit": f"{rng.gauss(0.6 if label else -0.6, 1.0):.4f}",
                                    "a_soft": f"{a:.4f}",
                                    "a_hard": f"{a:.4f}",
                                    "mean_abs_logit": "2.0",
                                    "mean_signed_logit":
                                        f"{(2*a-1)*2:.4f}",
                                    "a_soft_attacker": "0.5",
                                    "present": exact, "schema": 0,
                                    "exact": exact if arm == "ai_marked"
                                    else 0,
                                    "exact_attacker": exact if arm ==
                                    "real_attacker_marked" else 0,
                                    "agreement_text": "1.0" if exact else "0",
                                    "decoded": PAYLOAD4 if exact else "",
                                    "bit_logits": ""})
        results = evaluate4(raw, out, n_boot=50)
        assert results["override_sanity"] is False
        assert all(g["passed"] for g in results["sanity_gates"]), \
            results["sanity_gates"]
        rescue = results["methods"]["rescue_centered"]
        static = results["methods"]["static_fusion"]
        assert rescue["mean_primary_marked_recall_cal_fpr05"] > 0.5
        print(f"SYNTHETIC OK: corrected gates pass in partial-recovery "
              f"regime; rescue primary recall "
              f"{rescue['mean_primary_marked_recall_cal_fpr05']:.3f} vs "
              f"static {static['mean_primary_marked_recall_cal_fpr05']:.3f}; "
              f"no override")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--synthetic-test", action="store_true")
    ap.add_argument("--estimate-only", action="store_true")
    ap.add_argument("--out", default="/workspace/prior-work-results/q1-run4")
    ap.add_argument("--run2-dir",
                    default="/workspace/prior-work-results/q1-run2")
    ap.add_argument("--stages", default=",".join(STAGES))
    ap.add_argument("--n-shards", type=int, default=4)
    ap.add_argument("--n-real", type=int, default=2400)
    ap.add_argument("--n-ai-per-gen", type=int, default=320)
    ap.add_argument("--n-pairs", type=int, default=250,
                    help="treering/stablesig marked+unmarked pairs")
    ap.add_argument("--waves-n", type=int, default=500,
                    help="waves images per arm")
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--sd-model", default=SD_MODEL_DEFAULT)
    ap.add_argument("--stablesig-key", default=STABLESIG_KEY)
    ap.add_argument("--max-stage-gpu-hours", type=float, default=2.0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if args.synthetic_test:
        synthetic_test()
        return
    if args.estimate_only:
        print_estimate()
        return
    stages = [s.strip() for s in args.stages.split(",") if s.strip()]
    unknown = set(stages) - set(STAGES)
    if unknown:
        die(f"unknown stages {unknown}; choose from {STAGES}")
    print(LICENCE_NOTES)
    print_estimate()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_preregistration4(out_dir, args)
    t0 = time.time()
    if "replication" in stages:
        stage_replication(args, out_dir)
    if "treering" in stages:
        stage_treering(args, out_dir)
    if "stablesig" in stages:
        stage_stablesig(args, out_dir)
    if "waves" in stages:
        stage_waves(args, out_dir)
    if "evaluate" in stages:
        stage_evaluate(args, out_dir)
    record = {"seed": SEED4, "stages": stages, "sd_model": args.sd_model,
              "runtime_seconds": time.time() - t0,
              "feasibility_registry": FEASIBILITY,
              "cost_estimate": estimate()}
    (out_dir / "run_record_run4.json").write_text(
        json.dumps(record, indent=2, default=str))
    sums = []
    for p in sorted(out_dir.rglob("*")):
        if p.is_file() and "downloads" not in p.parts:
            sums.append(f"{run2.sha256_file(p)}  "
                        f"{p.relative_to(out_dir)}")
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
    log(f"ALL DONE in {(time.time() - t0) / 60:.1f} min. Export {out_dir} "
        f"before stopping the pod.")


if __name__ == "__main__":
    main()
