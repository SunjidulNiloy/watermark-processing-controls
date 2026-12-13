#!/usr/bin/env python3
"""Q1 validation RUN2: UFD + TrustMark soft-decoder gate/rescue, fresh lockbox.

WHY RUN2 EXISTS (run1 defects, see results/ufd-trustmark-run1/DEBUG_ANALYSIS.md):
 1. Run1 primary endpoint was any-view MAX of raw UFD logits; the lowres32 view
    scores real COCO *higher* than AI (AUC 0.345), so any-view AUC collapsed to
    0.370 despite identity AUC 0.597.  -> Run2: PER-VIEW primary evaluation.
    No any-view max anywhere.  Optional multi-view score = pre-registered mean
    of per-view calibrated probabilities (secondary only).
 2. Run1 gate/rescue mixed score scales (raw logit vs bounded fusion logit;
    zp + B*p_rescue with p_rescue~0.56 on reals) -> marked recall 0.126/0.362
    artefacts.  -> Run2: ALL fusion in probability space.  p_passive is Platt-
    calibrated per view on the fit split; gate_prob = (1-w)*p_passive + w*F;
    rescue_centered = sigmoid(logit(p_passive) + B*(p_rescue - p0)).
 3. Run1 watermark signal was binary (public decode() secret string after BCH:
    exact or nothing), so gate/rescue could only tie static fusion at a ceiling.
    -> Run2: SOFT decoder signal.  TrustMark's public decode() thresholds the
    raw 100-bit decoder output internally:
        secret_binaryarray = (self.decoder.decoder(stego) > 0)
    (adobe/trustmark python/trustmark/trustmark.py, decode()).  Run2 calls
    tm.decoder.decoder(...) directly (batched) to get pre-BCH bit logits, and
    tm.ecc.encode_text([payload]) for the expected 100-bit codeword.  Soft
    agreement a_soft = mean_i sigmoid(s_i * logit_i), s_i = 2*bit_i - 1, is a
    graded reliability signal in [0,1] (0.5 = no information).  Exact/present/
    schema are still derived via tm.ecc.decode_bitstream on the hard bits,
    replicating decode()'s fallback-schema behaviour, and batched extraction is
    validated against tm.decode() on sample images before scoring (hard gate).
 4. Run1 views were ceiling/floor (identity/crop80 exact recovery 100%,
    lowres32 0%).  -> Run2 attack sweep targets PARTIAL recovery (exact rate
    roughly 20-80%): jpeg70/50/30/10, resize50/25, crop70/50, blur, noise,
    rotation; identity + lowres32 kept as ceiling/floor controls only.
    Strengths are fixed a priori from run1 recovery rates (jpeg50 exact 87.2%
    -> add jpeg30/10; crop80 100% -> crop70/50; lowres32 0% -> resize25/50).
    No attack strength is tuned on run2 data.
 5. Run1 UFD pipeline had a QuickGELU mismatch (open_clip 'ViT-L-14' + OpenAI
    weights builds plain GELU) and an extra centre-crop/256-bilinear step.
    -> Run2: 'ViT-L-14-quickgelu' + pretrained='openai' (open_clip docs: use
    the -quickgelu definition for OpenAI weights), official fc probe on
    unnormalised encode_image features (as in official validate.py path).
    Remaining documented deviation: all arms share a common 256x256 centre-
    crop geometry before model-specific preprocessing, so marked/unmarked/
    attacker arms differ only by the watermark, not by geometry.
 6. Run1 had no attacker control.  -> Run2 arm real_attacker_marked: real
    photos watermarked with a WRONG payload.  A binary "watermark present =>
    AI" rule (present_union baseline) flags these; a payload-specific
    reliability gate should not.  This tests the photographic-safety claim.
 7. Run1 test split was reused for diagnosis.  -> Run2 uses FRESH SOURCES:
    Defactify TEST split shards (run1 used validation), fresh seed, fresh
    payload.  Caption-group-disjoint fit/tune/calibrate/test splits with a
    larger calibrate/test real count (target cal ~600, test ~840 reals vs
    run1 315/452) for less coarse 1%-FPR thresholds.
 8. Run1 continued despite tune-split collapse being visible in its log.
    -> Run2 HARD SANITY GATES abort before test evaluation if: identity UFD
    tune AUC < 0.55; gate/rescue tune primary-view TPR@5% collapsed
    (< max(static-0.25, static/2); moderate underperformance is a result);
    calibration threshold above marked tune median score; soft-signal or
    batched-decode validation fails; marked identity exact recovery <= 0.90.
    --override-sanity exists for diagnosis only and is recorded in outputs.

PRE-REGISTERED PRIMARY ENDPOINT (fixed before scoring):
 Primary views (expected partial recovery): jpeg30, resize25, crop50, blur2,
 noise15, rotate10.  Primary metric: mean over primary views of marked-arm
 recall at per-view calibrated 5% FPR thresholds (thresholds from calibrate-
 split real arm only), plus mean marked AUC.  Primary comparisons (paired
 source bootstrap on test): gate_prob - static_fusion,
 rescue_centered - static_fusion, rescue_centered - confidence_union,
 gate_prob - confidence_union; and attacker-arm FPR of gate_prob vs
 present_union (safety).  All views/methods are reported per-view regardless.

METHODS (all scores in [0,1] probability space):
 ufd_only            p_passive (per-view Platt of UFD logit, fit split)
 static_fusion       F = logistic([logit(p_passive), 2*a_soft-1])  (fit)
 confidence_union    sigmoid(logit(p_passive) + B*max(0, 2*a_soft-1)), B tuned
 complete_union      max(p_passive, 0.999 if exact expected payload else 0)
 present_union       max(p_passive, 0.999 if any watermark present else 0)
 gate_prob           (1-w)*p_passive + w*F, w = clip((|2a-1|-d)/(1-d),0,1)^g
                     with a = a_soft; delta/gamma tuned on tune split
 rescue_centered     sigmoid(logit(p_passive) + B*(p_rescue - p0));
                     p_rescue = logistic on soft decoder features (fit),
                     p0 = mean p_rescue on fit real rows, B tuned
Static/rescue/Platt fitting excludes the attacker arm (it is a safety test,
not training data).  Tuning objective: mean primary-view marked TPR@FPR<=5%
on the tune split.  Test split is evaluated once, after sanity gates pass.

COHORT: Defactify/MS-COCOAI TEST split, first --n-shards parquet shards
discovered via the HF API at the pinned revision (fallback: conventional
shard filenames), size-capped downloads.  Sample: --n-real real (default
2400) + --n-ai-per-gen x 5 generators (default 320 -> 1600 AI).  Arms:
real + real_attacker_marked (wrong payload) for real sources;
ai_unmarked + ai_marked (expected payload) for AI sources.
Licence: dataset card states no clear licence; COCO terms apply to reals.
Research use only; do NOT redistribute images.  Preserve scores/manifest/
hashes only.

BUDGET: A40 pod, target <90 min wall, downloads capped (<=4 shards x 720 MB
+ CLIP ~0.89 GB if not cached + fc probe 4 KB).  Batched CLIP + batched
TrustMark decoder; PIL attack generation is the main CPU cost.
Rows default: (2400*2 + 1600*2) arm-images x 13 views = 104,000.

OUTPUTS: manifest.csv, scores_raw.csv, scores_by_method.csv (per view),
results.json, SUMMARY.md, run_record.json, SHA256SUMS.txt, PREREGISTRATION.md
(written before scoring).  Resumable: downloads/manifest/raw scores cached;
rerunning skips completed stages.  Fails loudly on schema/hash/gate problems.

Self-test (no torch/numpy/GPU needed):
  python3 run_q1_validation_run2.py --self-test
Synthetic end-to-end evaluation test:
  python3 run_q1_validation_run2.py --synthetic-test
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import random
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

SEED = 20261214                      # fresh seed (run1: 20261213)
PAYLOAD = "Q1WM2027"                 # fresh expected payload, 8 ASCII chars
ATTACKER_PAYLOAD = "ATTACK26"        # wrong payload on real photos
VIEWS = ["identity", "jpeg70", "jpeg50", "jpeg30", "jpeg10",
         "resize50", "resize25", "crop70", "crop50",
         "blur2", "noise15", "rotate10", "lowres32"]
PRIMARY_VIEWS = ["jpeg30", "resize25", "crop50", "blur2", "noise15", "rotate10"]
CONTROL_VIEWS = ["identity", "lowres32"]   # ceiling / floor controls
METHODS = ["ufd_only", "static_fusion", "confidence_union", "complete_union",
           "present_union", "gate_prob", "rescue_centered"]
ARMS_REAL = ["real", "real_attacker_marked"]
ARMS_AI = ["ai_unmarked", "ai_marked"]
GENERATORS = {0: "real_coco", 1: "sd21", 2: "sdxl", 3: "sd3",
              4: "dalle3", 5: "midjourney"}
SPLIT_FRACTIONS = [("fit", 0.25), ("tune", 0.15),
                   ("calibrate", 0.25), ("test", 0.35)]

DEFACTIFY_REPO = "wx0111/Defactify_Image_Dataset"
DEFACTIFY_REV = "f76c64e418c55491275679b92693760b66a1c265"
SHARD_CAP_BYTES = 720_000_000
UFD_COMMIT = "030495aea3300a8b54c0ec37ec7fe1dd7e63c619"
UFD_FC_URL = ("https://raw.githubusercontent.com/WisconsinAIVision/"
              f"UniversalFakeDetect/{UFD_COMMIT}/pretrained_weights/fc_weights.pth")
UFD_FC_SIZE = 4083
CLIP_MODEL = "ViT-L-14-quickgelu"    # QuickGELU fix for OpenAI weights
CLIP_PRETRAINED = "openai"

LICENCE_NOTES = """
LICENCE / PROVENANCE NOTES (read before running):
- Defactify/MS-COCOAI TEST split: dataset card states no clear licence;
  licence queries directed to the authors. Real images are MS-COCO (own
  terms). Research use only here; do NOT redistribute downloaded images.
- UniversalFakeDetect: official repo (MIT); fc_weights.pth pinned by commit.
- CLIP ViT-L/14 backbone: OpenAI weights via open_clip, -quickgelu config.
- TrustMark Q BCH_5: MIT (Adobe/CAI); model files fetched by the package.
  Soft bit logits via tm.decoder.decoder (pre-BCH), expected codeword via
  tm.ecc.encode_text; validated against public tm.decode() before scoring.
"""


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def die(msg):
    print(f"FATAL: {msg}", file=sys.stderr, flush=True)
    sys.exit(1)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest, max_bytes, expected_size=None):
    """Idempotent download with size cap; prints size + sha256."""
    dest = Path(dest)
    if dest.is_file() and dest.stat().st_size > 0:
        log(f"cached: {dest.name} ({dest.stat().st_size:,} bytes) "
            f"sha256={sha256_file(dest)}")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    log(f"downloading {url} -> {dest} (cap {max_bytes:,} bytes)")
    req = urllib.request.Request(url, headers={"User-Agent": "research-validation/2.0"})
    total = 0
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
        clen = resp.headers.get("Content-Length")
        if clen and int(clen) > max_bytes:
            die(f"{url}: Content-Length {clen} exceeds cap {max_bytes}")
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                tmp.unlink(missing_ok=True)
                die(f"{url}: exceeded cap {max_bytes} bytes; aborted")
            out.write(chunk)
    if expected_size is not None and total != expected_size:
        tmp.unlink(missing_ok=True)
        die(f"{url}: size {total} != expected {expected_size}")
    tmp.replace(dest)
    log(f"done: {dest.name} {total:,} bytes sha256={sha256_file(dest)}")
    return dest


# --------------------------------------------------------------------------
# Pure-python metrics / models (unit-testable without numpy/torch)
# --------------------------------------------------------------------------

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def logit(p, eps=1e-6):
    p = min(max(p, eps), 1.0 - eps)
    return math.log(p / (1.0 - p))


def auc_score(y, s):
    """Rank AUC with tie handling. y in {0,1}, higher s = more AI-like."""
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
        r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            avg_rank[k] = r
        i = j + 1
    rank_sum_pos = sum(r for (_, yi), r in zip(order, avg_rank) if yi == 1)
    n1, n0 = len(pos), len(neg)
    return (rank_sum_pos - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def tpr_at_fpr(y, s, max_fpr):
    """Max TPR over thresholds with achieved FPR <= max_fpr (predict >= thr)."""
    pos = sorted([si for yi, si in zip(y, s) if yi == 1], reverse=True)
    neg = sorted([si for yi, si in zip(y, s) if yi == 0], reverse=True)
    if not pos or not neg:
        return float("nan"), float("nan")
    best_tpr, best_fpr = 0.0, 0.0
    # sweep thresholds in decreasing order, updating counts incrementally
    pairs = sorted(zip(s, y), reverse=True)
    tp = fp = 0
    i = 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            if pairs[j][1] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        fpr = fp / len(neg)
        if fpr <= max_fpr:
            tpr = tp / len(pos)
            if tpr > best_tpr:
                best_tpr, best_fpr = tpr, fpr
        i = j
    return best_tpr, best_fpr


def threshold_at_fpr(neg_scores, target_fpr):
    """Smallest threshold with FPR <= target on calibration negatives."""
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


def wilson_ci(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def median(vals):
    if not vals:
        return float("nan")
    v = sorted(vals)
    m = len(v) // 2
    return v[m] if len(v) % 2 else 0.5 * (v[m - 1] + v[m])


def gate_weight(a, delta, gamma):
    """Reliability gate weight: 0 in dead zone around a=0.5, 1 at a in {0,1}."""
    x = (abs(2.0 * a - 1.0) - delta) / max(1.0 - delta, 1e-9)
    x = min(max(x, 0.0), 1.0)
    return x ** gamma


def soft_agreement(bit_logits, expected_bits):
    """Graded agreement of pre-BCH bit logits with expected codeword.

    a_soft = mean_i sigmoid(s_i * logit_i), s_i = 2*bit_i - 1.
    0.5 = no information, ->1 = confident exact codeword, ->0 = confident
    anti-codeword.  Also returns hard agreement, mean |logit| (reliability),
    and mean signed logit (LLR-like margin)."""
    if len(bit_logits) != len(expected_bits) or not bit_logits:
        die(f"soft_agreement: length mismatch {len(bit_logits)} vs "
            f"{len(expected_bits)}")
    a_soft = a_hard = margin = signed = 0.0
    for lg, bit in zip(bit_logits, expected_bits):
        s = 2.0 * float(bit) - 1.0
        a_soft += sigmoid(s * lg)
        a_hard += 1.0 if (lg > 0) == (bit == 1) else 0.0
        margin += abs(lg)
        signed += s * lg
    n = len(bit_logits)
    return {"a_soft": a_soft / n, "a_hard": a_hard / n,
            "mean_abs_logit": margin / n, "mean_signed_logit": signed / n}


def payload_agreement(decoded, expected=PAYLOAD):
    """Run1-style 7-bit ASCII agreement (kept only as a diagnostic column)."""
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


def fit_logistic(X, y, l2=1.0, epochs=800, lr=0.5):
    """L2 logistic regression, full-batch GD on standardised features.

    More epochs than run1 (300) for proper convergence; coefficients are
    recorded in results.json.  Pure python by design (inspectable, testable).
    """
    n, d = len(X), len(X[0])
    mean = [sum(row[j] for row in X) / n for j in range(d)]
    std = []
    for j in range(d):
        var = sum((row[j] - mean[j]) ** 2 for row in X) / n
        std.append(math.sqrt(var) or 1.0)
    Z = [[(row[j] - mean[j]) / std[j] for j in range(d)] for row in X]
    w = [0.0] * d
    b = 0.0
    prev_loss = None
    for epoch in range(epochs):
        gw = [0.0] * d
        gb = 0.0
        loss = 0.0
        for zi, yi in zip(Z, y):
            p = sigmoid(sum(wj * zj for wj, zj in zip(w, zi)) + b)
            p_c = min(max(p, 1e-12), 1 - 1e-12)
            loss -= yi * math.log(p_c) + (1 - yi) * math.log(1 - p_c)
            err = p - yi
            for j in range(d):
                gw[j] += err * zi[j]
            gb += err
        for j in range(d):
            w[j] -= lr * (gw[j] / n + l2 * w[j] / n)
        b -= lr * gb / n
        loss /= n
        if prev_loss is not None and abs(prev_loss - loss) < 1e-10:
            break
        prev_loss = loss
    return {"w": w, "b": b, "mean": mean, "std": std,
            "epochs_run": epoch + 1, "final_loss": prev_loss}


def predict_logistic(model, x):
    z = [(x[j] - model["mean"][j]) / model["std"][j] for j in range(len(x))]
    return sigmoid(sum(wj * zj for wj, zj in zip(model["w"], z)) + model["b"])


def fit_platt(scores, y):
    """1-d logistic (Platt) calibration: p = sigmoid(a*score + b)."""
    m = fit_logistic([[s] for s in scores], y, l2=0.01, epochs=800)
    a = m["w"][0] / m["std"][0]
    b = m["b"] - m["w"][0] * m["mean"][0] / m["std"][0]
    return {"a": a, "b": b}


def paired_bootstrap_diff(units, stat_fn, n_boot=1000, seed=SEED):
    rng = random.Random(seed)
    vals = []
    n = len(units)
    for _ in range(n_boot):
        sample = [units[rng.randrange(n)] for _ in range(n)]
        try:
            v = stat_fn(sample)
        except Exception:
            continue
        if v == v:
            vals.append(v)
    if not vals:
        return {"mean": float("nan"), "ci95": [float("nan")] * 2, "n_boot": 0}
    vals.sort()
    return {"mean": sum(vals) / len(vals),
            "ci95": [vals[int(0.025 * len(vals))],
                     vals[min(len(vals) - 1, int(0.975 * len(vals)))]],
            "n_boot": len(vals)}


# --------------------------------------------------------------------------
# Cohort construction (fresh sources: Defactify TEST split)
# --------------------------------------------------------------------------

def caption_group(caption):
    norm = " ".join(str(caption).lower().split())
    return hashlib.sha256(norm.encode()).hexdigest()[:16]


def split_of_group(group, seed=SEED):
    """Deterministic caption-group split (fractions in SPLIT_FRACTIONS)."""
    h = int(hashlib.sha256((group + str(seed)).encode()).hexdigest()[:8], 16)
    r = (h % 10000) / 10000.0
    acc = 0.0
    for name, frac in SPLIT_FRACTIONS:
        acc += frac
        if r < acc:
            return name
    return SPLIT_FRACTIONS[-1][0]


def discover_test_shards(n_shards):
    """List Defactify test-split parquet shards at the pinned revision.

    Primary: HF API tree listing.  Fallback: conventional shard filenames
    (test split has 45,000 rows; validation had 2 shards / 9,000 rows, so
    test is expected to have 10 shards of ~4,500 rows).  Fails loudly with
    the discovered listing if neither works -- never guesses silently.
    """
    api = (f"https://huggingface.co/api/datasets/{DEFACTIFY_REPO}"
           f"/tree/{DEFACTIFY_REV}/data")
    try:
        req = urllib.request.Request(
            api, headers={"User-Agent": "research-validation/2.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            entries = json.loads(resp.read().decode())
        paths = sorted(e["path"] for e in entries
                       if e.get("type") == "file"
                       and "/test-" in e.get("path", "")
                       and e["path"].endswith(".parquet"))
        if paths:
            log(f"HF API: {len(paths)} test shards at pinned revision; "
                f"using first {n_shards}: {paths[:n_shards]}")
            return paths[:n_shards]
        log(f"HF API listing had no test shards: "
            f"{[e.get('path') for e in entries][:20]}")
    except Exception as exc:
        log(f"HF API shard discovery failed ({exc}); trying conventional names")
    fallback = [f"data/test-{i:05d}-of-00010.parquet" for i in range(n_shards)]
    log(f"fallback shard names: {fallback}")
    return fallback


def build_manifest(parquet_paths, out_dir, n_real, n_ai_per_gen):
    manifest_path = out_dir / "manifest.csv"
    if manifest_path.is_file():
        with open(manifest_path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        log(f"cached manifest: {len(rows)} sources")
        return rows
    try:
        import pyarrow.parquet as pq
    except ImportError:
        die("pyarrow missing: pip install pyarrow==16.1.0 (see RUNBOOK_RUN2)")
    pool = []
    for si, path in enumerate(parquet_paths):
        table = pq.read_table(path, columns=["Caption", "Label_A", "Label_B"])
        caps = table["Caption"].to_pylist()
        la = table["Label_A"].to_pylist()
        lb = table["Label_B"].to_pylist()
        for ri in range(len(caps)):
            pool.append((si, ri, caps[ri], int(la[ri]), int(lb[ri])))
        log(f"shard {si}: {len(caps)} rows")
    rng = random.Random(SEED)
    rng.shuffle(pool)
    quotas = {0: n_real}
    for g in range(1, 6):
        quotas[g] = n_ai_per_gen
    picked, counts = [], defaultdict(int)
    for si, ri, cap, la, lb in pool:
        if counts[lb] >= quotas.get(lb, 0):
            continue
        grp = caption_group(cap)
        picked.append({
            "source_id": f"defactify-test-s{si}-r{ri}",
            "shard": si, "row": ri, "caption_group": grp,
            "split": split_of_group(grp),
            "label": la, "generator": GENERATORS.get(lb, f"label_b_{lb}"),
            "label_b": lb,
        })
        counts[lb] += 1
        if all(counts[g] >= quotas[g] for g in quotas):
            break
    short = {g: (counts[g], quotas[g]) for g in quotas if counts[g] < quotas[g]}
    if short:
        die(f"cohort quota shortfall (got, wanted) by Label_B: {short}. "
            f"Increase --n-shards or reduce --n-real/--n-ai-per-gen.")
    by_split = defaultdict(lambda: defaultdict(int))
    group_split = {}
    for r in picked:
        by_split[r["split"]][r["label"]] += 1
        if group_split.setdefault(r["caption_group"], r["split"]) != r["split"]:
            die("caption group leaked across splits (bug)")
    for split, _ in SPLIT_FRACTIONS:
        if by_split[split][0] < 100 or by_split[split][1] < 100:
            die(f"split {split} too small: {dict(by_split[split])}")
        log(f"split {split}: real={by_split[split][0]} ai={by_split[split][1]}")
    with open(manifest_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(picked[0].keys()))
        w.writeheader()
        w.writerows(picked)
    log(f"manifest written: {len(picked)} sources -> {manifest_path}")
    return picked


def load_images(parquet_paths, manifest):
    """Decode sampled images to common 256x256 centre-crop geometry."""
    import pyarrow.parquet as pq
    from PIL import Image
    wanted = defaultdict(set)
    for r in manifest:
        wanted[int(r["shard"])].add(int(r["row"]))
    images, native = {}, {}
    for si, path in enumerate(parquet_paths):
        table = pq.read_table(path, columns=["Image"])
        cells = table["Image"].to_pylist()
        for ri in sorted(wanted[si]):
            cell = cells[ri]
            raw = cell["bytes"] if isinstance(cell, dict) else cell
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            sid = f"defactify-test-s{si}-r{ri}"
            native[sid] = f"{im.width}x{im.height}"
            side = min(im.width, im.height)
            left, top = (im.width - side) // 2, (im.height - side) // 2
            images[sid] = im.crop((left, top, left + side, top + side)).resize(
                (256, 256), Image.BILINEAR)
        log(f"decoded shard {si}: {len(wanted[si])} images")
    return images, native


def apply_view(im, view, source_id=""):
    """Attack/edit views.  Deterministic per (source, view) for noise.

    Strengths fixed a priori from run1 recovery (see module docstring):
    jpeg50 exact 87.2% -> sweep 70/50/30/10; crop80 100% -> crop70/50
    (centre crop, resize back); lowres32 0% -> resize50 (128px) / resize25
    (64px) down-up; blur sigma=2; gaussian noise sigma=15/255; rotation 10deg
    (expand=False, fill=black -- geometric desync attack)."""
    from PIL import Image, ImageFilter
    w, h = im.size
    if view == "identity":
        return im.copy()
    if view.startswith("jpeg"):
        q = int(view[4:])
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=q)
        return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    if view.startswith("resize"):
        pct = int(view[6:]) / 100.0
        small = max(8, int(round(w * pct)))
        return im.resize((small, small), Image.BILINEAR).resize(
            (w, h), Image.BILINEAR)
    if view.startswith("crop"):
        pct = int(view[4:]) / 100.0
        side = int(round(w * pct))
        left, top = (w - side) // 2, (h - side) // 2
        return im.crop((left, top, left + side, top + side)).resize(
            (w, h), Image.BILINEAR)
    if view == "blur2":
        return im.filter(ImageFilter.GaussianBlur(radius=2.0))
    if view == "noise15":
        import numpy as np
        seed = int(hashlib.sha256(
            f"{SEED}:{source_id}:{view}".encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        arr = np.asarray(im).astype(np.float32)
        arr += rng.normal(0.0, 15.0, arr.shape).astype(np.float32)
        return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    if view == "rotate10":
        return im.rotate(10.0, resample=Image.BILINEAR, expand=False,
                         fillcolor=(0, 0, 0))
    if view == "lowres32":
        return im.resize((32, 32), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    die(f"unknown view {view}")


def psnr_db(im_a, im_b):
    import numpy as np
    a = np.asarray(im_a).astype(np.float64)
    b = np.asarray(im_b).astype(np.float64)
    mse = float(np.mean((a - b) ** 2))
    if mse <= 0:
        return float("inf")
    return 10.0 * math.log10(255.0 ** 2 / mse)


# --------------------------------------------------------------------------
# Raw scoring: UFD logit + TrustMark soft bit logits per source/arm/view
# --------------------------------------------------------------------------

def expected_codeword(tm, payload):
    """Expected 100-bit codeword via TrustMark datalayer (tm.ecc)."""
    bits = tm.ecc.encode_text([payload])[0]
    bits = [int(b) for b in bits]
    if len(bits) != 100:
        die(f"expected codeword length {len(bits)} != 100")
    return bits


def soft_decode_batch(tm, pil_images, device):
    """Batched pre-BCH bit logits via tm.decoder.decoder (see docstring).

    Replicates TrustMark.decode()'s preprocessing exactly: centre-region
    selection (get_the_image_for_processing), resize to model_resolution_dec
    (245 for Q) BILINEAR, ToTensor *2-1.  Returns list of 100-float lists."""
    import torch
    from PIL import Image
    from torchvision import transforms
    tensors = []
    for im in pil_images:
        region = tm.get_the_image_for_processing(im)
        region = region.resize(
            (tm.model_resolution_dec, tm.model_resolution_dec), Image.BILINEAR)
        tensors.append(transforms.ToTensor()(region) * 2.0 - 1.0)
    batch = torch.stack(tensors).to(device)
    with torch.no_grad():
        logits = tm.decoder.decoder(batch)
    logits = logits.detach().float().cpu().tolist()
    if logits and len(logits[0]) != 100:
        die(f"decoder output width {len(logits[0])} != 100 bits")
    return logits


def hard_decode_fields(tm, bit_logits):
    """exact/present/schema/decoded from hard bits via tm.ecc datalayer.

    Replicates TrustMark.decode() including FALLBACK_ALL_SCHEMAS version-bit
    retries, without re-running the neural decoder."""
    import numpy as np
    hard = np.array([[1 if v > 0 else 0 for v in bit_logits]], dtype=bool)
    secret, detected, version = tm.ecc.decode_bitstream(hard, "text")[0]
    if not detected:
        for m in [x for x in range(0, 3) if x != version]:
            trial = hard.copy()
            trial[0][-2] = bool(m & 2)
            trial[0][-1] = bool(m & 1)
            secret, detected, version = tm.ecc.decode_bitstream(
                trial, "text")[0]
            if detected:
                break
        if not detected:
            return "", 0, -1
    return secret or "", int(bool(detected)), int(version)


def validate_soft_extraction(tm, sample_marked, device):
    """Hard gate: batched soft extraction must agree with public tm.decode().

    sample_marked: list of PIL images watermarked with PAYLOAD (identity).
    Checks hard-bit secret recovery and soft agreement sanity."""
    if not sample_marked:
        die("validate_soft_extraction: no sample images")
    logits = soft_decode_batch(tm, sample_marked, device)
    expected = expected_codeword(tm, PAYLOAD)
    ok = 0
    for im, lg in zip(sample_marked, logits):
        secret_pub, present_pub, schema_pub = tm.decode(im)
        secret_soft, present_soft, schema_soft = hard_decode_fields(tm, lg)
        a = soft_agreement(lg, expected)["a_soft"]
        log(f"soft-validation: public=({secret_pub!r},{present_pub},"
            f"{schema_pub}) soft=({secret_soft!r},{present_soft},"
            f"{schema_soft}) a_soft={a:.4f}")
        if secret_pub == PAYLOAD and secret_soft == PAYLOAD and a > 0.8:
            ok += 1
    if ok < len(sample_marked):
        die(f"soft extraction validation failed: {ok}/{len(sample_marked)} "
            f"samples agree with tm.decode(). Do not score; inspect "
            f"trustmark version/API on this pod.")
    log(f"soft extraction validated on {ok} marked identity samples")
    return expected


def score_raw(manifest, images, fc_path, out_dir, batch_size):
    raw_path = out_dir / "scores_raw.csv"
    done = set()
    if raw_path.is_file():
        with open(raw_path, newline="") as fh:
            for r in csv.DictReader(fh):
                done.add((r["source_id"], r["arm"], r["view"]))
        log(f"cached raw scores: {len(done)} rows")
    work = []
    for r in manifest:
        arms = ARMS_REAL if int(r["label"]) == 0 else ARMS_AI
        for arm in arms:
            for view in VIEWS:
                if (r["source_id"], arm, view) not in done:
                    work.append((r, arm, view))
    if not work:
        log("raw scoring already complete")
        return raw_path, {}
    log(f"raw scoring {len(work)} source/arm/view rows")

    import torch
    if not torch.cuda.is_available():
        die("CUDA not available; this script is for the RunPod A40 pod")
    device = "cuda"
    log(f"GPU: {torch.cuda.get_device_name(0)} torch={torch.__version__}")

    from trustmark import TrustMark
    tm = TrustMark(verbose=False, model_type="Q",
                   encoding_type=TrustMark.Encoding.BCH_5)
    if hasattr(tm, "device"):
        log(f"trustmark device={tm.device} "
            f"model_resolution_dec={tm.model_resolution_dec}")

    # --- Encode marked arms once per source (in memory) + PSNR diagnostics ---
    marked_cache = {}
    psnr_vals = {"ai_marked": [], "real_attacker_marked": []}
    need = {(r["source_id"], arm) for r, arm, _ in work
            if arm in ("ai_marked", "real_attacker_marked")}
    by_id = {r["source_id"]: r for r in manifest}
    t0 = time.time()
    for i, (sid, arm) in enumerate(sorted(need)):
        payload = PAYLOAD if arm == "ai_marked" else ATTACKER_PAYLOAD
        marked = tm.encode(images[sid], payload)
        marked_cache[(sid, arm)] = marked
        if len(psnr_vals[arm]) < 200:
            psnr_vals[arm].append(psnr_db(images[sid], marked))
        if (i + 1) % 1000 == 0:
            log(f"trustmark encode {i + 1}/{len(need)} "
                f"({time.time() - t0:.0f}s)")
    psnr_summary = {arm: {"mean_psnr_db": (sum(v) / len(v) if v else None),
                          "n_sampled": len(v)}
                    for arm, v in psnr_vals.items()}
    log(f"watermark PSNR (sampled): {psnr_summary}")

    # --- Validate soft extraction against public decode() (hard gate) ---
    sample = [marked_cache[k] for k in sorted(marked_cache)
              if k[1] == "ai_marked"][:4]
    expected_bits = validate_soft_extraction(tm, sample, device)
    attacker_bits = expected_codeword(tm, ATTACKER_PAYLOAD)

    # --- UFD: open_clip ViT-L-14-quickgelu (OpenAI weights) + fc probe ---
    import open_clip
    clip_model, _, preprocess = open_clip.create_model_and_transforms(
        CLIP_MODEL, pretrained=CLIP_PRETRAINED)
    clip_model = clip_model.to(device).eval()
    fc_state = torch.load(fc_path, map_location="cpu", weights_only=True)
    if isinstance(fc_state, dict) and "weight" not in fc_state:
        for v in fc_state.values():
            if isinstance(v, dict) and "weight" in v:
                fc_state = v
                break
    if "weight" not in fc_state:
        die(f"unexpected fc_weights structure: {list(fc_state)[:10]}")
    fc_w = fc_state["weight"].float().to(device)
    fc_b = fc_state["bias"].float().to(device)
    if fc_w.shape != (1, 768):
        die(f"fc weight shape {tuple(fc_w.shape)} != (1,768)")
    log(f"UFD probe loaded: official fc_weights on {CLIP_MODEL} features "
        f"(unnormalised encode_image, official validate.py path)")

    fields = ["source_id", "split", "arm", "label", "generator", "view",
              "ufd_logit", "a_soft", "a_hard", "mean_abs_logit",
              "mean_signed_logit", "a_soft_attacker", "present", "schema",
              "exact", "exact_attacker", "agreement_text", "decoded",
              "bit_logits"]
    mode = "a" if raw_path.is_file() else "w"
    with open(raw_path, mode, newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        if mode == "w":
            writer.writeheader()
        t0 = time.time()
        for start in range(0, len(work), batch_size):
            chunk = work[start:start + batch_size]
            pil_views = []
            for r, arm, view in chunk:
                base = (marked_cache[(r["source_id"], arm)]
                        if arm in ("ai_marked", "real_attacker_marked")
                        else images[r["source_id"]])
                pil_views.append(apply_view(base, view, r["source_id"]))
            tensors = torch.stack(
                [preprocess(im) for im in pil_views]).to(device)
            with torch.no_grad():
                feats = clip_model.encode_image(tensors).float()
                zp_list = (feats @ fc_w.T + fc_b).squeeze(1).cpu().tolist()
            bit_logits_list = soft_decode_batch(tm, pil_views, device)
            for (r, arm, view), zp, bl in zip(chunk, zp_list, bit_logits_list):
                soft = soft_agreement(bl, expected_bits)
                soft_att = soft_agreement(bl, attacker_bits)
                secret, present, schema = hard_decode_fields(tm, bl)
                writer.writerow({
                    "source_id": r["source_id"], "split": r["split"],
                    "arm": arm, "label": r["label"],
                    "generator": r["generator"], "view": view,
                    "ufd_logit": f"{zp:.6f}",
                    "a_soft": f"{soft['a_soft']:.6f}",
                    "a_hard": f"{soft['a_hard']:.6f}",
                    "mean_abs_logit": f"{soft['mean_abs_logit']:.6f}",
                    "mean_signed_logit": f"{soft['mean_signed_logit']:.6f}",
                    "a_soft_attacker": f"{soft_att['a_soft']:.6f}",
                    "present": present, "schema": schema,
                    "exact": int(secret == PAYLOAD and present == 1),
                    "exact_attacker": int(secret == ATTACKER_PAYLOAD
                                          and present == 1),
                    "agreement_text": f"{payload_agreement(secret):.6f}",
                    "decoded": secret,
                    # preserved for reanalysis: 100 soft bit logits
                    "bit_logits": " ".join(f"{v:.4f}" for v in bl),
                })
            fh.flush()
            done_n = start + len(chunk)
            if done_n % (batch_size * 20) < batch_size or done_n == len(work):
                rate = done_n / max(time.time() - t0, 1e-9)
                eta = (len(work) - done_n) / rate
                log(f"scored {done_n}/{len(work)} rows ({rate:.1f} rows/s, "
                    f"eta {eta:.0f}s)")
                if eta > 75 * 60 and done_n < len(work) // 2:
                    log("WARNING: scoring ETA >75 min at <50% complete; "
                        "consider stopping and reducing cohort/views "
                        "(budget guard, not a hard abort)")
    log(f"raw scores complete -> {raw_path}")
    return raw_path, psnr_summary


# --------------------------------------------------------------------------
# Fitting / tuning / calibration / sanity gates / lockbox evaluation
# --------------------------------------------------------------------------

def decoder_features(row):
    a = float(row["a_soft"])
    return [a, max(0.0, 2 * a - 1), float(row["a_hard"]),
            float(row["mean_abs_logit"]), float(row["mean_signed_logit"]),
            float(row["present"]), float(row["exact"])]


def _rows(rows, split=None, arms=None, view=None):
    out = rows
    if split is not None:
        out = [r for r in out if r["split"] == split]
    if arms is not None:
        out = [r for r in out if r["arm"] in arms]
    if view is not None:
        out = [r for r in out if r["view"] == view]
    return out


def evaluate(raw_path, out_dir, n_boot, override_sanity=False):
    with open(raw_path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["label"] = int(r["label"])
    log(f"raw rows total={len(rows)} "
        + " ".join(f"{s}={len(_rows(rows, split=s))}"
                   for s, _ in SPLIT_FRACTIONS))

    # ---- Fit split: per-view Platt, static fusion, rescue model ----
    platt = {}
    for view in VIEWS:
        fit_v = _rows(rows, "fit", ("real", "ai_unmarked"), view)
        platt[view] = fit_platt([float(r["ufd_logit"]) for r in fit_v],
                                [r["label"] for r in fit_v])
    log(f"per-view Platt fit: { {v: (round(p['a'],3), round(p['b'],3)) for v,p in platt.items()} }")

    def p_passive(r):
        if "_pp" not in r:
            p = platt[r["view"]]
            r["_pp"] = sigmoid(p["a"] * float(r["ufd_logit"]) + p["b"])
        return r["_pp"]

    fit_rows = _rows(rows, "fit", ("real", "ai_unmarked", "ai_marked"))
    static_model = fit_logistic(
        [[logit(p_passive(r)), 2 * float(r["a_soft"]) - 1] for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    rescue_model = fit_logistic(
        [decoder_features(r) for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    fit_real = _rows(rows, "fit", ("real",))
    p0 = sum(predict_logistic(rescue_model, decoder_features(r))
             for r in fit_real) / len(fit_real)
    log(f"static coef w={static_model['w']} b={static_model['b']:.4f} "
        f"epochs={static_model['epochs_run']}; rescue p0(fit real)={p0:.4f}")

    def static_prob(r):
        if "_static" not in r:
            r["_static"] = predict_logistic(
                static_model,
                [logit(p_passive(r)), 2 * float(r["a_soft"]) - 1])
        return r["_static"]

    def rescue_prob(r):
        if "_pres" not in r:
            r["_pres"] = predict_logistic(rescue_model, decoder_features(r))
        return r["_pres"]

    def make_score(method, params):
        def score(r):
            pp = p_passive(r)
            a = float(r["a_soft"])
            if method == "ufd_only":
                return pp
            if method == "static_fusion":
                return static_prob(r)
            if method == "confidence_union":
                return sigmoid(logit(pp)
                               + params["confidence_B"] * max(0.0, 2 * a - 1))
            if method == "complete_union":
                return max(pp, 0.999 if int(r["exact"]) == 1 else 0.0)
            if method == "present_union":
                return max(pp, 0.999 if int(r["present"]) == 1 else 0.0)
            if method == "gate_prob":
                w = gate_weight(a, params["delta"], params["gamma"])
                return (1 - w) * pp + w * static_prob(r)
            if method == "rescue_centered":
                return sigmoid(logit(pp)
                               + params["rescue_B"] * (rescue_prob(r) - p0))
            die(f"unknown method {method}")
        return score

    # ---- Tune split: objective = mean primary-view marked TPR@FPR<=5% ----
    def tune_objective(score_fn):
        vals = []
        for view in PRIMARY_VIEWS:
            vr = _rows(rows, "tune", ("ai_marked", "real"), view)
            y = [1 if r["arm"] == "ai_marked" else 0 for r in vr]
            s = [score_fn(r) for r in vr]
            vals.append(tpr_at_fpr(y, s, 0.05)[0])
        return sum(vals) / len(vals), vals

    params = {"delta": 0.1, "gamma": 1.0, "confidence_B": 4.0, "rescue_B": 4.0}
    best = (-1.0, params["delta"], params["gamma"])
    for delta in [0.0, 0.05, 0.1, 0.2, 0.3, 0.45]:
        for gamma in [0.5, 1.0, 2.0, 4.0]:
            trial = dict(params, delta=delta, gamma=gamma)
            obj, _ = tune_objective(make_score("gate_prob", trial))
            if obj > best[0]:
                best = (obj, delta, gamma)
    params["delta"], params["gamma"] = best[1], best[2]
    log(f"tuned gate_prob delta={params['delta']} gamma={params['gamma']} "
        f"tune primary TPR@5%={best[0]:.4f}")
    for method, key in [("confidence_union", "confidence_B"),
                        ("rescue_centered", "rescue_B")]:
        best_b = (-1.0, None)
        for B in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]:
            trial = dict(params, **{key: B})
            obj, _ = tune_objective(make_score(method, trial))
            if obj > best_b[0]:
                best_b = (obj, B)
        params[key] = best_b[1]
        log(f"tuned {method} B={params[key]} tune primary TPR@5%={best_b[0]:.4f}")

    scorers = {m: make_score(m, params) for m in METHODS}
    tune_tpr = {}
    for m in METHODS:
        obj, per_view = tune_objective(scorers[m])
        tune_tpr[m] = {"mean_primary_tpr_at_fpr05": obj,
                       "per_primary_view": dict(zip(PRIMARY_VIEWS, per_view))}
        log(f"tune {m}: mean primary TPR@5%={obj:.4f}")

    # ---- Calibration thresholds: per method per view, cal real arm only ----
    thresholds = {m: {} for m in METHODS}
    for m in METHODS:
        for view in VIEWS:
            neg = [scorers[m](r)
                   for r in _rows(rows, "calibrate", ("real",), view)]
            thresholds[m][view] = {
                "fpr05": threshold_at_fpr(neg, 0.05),
                "fpr01": threshold_at_fpr(neg, 0.01),
                "n_cal_real": len(neg),
            }

    # ---- HARD SANITY GATES (before any test evaluation) ----
    gates = []
    def gate(name, ok, detail):
        gates.append({"gate": name, "passed": bool(ok), "detail": detail})
        log(f"sanity gate {'PASS' if ok else 'FAIL'}: {name} -- {detail}")
        return ok

    id_tune = _rows(rows, "tune", ("ai_unmarked", "real"), "identity")
    id_auc = auc_score([r["label"] for r in id_tune],
                       [float(r["ufd_logit"]) for r in id_tune])
    gate("identity UFD tune AUC >= 0.55", id_auc >= 0.55,
         f"AUC={id_auc:.4f} (run1 identity test AUC was 0.597 with the "
         f"QuickGELU bug; a collapse here means detector pipeline broken)")
    static_tpr = tune_tpr["static_fusion"]["mean_primary_tpr_at_fpr05"]
    for m in ["gate_prob", "rescue_centered"]:
        # Collapse criterion, not a superiority requirement: run1 gate tune
        # TPR was 0.1503 vs static ~1.0 (scale artefact).  A proposed method
        # genuinely underperforming static by a moderate margin is a result
        # to report, not a reason to abort and suppress the lockbox.
        floor = max(static_tpr - 0.25, 0.5 * static_tpr)
        gate(f"{m} tune primary TPR not collapsed (>= {floor:.3f})",
             tune_tpr[m]["mean_primary_tpr_at_fpr05"] >= floor,
             f"{m}={tune_tpr[m]['mean_primary_tpr_at_fpr05']:.4f} "
             f"static={static_tpr:.4f} (run1 collapse: 0.1503 vs ~1.0)")
    for m in ["gate_prob", "rescue_centered"]:
        bad = []
        for view in PRIMARY_VIEWS:
            marked_tune = [scorers[m](r) for r in
                           _rows(rows, "tune", ("ai_marked",), view)]
            if thresholds[m][view]["fpr05"] > median(marked_tune):
                bad.append(view)
        gate(f"{m} cal threshold <= marked tune median (primary views)",
             not bad, f"violating views: {bad or 'none'} "
                      f"(run1 scale-mismatch signature)")
    soft_id_marked = [float(r["a_soft"]) for r in
                      _rows(rows, "tune", ("ai_marked",), "identity")]
    soft_id_real = [float(r["a_soft"]) for r in
                    _rows(rows, "tune", ("real",), "identity")]
    gate("soft signal separates marked vs real (identity, tune)",
         (sum(soft_id_marked) / len(soft_id_marked)
          > sum(soft_id_real) / len(soft_id_real) + 0.2),
         f"mean a_soft marked={sum(soft_id_marked)/len(soft_id_marked):.4f} "
         f"real={sum(soft_id_real)/len(soft_id_real):.4f}")
    exact_id = [int(r["exact"]) for r in
                _rows(rows, "tune", ("ai_marked",), "identity")]
    gate("marked identity exact recovery > 0.90 (tune)",
         sum(exact_id) / len(exact_id) > 0.90,
         f"exact rate={sum(exact_id)/len(exact_id):.4f}")
    failed = [g for g in gates if not g["passed"]]
    if failed and not override_sanity:
        die(f"{len(failed)} sanity gate(s) FAILED: "
            f"{[g['gate'] for g in failed]}. Test split NOT evaluated. "
            f"Inspect scores_raw.csv / log; rerun with --override-sanity "
            f"only for diagnosis (recorded in outputs).")
    if failed:
        log("WARNING: sanity gates failed but --override-sanity given; "
            "results are DIAGNOSTIC ONLY")

    # ---- Lockbox evaluation: per view, per method ----
    results = {
        "preregistration": {
            "primary_views": PRIMARY_VIEWS, "control_views": CONTROL_VIEWS,
            "primary_metric": "mean primary-view marked recall at per-view "
                              "calibrated 5% FPR + mean marked AUC",
            "primary_comparisons": [
                "gate_prob - static_fusion",
                "rescue_centered - static_fusion",
                "rescue_centered - confidence_union",
                "gate_prob - confidence_union",
                "attacker FPR gate_prob vs present_union (safety)"],
        },
        "params": params, "p0_rescue_fit_real": p0,
        "platt_per_view": platt,
        "static_model": {k: static_model[k] for k in ("w", "b", "mean", "std")},
        "rescue_model": {k: rescue_model[k] for k in ("w", "b", "mean", "std")},
        "tune_primary_tpr": tune_tpr,
        "sanity_gates": gates, "override_sanity": override_sanity,
        "thresholds": thresholds, "methods": {},
    }
    # per-source test scores for bootstrap + preservation
    test_scores = {m: {} for m in METHODS}   # m -> {(sid,arm,view): (meta,s)}
    for m in METHODS:
        entry = {"per_view": {}}
        for view in VIEWS:
            ve = {}
            for arm in ["ai_marked", "ai_unmarked"]:
                vr = _rows(rows, "test", (arm, "real"), view)
                y = [1 if r["arm"] == arm else 0 for r in vr]
                s = [scorers[m](r) for r in vr]
                ve[arm] = {"auc_vs_real": auc_score(y, s),
                           "tpr_at_fpr_le_0.05": tpr_at_fpr(y, s, 0.05)[0],
                           "tpr_at_fpr_le_0.01": tpr_at_fpr(y, s, 0.01)[0]}
            for tag in ["fpr05", "fpr01"]:
                thr = thresholds[m][view][tag]
                for arm in ["ai_marked", "ai_unmarked", "real",
                            "real_attacker_marked"]:
                    vals = [scorers[m](r)
                            for r in _rows(rows, "test", (arm,), view)]
                    k = sum(1 for v in vals if v >= thr)
                    ve[f"{arm}_rate_at_cal_{tag}"] = {
                        "rate": k / len(vals) if vals else float("nan"),
                        "k": k, "n": len(vals),
                        "wilson95": wilson_ci(k, len(vals))}
            # per-generator marked recall at cal 5%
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
                 lambda ve: ve["real_attacker_marked_rate_at_cal_fpr05"]["rate"])]:
            entry[metric] = (sum(get(entry["per_view"][v])
                                 for v in PRIMARY_VIEWS) / len(PRIMARY_VIEWS))
        results["methods"][m] = entry
        log(f"test {m}: primary marked recall@cal5%="
            f"{entry['mean_primary_marked_recall_cal_fpr05']:.4f} "
            f"AUC={entry['mean_primary_marked_auc']:.4f} "
            f"photoFPR={entry['mean_primary_photo_fpr_cal_fpr05']:.4f} "
            f"attackerFPR={entry['mean_primary_attacker_fpr_cal_fpr05']:.4f}")
        for r in _rows(rows, "test"):
            test_scores[m][(r["source_id"], r["arm"], r["view"])] = (
                r, scorers[m](r))

    # ---- Paired source bootstrap: primary-view marked recall differences ----
    test_ai_sources = sorted({r["source_id"] for r in
                              _rows(rows, "test", ("ai_marked",))})
    test_real_sources = sorted({r["source_id"] for r in
                                _rows(rows, "test", ("real",))})

    def mean_recall(sample_sources, method, arm):
        thr_by_view = {v: thresholds[method][v]["fpr05"]
                       for v in PRIMARY_VIEWS}
        hits = total = 0
        for sid in sample_sources:
            for view in PRIMARY_VIEWS:
                meta_s = test_scores[method].get((sid, arm, view))
                if meta_s is None:
                    continue
                total += 1
                hits += int(meta_s[1] >= thr_by_view[view])
        return hits / total if total else float("nan")

    results["bootstrap_primary_marked_recall_diff"] = {}
    for m1, m2 in [("gate_prob", "static_fusion"),
                   ("rescue_centered", "static_fusion"),
                   ("rescue_centered", "confidence_union"),
                   ("gate_prob", "confidence_union"),
                   ("gate_prob", "ufd_only")]:
        results["bootstrap_primary_marked_recall_diff"][f"{m1}_minus_{m2}"] = \
            paired_bootstrap_diff(
                test_ai_sources,
                lambda s, a=m1, b=m2: (mean_recall(s, a, "ai_marked")
                                       - mean_recall(s, b, "ai_marked")),
                n_boot=n_boot)
    results["bootstrap_primary_attacker_fpr_diff"] = {
        "gate_prob_minus_present_union": paired_bootstrap_diff(
            test_real_sources,
            lambda s: (mean_recall(s, "gate_prob", "real_attacker_marked")
                       - mean_recall(s, "present_union",
                                     "real_attacker_marked")),
            n_boot=n_boot)}

    # ---- Watermark recovery diagnostics (test) ----
    rec = {}
    for arm in ARMS_REAL + ARMS_AI:
        for view in VIEWS:
            vr = _rows(rows, "test", (arm,), view)
            if not vr:
                continue
            rec[f"{arm}/{view}"] = {
                "exact_rate": sum(int(r["exact"]) for r in vr) / len(vr),
                "exact_attacker_rate": sum(int(r["exact_attacker"])
                                           for r in vr) / len(vr),
                "present_rate": sum(int(r["present"]) for r in vr) / len(vr),
                "mean_a_soft": sum(float(r["a_soft"]) for r in vr) / len(vr),
                "mean_a_hard": sum(float(r["a_hard"]) for r in vr) / len(vr),
                "mean_abs_logit": sum(float(r["mean_abs_logit"])
                                      for r in vr) / len(vr),
                "n": len(vr),
            }
    results["trustmark_recovery_test"] = rec

    with open(out_dir / "scores_by_method.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source_id", "split", "arm", "label", "generator",
                    "view", "method", "score"])
        for m in METHODS:
            for (sid, arm, view), (meta, s) in sorted(test_scores[m].items()):
                w.writerow([sid, meta["split"], arm, meta["label"],
                            meta["generator"], view, m, f"{s:.6f}"])
    with open(out_dir / "results.json", "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    return results


def write_preregistration(out_dir, args):
    text = f"""# Run2 pre-registration (written before scoring)

Seed {SEED}; payload {PAYLOAD}; attacker payload {ATTACKER_PAYLOAD}.
Cohort: Defactify TEST split, {args.n_shards} shards, n_real={args.n_real},
n_ai_per_gen={args.n_ai_per_gen}; caption-group splits {SPLIT_FRACTIONS}.
Arms: {ARMS_REAL + ARMS_AI}. Views: {VIEWS}.
Primary views: {PRIMARY_VIEWS}. Controls: {CONTROL_VIEWS}.
Methods: {METHODS} (all probability-space; see script docstring).
Primary metric: mean primary-view marked recall at per-view calibrated 5%
FPR (calibrate real arm only) + mean marked AUC.
Primary comparisons: gate_prob-static, rescue_centered-static,
rescue_centered-confidence_union, gate_prob-confidence_union (paired source
bootstrap, {args.bootstrap} resamples); attacker FPR gate_prob vs
present_union (safety). Tuning on tune split only (mean primary TPR@5%).
Sanity gates abort before test evaluation unless --override-sanity.
Detector: UFD fc probe on {CLIP_MODEL} ({CLIP_PRETRAINED} weights).
Watermark: TrustMark Q BCH_5, soft pre-BCH bit logits.
"""
    (out_dir / "PREREGISTRATION.md").write_text(text)
    log(f"pre-registration written -> {out_dir / 'PREREGISTRATION.md'}")


def write_summary(out_dir, results, manifest):
    lines = [
        "# Q1 validation RUN2 — SUMMARY (fresh lockbox, soft decoder)",
        "",
        "Fresh sources (Defactify TEST split; run1 used validation and its",
        "test split was reused for diagnosis). Per-view primary evaluation;",
        "probability-space fusion; soft pre-BCH TrustMark bit logits;",
        "attacker-marked real arm included. See PREREGISTRATION.md.",
        f"Sources: {len(manifest)} "
        f"(real={sum(1 for r in manifest if int(r['label'])==0)}, "
        f"AI={sum(1 for r in manifest if int(r['label'])==1)}).",
        f"Sanity gates: "
        f"{sum(g['passed'] for g in results['sanity_gates'])}/"
        f"{len(results['sanity_gates'])} passed"
        + (" (OVERRIDDEN -- diagnostic only)"
           if results["override_sanity"] else "") + ".",
        "",
        "## Primary endpoint (mean over primary views "
        + ", ".join(PRIMARY_VIEWS) + ")",
        "",
        "| Method | Marked recall@cal5% | Marked AUC | Unmarked AUC | "
        "Photo FPR@cal5% | Attacker FPR@cal5% |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for m in METHODS:
        e = results["methods"][m]
        lines.append(
            f"| {m} | {e['mean_primary_marked_recall_cal_fpr05']:.4f} | "
            f"{e['mean_primary_marked_auc']:.4f} | "
            f"{e['mean_primary_unmarked_auc']:.4f} | "
            f"{e['mean_primary_photo_fpr_cal_fpr05']:.4f} | "
            f"{e['mean_primary_attacker_fpr_cal_fpr05']:.4f} |")
    lines += ["", "Bootstrap primary marked-recall differences "
              "(paired by source):", ""]
    for k, v in results["bootstrap_primary_marked_recall_diff"].items():
        lines.append(f"- {k}: mean {v['mean']:.4f}, 95% CI "
                     f"[{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}] "
                     f"({v['n_boot']} resamples)")
    for k, v in results["bootstrap_primary_attacker_fpr_diff"].items():
        lines.append(f"- attacker FPR {k}: mean {v['mean']:.4f}, 95% CI "
                     f"[{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}] "
                     f"({v['n_boot']} resamples)")
    lines += ["", "## Per-view marked recall@cal5% / exact recovery (test)",
              "",
              "| View | " + " | ".join(METHODS) + " | exact | a_soft |",
              "|---|" + "---:|" * (len(METHODS) + 2)]
    for view in VIEWS:
        cells = []
        for m in METHODS:
            ve = results["methods"][m]["per_view"][view]
            cells.append(f"{ve['ai_marked_rate_at_cal_fpr05']['rate']:.3f}")
        rec = results["trustmark_recovery_test"][f"ai_marked/{view}"]
        tag = (" (primary)" if view in PRIMARY_VIEWS
               else " (control)" if view in CONTROL_VIEWS else "")
        lines.append(f"| {view}{tag} | " + " | ".join(cells)
                     + f" | {rec['exact_rate']:.3f} "
                       f"| {rec['mean_a_soft']:.3f} |")
    lines += ["", "Full per-view/per-generator metrics, thresholds, fitted",
              "coefficients, sanity gates and recovery: results.json.",
              "Per-source scores: scores_raw.csv (incl. 100 soft bit logits),",
              "scores_by_method.csv. Manifest/hashes: manifest.csv,",
              "SHA256SUMS.txt, run_record.json."]
    (out_dir / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    log(f"summary written -> {out_dir / 'SUMMARY.md'}")


# --------------------------------------------------------------------------
# Self-test + synthetic end-to-end test (no GPU / downloads)
# --------------------------------------------------------------------------

def self_test():
    assert abs(auc_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) - 0.75) < 1e-9
    assert auc_score([0, 1], [0.0, 1.0]) == 1.0
    assert abs(auc_score([0, 1], [0.5, 0.5]) - 0.5) < 1e-9
    tpr, fpr = tpr_at_fpr([0] * 20 + [1] * 20,
                          [i / 100 for i in range(20)] + [0.9] * 20, 0.05)
    assert tpr == 1.0 and fpr <= 0.05
    thr = threshold_at_fpr([float(i) for i in range(100)], 0.05)
    assert sum(1 for i in range(100) if i >= thr) <= 5
    lo, hi = wilson_ci(5, 100)
    assert 0.0 <= lo < 0.05 < hi <= 1.0
    assert gate_weight(0.5, 0.1, 2.0) == 0.0
    assert gate_weight(1.0, 0.1, 2.0) == 1.0
    assert 0.0 < gate_weight(0.75, 0.1, 1.0) < 1.0
    # soft agreement: confident correct -> ~1, zero logits -> 0.5, anti -> ~0
    bits = [1, 0, 1, 1, 0] * 20
    assert soft_agreement([5.0 if b else -5.0 for b in bits], bits)["a_soft"] > 0.99
    assert abs(soft_agreement([0.0] * 100, bits)["a_soft"] - 0.5) < 1e-9
    assert soft_agreement([-5.0 if b else 5.0 for b in bits], bits)["a_soft"] < 0.01
    assert payload_agreement(PAYLOAD) == 1.0
    assert payload_agreement("") == 0.5
    m = fit_logistic([[0.0], [0.1], [2.0], [2.1]], [0, 0, 1, 1],
                     l2=0.01, epochs=500)
    assert predict_logistic(m, [2.0]) > 0.8
    assert predict_logistic(m, [0.0]) < 0.2
    pl = fit_platt([-2, -1, 1, 2], [0, 0, 1, 1])
    assert sigmoid(pl["a"] * 2 + pl["b"]) > sigmoid(pl["a"] * -2 + pl["b"])
    # probability-space gate/rescue cannot exceed [0,1] (run1 scale bug class)
    for pp in [0.001, 0.5, 0.999]:
        for a in [0.0, 0.5, 0.75, 1.0]:
            w = gate_weight(a, 0.1, 2.0)
            g = (1 - w) * pp + w * 0.99
            assert 0.0 <= g <= 1.0
            r = sigmoid(logit(pp) + 16.0 * (0.99 - 0.56))
            assert 0.0 <= r <= 1.0
    boot = paired_bootstrap_diff(list(range(50)),
                                 lambda s: sum(s) / len(s) - 24.5, n_boot=200)
    assert boot["ci95"][0] < 0 < boot["ci95"][1]
    # split assignment is deterministic and covers all splits
    splits = {split_of_group(f"group-{i}") for i in range(500)}
    assert splits == {name for name, _ in SPLIT_FRACTIONS}
    print("SELF-TEST OK: metrics, gate, soft agreement, logistic, Platt, "
          "probability-space bounds, bootstrap, splits")


def synthetic_test():
    """End-to-end evaluate() on fabricated raw scores (no GPU/downloads).

    Fabricates a regime where soft agreement is graded under primary views,
    attacker arm has present=1 but a_soft~0.5, and checks: sanity gates pass,
    gate/rescue beat ufd_only on primary recall, present_union flags the
    attacker arm while gate_prob does not, outputs are written."""
    import tempfile
    rng = random.Random(7)
    tmp = Path(tempfile.mkdtemp(prefix="run2-synthetic-"))
    fields = ["source_id", "split", "arm", "label", "generator", "view",
              "ufd_logit", "a_soft", "a_hard", "mean_abs_logit",
              "mean_signed_logit", "a_soft_attacker", "present", "schema",
              "exact", "exact_attacker", "agreement_text", "decoded",
              "bit_logits"]
    strength = {"identity": 1.0, "lowres32": 0.0}
    for v in VIEWS:
        strength.setdefault(v, 0.55 if v in PRIMARY_VIEWS else 0.8)
    rows = []
    n_per_split = {"fit": 300, "tune": 200, "calibrate": 300, "test": 400}
    for split, n in n_per_split.items():
        for i in range(n):
            for label, arms in [(0, ARMS_REAL), (1, ARMS_AI)]:
                sid = f"syn-{split}-{label}-{i}"
                for arm in arms:
                    for view in VIEWS:
                        st = strength[view]
                        zp = rng.gauss(-4.5 + (1.2 if label else 0.0), 1.5)
                        if arm == "ai_marked":
                            a = min(0.999, max(0.05, 0.5 + 0.42 * st
                                               + rng.gauss(0, 0.13)))
                            present = int(rng.random() < 0.3 + 0.7 * st)
                            exact = int(st > 0.9 or rng.random() < st * 0.7)
                        elif arm == "real_attacker_marked":
                            a = 0.5 + rng.gauss(0, 0.04)
                            present = int(rng.random() < 0.3 + 0.7 * st)
                            exact = 0
                        else:
                            a = 0.5 + rng.gauss(0, 0.04)
                            present, exact = 0, 0
                        rows.append({
                            "source_id": sid, "split": split, "arm": arm,
                            "label": label,
                            "generator": "real_coco" if label == 0 else "sd21",
                            "view": view, "ufd_logit": f"{zp:.4f}",
                            "a_soft": f"{a:.4f}", "a_hard": f"{a:.4f}",
                            "mean_abs_logit": f"{1 + 4 * abs(a - 0.5):.4f}",
                            "mean_signed_logit": f"{8 * (a - 0.5):.4f}",
                            "a_soft_attacker": "0.5000",
                            "present": present,
                            "schema": 1 if present else -1,
                            "exact": exact, "exact_attacker": 0,
                            "agreement_text": f"{a:.4f}",
                            "decoded": PAYLOAD if exact else "",
                            "bit_logits": "0.0 " * 99 + "0.0",
                        })
    raw = tmp / "scores_raw.csv"
    with open(raw, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    results = evaluate(raw, tmp, n_boot=100)
    assert all(g["passed"] for g in results["sanity_gates"]), \
        results["sanity_gates"]
    gate_r = results["methods"]["gate_prob"]["mean_primary_marked_recall_cal_fpr05"]
    ufd_r = results["methods"]["ufd_only"]["mean_primary_marked_recall_cal_fpr05"]
    assert gate_r > ufd_r + 0.2, (gate_r, ufd_r)
    att_gate = results["methods"]["gate_prob"]["mean_primary_attacker_fpr_cal_fpr05"]
    att_pres = results["methods"]["present_union"]["mean_primary_attacker_fpr_cal_fpr05"]
    assert att_pres > att_gate + 0.2, (att_gate, att_pres)
    assert (tmp / "results.json").is_file()
    assert (tmp / "scores_by_method.csv").is_file()
    print(f"SYNTHETIC TEST OK: gate primary recall={gate_r:.3f} vs "
          f"ufd={ufd_r:.3f}; attacker FPR gate={att_gate:.3f} vs "
          f"present_union={att_pres:.3f}; outputs in {tmp}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--synthetic-test", action="store_true")
    ap.add_argument("--out",
                    default="/workspace/prior-work-results/q1-run2")
    ap.add_argument("--n-shards", type=int, default=4,
                    help="Defactify TEST shards to download (cap 720MB each)")
    ap.add_argument("--n-real", type=int, default=2400)
    ap.add_argument("--n-ai-per-gen", type=int, default=320)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--override-sanity", action="store_true",
                    help="diagnosis only: evaluate test despite gate failure")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if args.synthetic_test:
        synthetic_test()
        return
    print(LICENCE_NOTES)
    t_start = time.time()
    out_dir = Path(args.out)
    (out_dir / "downloads").mkdir(parents=True, exist_ok=True)
    write_preregistration(out_dir, args)
    n_rows = (args.n_real * len(ARMS_REAL)
              + args.n_ai_per_gen * 5 * len(ARMS_AI)) * len(VIEWS)
    log(f"Runtime estimate: downloads <= {args.n_shards} shards x 720MB cap "
        f"+ CLIP ~0.89GB if uncached; {n_rows:,} scored rows batched on A40; "
        f"target <90 min total. STOP and report if a download exceeds its "
        f"cap or scoring ETA stays >75 min.")

    shard_rels = discover_test_shards(args.n_shards)
    parquet_paths = []
    for rel in shard_rels:
        url = (f"https://huggingface.co/datasets/{DEFACTIFY_REPO}"
               f"/resolve/{DEFACTIFY_REV}/{rel}")
        parquet_paths.append(download(
            url, out_dir / "downloads" / Path(rel).name, SHARD_CAP_BYTES))
    fc_path = download(UFD_FC_URL, out_dir / "downloads" / "fc_weights.pth",
                       100_000, expected_size=UFD_FC_SIZE)

    manifest = build_manifest(parquet_paths, out_dir,
                              args.n_real, args.n_ai_per_gen)
    images, native = load_images(parquet_paths, manifest)
    raw_path, psnr_summary = score_raw(manifest, images, fc_path, out_dir,
                                       args.batch_size)
    results = evaluate(raw_path, out_dir, args.bootstrap,
                       override_sanity=args.override_sanity)
    write_summary(out_dir, results, manifest)

    record = {
        "seed": SEED, "payload": PAYLOAD,
        "attacker_payload": ATTACKER_PAYLOAD,
        "views": VIEWS, "primary_views": PRIMARY_VIEWS,
        "methods": METHODS, "split_fractions": SPLIT_FRACTIONS,
        "defactify_repo": DEFACTIFY_REPO,
        "defactify_revision": DEFACTIFY_REV,
        "defactify_split": "test (fresh sources; run1 used validation)",
        "shards": shard_rels,
        "ufd_commit": UFD_COMMIT,
        "clip_model": CLIP_MODEL, "clip_pretrained": CLIP_PRETRAINED,
        "cohort": {"n_real": args.n_real, "n_ai_per_gen": args.n_ai_per_gen,
                   "sources": len(manifest)},
        "watermark_psnr_sampled": psnr_summary,
        "native_sizes_sample": dict(list(native.items())[:5]),
        "runtime_seconds": time.time() - t_start,
        "override_sanity": args.override_sanity,
        "note": "Run2 fresh lockbox. Soft pre-BCH bit logits; probability-"
                "space gate/rescue; per-view primary endpoint; attacker-"
                "marked real arm. Gate is labelled replacement gate v2 "
                "(probability-space form); original psi-gamma form missing.",
    }
    try:
        import torch
        record["torch"] = torch.__version__
        record["gpu"] = (torch.cuda.get_device_name(0)
                         if torch.cuda.is_available() else None)
    except Exception as exc:  # pragma: no cover
        record["torch_error"] = str(exc)
    try:
        import trustmark
        record["trustmark_file"] = getattr(trustmark, "__file__", None)
    except Exception:
        pass
    (out_dir / "run_record.json").write_text(json.dumps(record, indent=2))
    sums = []
    for name in ["PREREGISTRATION.md", "manifest.csv", "scores_raw.csv",
                 "scores_by_method.csv", "results.json", "SUMMARY.md",
                 "run_record.json"]:
        p = out_dir / name
        if p.is_file():
            sums.append(f"{sha256_file(p)}  {name}")
    for p in sorted((out_dir / "downloads").glob("*")):
        sums.append(f"{sha256_file(p)}  downloads/{p.name}")
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
    log(f"ALL DONE in {(time.time() - t_start) / 60:.1f} min. "
        f"Export {out_dir} before stopping the pod.")


if __name__ == "__main__":
    main()
