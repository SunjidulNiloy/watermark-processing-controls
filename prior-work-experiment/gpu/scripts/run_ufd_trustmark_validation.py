#!/usr/bin/env python3
"""Strong-detector validation rebuild: UniversalFakeDetect + TrustMark + gate/rescue.

FRESH REBUILD, NOT A REPLICATION. The original experiment images/scores were
deleted (confirmed 13 Dec 2026); draft headline numbers are untraceable and
must be replaced by whatever this frozen-lockbox run finds.

Cohort (primary): Defactify / MS-COCOAI validation split (HF mirror
wx0111/Defactify_Image_Dataset, pinned revision below): MS-COCO real images +
caption-aligned synthetic images from SD2.1, SDXL, SD3, DALL-E 3, Midjourney v6
at native resolution (centre-cropped/resized to 256x256 here). Only the two
validation parquet shards are downloaded (~679 MB total). This is preferred
over the CIFAKE analogue cohort (32x32 upscaled to 256x256) because watermark
embedding/decoding and UFD both behave differently on upscaled thumbnails.
Licence note: the dataset card does not state a clear licence and directs
licence questions to the authors; COCO images carry their own terms. Use for
non-commercial research, do not redistribute images, and confirm licence
before any public release of derived data. Scores/manifests/hashes (no pixels)
are preserved for reproducibility.

Detector: official UniversalFakeDetect linear probe (Ojha et al., CVPR 2023),
fc_weights.pth from the official repo at a pinned commit, on frozen OpenAI
CLIP ViT-L/14 features (768-d) via open_clip (backbone weights are OpenAI's;
preprocessing is open_clip's, a documented deviation from the original
`clip` package preprocessing).

Watermark: TrustMark variant Q, BCH_5 (61-bit protected payload), official
`trustmark` PyPI package, fixed 8-char ASCII payload. Decoder features are
derived from the public decode() API (secret string, present flag, schema);
raw 100-bit decoder logits are not exposed by that API.

Gate: the paper's psi-gamma closed form is missing from all records, so this
script defines and labels a REPLACEMENT gate v2 with an explicit closed form:
    w(a) = clip((|2a-1| - delta) / (1 - delta), 0, 1) ** gamma
    F    = sigmoid(b0 + b1*zp + b2*(2a-1))          (static fusion, fit split)
    zg   = (1-w(a))*zp + w(a)*logit(F)               (gated score, logit space)
where zp is the UFD logit and a is decoded-payload bit agreement in [0,1].
delta/gamma are tuned on the tune split only. Any paper text must describe
gate v2, not the missing original gate.

Rescue: bounded positive correction zp + B * p_rescue, p_rescue from logistic
regression on decoder features (fit split), B tuned on tune split.

Baselines: ufd_only, static_fusion, tuned_confidence_union
(zp + B*max(0,2a-1), B tuned), complete_message_union (score 2 if exact
payload + present + schema==BCH_5 else sigmoid(zp)), gate_v2, rescue.

Splits: source-disjoint by caption group (caption-aligned real/AI images of
the same caption never cross splits): fit/tune/calibrate/test(lockbox).
Thresholds are set ONLY on calibrate-split real sources (any-view max score).
Test split is scored once, after all fitting/tuning/calibration choices.

Outputs (all preserved; export before stopping the pod):
  manifest.csv, scores_raw.csv (per source/arm/view), scores_by_method.csv,
  results.json, SUMMARY.md, run_record.json, SHA256SUMS.txt

Resumable/idempotent: downloads and raw scoring are cached; rerunning skips
completed stages. Fails loudly (non-zero exit) on hash/size/schema problems.

Self-test (no torch/numpy needed):  python3 run_ufd_trustmark_validation.py --self-test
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

SEED = 20261213
PAYLOAD = "Q1WM2026"          # 8 ASCII chars = 56 bits, fits BCH_5 61-bit payload
VIEWS = ["identity", "jpeg50", "crop80", "lowres32"]
METHODS = ["ufd_only", "static_fusion", "tuned_confidence_union",
           "complete_message_union", "gate_v2", "rescue"]
GENERATORS = {0: "real_coco", 1: "sd21", 2: "sdxl", 3: "sd3",
              4: "dalle3", 5: "midjourney"}

# Pinned artefacts. Sizes are caps/expectations; actual size+sha256 are printed
# and recorded at download time. A size above the cap aborts the run.
DEFACTIFY_REV = "f76c64e418c55491275679b92693760b66a1c265"
DEFACTIFY_FILES = [
    ("data/validation-00000-of-00002.parquet", 450_000_000),
    ("data/validation-00001-of-00002.parquet", 450_000_000),
]
UFD_COMMIT = "030495aea3300a8b54c0ec37ec7fe1dd7e63c619"
UFD_FC_URL = ("https://raw.githubusercontent.com/WisconsinAIVision/"
              f"UniversalFakeDetect/{UFD_COMMIT}/pretrained_weights/fc_weights.pth")
UFD_FC_SIZE = 4083

LICENCE_NOTES = """
LICENCE / PROVENANCE NOTES (read before running):
- Defactify/MS-COCOAI: dataset card states no clear licence; licence queries
  directed to the authors. Real images are MS-COCO (own terms). Research use
  only here; do NOT redistribute downloaded images.
- UniversalFakeDetect: official repo (MIT); fc_weights.pth pinned by commit.
- CLIP ViT-L/14 backbone: OpenAI weights via open_clip (~890 MB download).
- TrustMark: MIT (Adobe/CAI); model files fetched by the package on first use.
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
    req = urllib.request.Request(url, headers={"User-Agent": "research-validation/1.0"})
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
# Pure-python metrics (unit-testable without numpy/torch)
# --------------------------------------------------------------------------

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def logit(p, eps=1e-9):
    p = min(max(p, eps), 1.0 - eps)
    return math.log(p / (1.0 - p))


def auc_score(y, s):
    """Rank AUC with tie handling. y in {0,1}, higher s = more AI-like."""
    pos = [si for yi, si in zip(y, s) if yi == 1]
    neg = [si for yi, si in zip(y, s) if yi == 0]
    if not pos or not neg:
        return float("nan")
    order = sorted(zip(s, y))
    ranks = {}
    i = 0
    rank_sum_pos = 0.0
    # average ranks for ties, 1-based
    sorted_s = [v for v, _ in order]
    avg_rank = [0.0] * len(order)
    while i < len(order):
        j = i
        while j + 1 < len(order) and sorted_s[j + 1] == sorted_s[i]:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            avg_rank[k] = r
        i = j + 1
    for (_, yi), r in zip(order, avg_rank):
        if yi == 1:
            rank_sum_pos += r
    n1, n0 = len(pos), len(neg)
    return (rank_sum_pos - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def tpr_at_fpr(y, s, max_fpr):
    """Max TPR over thresholds with achieved FPR <= max_fpr."""
    pos = sorted([si for yi, si in zip(y, s) if yi == 1], reverse=True)
    neg = sorted([si for yi, si in zip(y, s) if yi == 0], reverse=True)
    if not pos or not neg:
        return float("nan"), float("nan")
    best_tpr, best_fpr = 0.0, 0.0
    # candidate thresholds: each distinct score (predict >= thr)
    for thr in sorted(set(s), reverse=True):
        fpr = sum(1 for v in neg if v >= thr) / len(neg)
        if fpr <= max_fpr:
            tpr = sum(1 for v in pos if v >= thr) / len(pos)
            if tpr > best_tpr:
                best_tpr, best_fpr = tpr, fpr
    return best_tpr, best_fpr


def threshold_at_fpr(neg_scores, target_fpr):
    """Smallest threshold with FPR <= target on calibration negatives.

    Predict positive iff score >= thr. With n negatives, at most
    floor(target_fpr*n) may pass; thr sits just above the next score.
    """
    if not neg_scores:
        die("threshold_at_fpr: no calibration negatives")
    desc = sorted(neg_scores, reverse=True)
    k = int(math.floor(target_fpr * len(desc)))
    if k >= len(desc):
        return desc[-1]
    # thr must exceed desc[k] (the (k+1)-th largest) unless ties force higher
    thr = desc[k]
    # move above all scores equal to thr if including them breaks the budget
    while sum(1 for v in desc if v >= thr) > k:
        higher = [v for v in desc if v > thr]
        if not higher:
            return thr + 1e-9
        thr = min(higher)
        # loop re-checks; if exactly k pass at this thr we accept it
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


def gate_weight(a, delta, gamma):
    """Replacement gate v2 closed form (see module docstring)."""
    x = (abs(2.0 * a - 1.0) - delta) / max(1.0 - delta, 1e-9)
    x = min(max(x, 0.0), 1.0)
    return x ** gamma


def payload_agreement(decoded, expected=PAYLOAD):
    """Bit agreement over 7-bit ASCII of expected payload."""
    if not decoded:
        return 0.5  # no information: chance level, gate stays closed
    dec = (decoded + "\x00" * len(expected))[:len(expected)]
    agree = total = 0
    for dc, ec in zip(dec, expected):
        for b in range(7):
            total += 1
            if ((ord(dc) >> b) & 1) == ((ord(ec) >> b) & 1):
                agree += 1
    return agree / total


def fit_logistic(X, y, l2=1.0, epochs=300, lr=0.5):
    """Small L2 logistic regression (full-batch GD, standardised features).

    Returns dict with weights/bias/mean/std. Pure python; X is list of lists.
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
    for _ in range(epochs):
        gw = [0.0] * d
        gb = 0.0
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


def predict_logistic(model, x):
    z = [(x[j] - model["mean"][j]) / model["std"][j] for j in range(len(x))]
    return sigmoid(sum(wj * zj for wj, zj in zip(model["w"], z)) + model["b"])


def paired_bootstrap_diff(units, stat_fn, n_boot=1000, seed=SEED):
    """units: list of source-level records; stat_fn(sample)->float diff."""
    rng = random.Random(seed)
    vals = []
    n = len(units)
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


def self_test():
    assert abs(auc_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) - 0.75) < 1e-9
    assert auc_score([0, 1], [0.0, 1.0]) == 1.0
    assert auc_score([0, 1], [1.0, 0.0]) == 0.0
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
    assert payload_agreement(PAYLOAD) == 1.0
    assert payload_agreement("") == 0.5
    assert payload_agreement("XXXXXXXX") < 0.9
    m = fit_logistic([[0.0], [0.1], [2.0], [2.1]], [0, 0, 1, 1],
                     l2=0.01, epochs=500)
    assert predict_logistic(m, [2.0]) > 0.8
    assert predict_logistic(m, [0.0]) < 0.2
    boot = paired_bootstrap_diff(list(range(50)),
                                 lambda s: sum(s) / len(s) - 24.5, n_boot=200)
    assert boot["ci95"][0] < 0 < boot["ci95"][1]
    print("SELF-TEST OK: metrics, gate v2, agreement, logistic, bootstrap")


# --------------------------------------------------------------------------
# Cohort construction
# --------------------------------------------------------------------------

def caption_group(caption):
    norm = " ".join(str(caption).lower().split())
    return hashlib.sha256(norm.encode()).hexdigest()[:16]


def split_of_group(group):
    """Deterministic caption-group split: fit .30 tune .20 cal .20 test .30."""
    h = int(hashlib.sha256((group + str(SEED)).encode()).hexdigest()[:8], 16)
    r = h % 100
    return "fit" if r < 30 else "tune" if r < 50 else "calibrate" if r < 70 else "test"


def build_manifest(parquet_paths, out_dir, n_real, n_ai_per_gen):
    """Sample stratified cohort; returns manifest rows (no pixels stored)."""
    manifest_path = out_dir / "manifest.csv"
    if manifest_path.is_file():
        with open(manifest_path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        log(f"cached manifest: {len(rows)} sources")
        return rows
    try:
        import pyarrow.parquet as pq
    except ImportError:
        die("pyarrow missing: pip install pyarrow (see RUNBOOK)")
    pool = []  # (shard_idx, row_idx, caption, label_a, label_b)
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
    # First pass respects caption-group split balance naturally via hash;
    # quotas are global, split sizes are reported and checked below.
    for si, ri, cap, la, lb in pool:
        if counts[lb] >= quotas.get(lb, 0):
            continue
        grp = caption_group(cap)
        picked.append({
            "source_id": f"defactify-val-s{si}-r{ri}",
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
        die(f"cohort quota shortfall (got, wanted) by Label_B: {short}")
    # Sanity: every split needs real + AI sources; caption groups disjoint.
    by_split = defaultdict(lambda: defaultdict(int))
    group_split = {}
    for r in picked:
        by_split[r["split"]][r["label"]] += 1
        if group_split.setdefault(r["caption_group"], r["split"]) != r["split"]:
            die("caption group leaked across splits (bug)")
    for split in ["fit", "tune", "calibrate", "test"]:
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
    """Decode sampled images to 256x256 centre-crop PIL images, keyed by source."""
    import pyarrow.parquet as pq
    from PIL import Image
    wanted = defaultdict(set)
    for r in manifest:
        wanted[int(r["shard"])].add(int(r["row"]))
    images = {}
    native = {}
    for si, path in enumerate(parquet_paths):
        table = pq.read_table(path, columns=["Image"])
        cells = table["Image"].to_pylist()
        for ri in sorted(wanted[si]):
            cell = cells[ri]
            raw = cell["bytes"] if isinstance(cell, dict) else cell
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            native[f"defactify-val-s{si}-r{ri}"] = f"{im.width}x{im.height}"
            # centre-crop square, resize 256 (documented common geometry)
            side = min(im.width, im.height)
            left, top = (im.width - side) // 2, (im.height - side) // 2
            im = im.crop((left, top, left + side, top + side)).resize(
                (256, 256), Image.BILINEAR)
            images[f"defactify-val-s{si}-r{ri}"] = im
        log(f"decoded shard {si}: {len(wanted[si])} images")
    return images, native


def apply_view(im, view):
    from PIL import Image
    if view == "identity":
        return im.copy()
    if view == "jpeg50":
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=50)
        return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    if view == "crop80":
        w, h = im.size
        return im.crop((int(w * .1), int(h * .1), int(w * .9), int(h * .9))
                       ).resize((w, h), Image.BILINEAR)
    if view == "lowres32":
        return im.resize((32, 32), Image.BILINEAR).resize((256, 256), Image.BILINEAR)
    die(f"unknown view {view}")


# --------------------------------------------------------------------------
# Raw scoring: UFD logit + TrustMark decode per source/arm/view (cached)
# --------------------------------------------------------------------------

def score_raw(manifest, images, fc_path, out_dir, batch_size):
    raw_path = out_dir / "scores_raw.csv"
    done = set()
    if raw_path.is_file():
        with open(raw_path, newline="") as fh:
            for r in csv.DictReader(fh):
                done.add((r["source_id"], r["arm"], r["view"]))
        log(f"cached raw scores: {len(done)} rows")
    # Work list: real -> real arm; AI -> ai_unmarked + ai_marked arms.
    work = []
    for r in manifest:
        arms = ["real"] if int(r["label"]) == 0 else ["ai_unmarked", "ai_marked"]
        for arm in arms:
            for view in VIEWS:
                if (r["source_id"], arm, view) not in done:
                    work.append((r, arm, view))
    if not work:
        log("raw scoring already complete")
        return raw_path
    log(f"raw scoring {len(work)} source/arm/view rows "
        f"(est. {len(work) / 600:.0f}-{len(work) / 250:.0f} min on A40)")

    import torch
    if not torch.cuda.is_available():
        die("CUDA not available; this script is for the RunPod A40 pod")
    device = "cuda"
    log(f"GPU: {torch.cuda.get_device_name(0)} torch={torch.__version__}")

    # --- TrustMark encode marked arm once per AI source (cached in memory) ---
    from trustmark import TrustMark
    tm = TrustMark(verbose=False, model_type="Q",
                   encoding_type=TrustMark.Encoding.BCH_5)
    marked_cache = {}
    ai_sources = [r for r in manifest if int(r["label"]) == 1]
    need_marked = {r["source_id"] for r, arm, _ in work if arm == "ai_marked"}
    t0 = time.time()
    for i, r in enumerate(ai_sources):
        if r["source_id"] in need_marked:
            marked_cache[r["source_id"]] = tm.encode(
                images[r["source_id"]], PAYLOAD)
        if (i + 1) % 500 == 0:
            log(f"trustmark encode {i + 1}/{len(ai_sources)} "
                f"({time.time() - t0:.0f}s)")

    # --- UFD: open_clip ViT-L/14 (OpenAI weights) + official fc probe ---
    import open_clip
    clip_model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-L-14", pretrained="openai")
    clip_model = clip_model.to(device).eval()
    fc_state = torch.load(fc_path, map_location="cpu", weights_only=True)
    # Official fc_weights.pth: {'weight': [1,768], 'bias': [1]} (tolerate nesting)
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
    log("UFD probe loaded: official fc_weights on CLIP ViT-L/14 features")

    fields = ["source_id", "split", "arm", "label", "generator", "view",
              "ufd_logit", "agreement", "present", "schema", "exact",
              "decoded"]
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
                base = (marked_cache[r["source_id"]] if arm == "ai_marked"
                        else images[r["source_id"]])
                pil_views.append(apply_view(base, view))
            # UFD logits (batched)
            tensors = torch.stack([preprocess(im) for im in pil_views]).to(device)
            with torch.no_grad():
                feats = clip_model.encode_image(tensors).float()
                logits = (feats @ fc_w.T + fc_b).squeeze(1).cpu().tolist()
            # TrustMark decode (public API, per image)
            for (r, arm, view), im, zp in zip(chunk, pil_views, logits):
                secret, present, schema = tm.decode(im)
                secret = secret or ""
                writer.writerow({
                    "source_id": r["source_id"], "split": r["split"],
                    "arm": arm, "label": r["label"],
                    "generator": r["generator"], "view": view,
                    "ufd_logit": f"{zp:.6f}",
                    "agreement": f"{payload_agreement(secret):.6f}",
                    "present": int(bool(present)),
                    "schema": schema,
                    "exact": int(secret == PAYLOAD and bool(present)),
                    "decoded": secret,
                })
            fh.flush()
            done_n = start + len(chunk)
            if done_n % (batch_size * 10) < batch_size or done_n == len(work):
                rate = done_n / max(time.time() - t0, 1e-9)
                log(f"scored {done_n}/{len(work)} rows "
                    f"({rate:.1f} rows/s, eta {(len(work) - done_n) / rate:.0f}s)")
    log(f"raw scores complete -> {raw_path}")
    return raw_path


# --------------------------------------------------------------------------
# Method fitting / tuning / calibration / lockbox evaluation
# --------------------------------------------------------------------------

def decoder_features(row):
    a = float(row["agreement"])
    return [a, max(0.0, 2 * a - 1), float(row["present"]), float(row["exact"]),
            1.0 if str(row["schema"]) == "1" else 0.0,
            a * a, float(row["ufd_logit"]) * max(0.0, 2 * a - 1)]


def any_view(rows, score_fn):
    """Max score per (source, arm); returns dict key -> (meta, score)."""
    best = {}
    for r in rows:
        key = (r["source_id"], r["arm"])
        s = score_fn(r)
        if key not in best or s > best[key][1]:
            best[key] = (r, s)
    return best


def evaluate(raw_path, out_dir, n_boot):
    with open(raw_path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["label"] = int(r["label"])
    fit = [r for r in rows if r["split"] == "fit"]
    tune = [r for r in rows if r["split"] == "tune"]
    cal = [r for r in rows if r["split"] == "calibrate"]
    test = [r for r in rows if r["split"] == "test"]
    log(f"rows fit={len(fit)} tune={len(tune)} cal={len(cal)} test={len(test)}")

    # Static fusion + rescue fitted on fit split (real vs ai_marked rows;
    # ai_unmarked rows included with their agreement so fusion learns the
    # unmarked regime too).
    fit_rows = [r for r in fit if r["arm"] in ("real", "ai_marked", "ai_unmarked")]
    static_model = fit_logistic(
        [[float(r["ufd_logit"]), 2 * float(r["agreement"]) - 1] for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)
    rescue_model = fit_logistic(
        [decoder_features(r) for r in fit_rows],
        [r["label"] for r in fit_rows], l2=1.0)

    def static_logit(r):
        p = predict_logistic(static_model,
                             [float(r["ufd_logit"]),
                              2 * float(r["agreement"]) - 1])
        return logit(p)

    # Tune gate delta/gamma, confidence B, rescue B on tune split:
    # objective = marked-arm TPR at FPR<=5% (any-view, tune real negatives).
    def tune_objective(score_fn):
        best = any_view(tune, score_fn)
        y = [1 if arm == "ai_marked" else 0
             for (_, arm) in best if arm in ("ai_marked", "real")]
        s = [v[1] for (_, arm), v in best.items() if arm in ("ai_marked", "real")]
        return tpr_at_fpr(y, s, 0.05)[0]

    best_gate, best_obj = (0.1, 1.0), -1.0
    for delta in [0.0, 0.05, 0.1, 0.2, 0.3]:
        for gamma in [0.5, 1.0, 2.0, 4.0]:
            def gate_fn(r, d=delta, g=gamma):
                w = gate_weight(float(r["agreement"]), d, g)
                return (1 - w) * float(r["ufd_logit"]) + w * static_logit(r)
            obj = tune_objective(gate_fn)
            if obj > best_obj:
                best_obj, best_gate = obj, (delta, gamma)
    delta, gamma = best_gate
    log(f"tuned gate v2: delta={delta} gamma={gamma} tune TPR@5%={best_obj:.4f}")

    def tune_B(make_fn):
        best_b, best_o = None, -1.0
        for B in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0]:
            obj = tune_objective(make_fn(B))
            if obj > best_o:
                best_o, best_b = obj, B
        return best_b, best_o

    conf_B, conf_obj = tune_B(
        lambda B: (lambda r: float(r["ufd_logit"])
                   + B * max(0.0, 2 * float(r["agreement"]) - 1)))
    rescue_B, rescue_obj = tune_B(
        lambda B: (lambda r: float(r["ufd_logit"])
                   + B * predict_logistic(rescue_model, decoder_features(r))))
    log(f"tuned confidence B={conf_B} (tune TPR@5%={conf_obj:.4f}); "
        f"rescue B={rescue_B} (tune TPR@5%={rescue_obj:.4f})")

    def method_score(method, r):
        zp, a = float(r["ufd_logit"]), float(r["agreement"])
        if method == "ufd_only":
            return zp
        if method == "static_fusion":
            return static_logit(r)
        if method == "tuned_confidence_union":
            return zp + conf_B * max(0.0, 2 * a - 1)
        if method == "complete_message_union":
            return 2.0 if (int(r["exact"]) == 1
                           and str(r["schema"]) == "1") else sigmoid(zp)
        if method == "gate_v2":
            w = gate_weight(a, delta, gamma)
            return (1 - w) * zp + w * static_logit(r)
        if method == "rescue":
            return zp + rescue_B * predict_logistic(
                rescue_model, decoder_features(r))
        die(f"unknown method {method}")

    # Calibration thresholds: calibrate-split real any-view scores only.
    thresholds = {}
    for method in METHODS:
        cal_best = any_view([r for r in cal if r["arm"] == "real"],
                            lambda r, m=method: method_score(m, r))
        neg = [v[1] for v in cal_best.values()]
        thresholds[method] = {
            "fpr05": threshold_at_fpr(neg, 0.05),
            "fpr01": threshold_at_fpr(neg, 0.01),
            "n_cal_real": len(neg),
        }
        log(f"calibrate {method}: thr@5%={thresholds[method]['fpr05']:.4f} "
            f"thr@1%={thresholds[method]['fpr01']:.4f} (n={len(neg)})")

    # Lockbox evaluation (test split, any-view primary).
    results = {"gate_v2_params": {"delta": delta, "gamma": gamma,
                                  "definition": "w=clip((|2a-1|-delta)/(1-delta),0,1)^gamma; "
                                                "zg=(1-w)*zp+w*logit(F_static)"},
               "tuned": {"confidence_B": conf_B, "rescue_B": rescue_B},
               "thresholds": thresholds, "methods": {}}
    per_source = {}   # method -> {(source,arm): (meta, score)}
    for method in METHODS:
        best = any_view(test, lambda r, m=method: method_score(m, r))
        per_source[method] = best
        entry = {}
        for arm in ["ai_marked", "ai_unmarked"]:
            y = [1 if a2 == arm else 0 for (_, a2) in best
                 if a2 in (arm, "real")]
            s = [v[1] for (_, a2), v in best.items() if a2 in (arm, "real")]
            entry[arm] = {"auc_vs_real": auc_score(y, s),
                          "tpr_at_fpr_le_0.05": tpr_at_fpr(y, s, 0.05)[0],
                          "tpr_at_fpr_le_0.01": tpr_at_fpr(y, s, 0.01)[0]}
        # Recall / photo FPR at calibrated thresholds (any-view).
        for tag in ["fpr05", "fpr01"]:
            thr = thresholds[method][tag]
            for arm in ["ai_marked", "ai_unmarked", "real"]:
                vals = [v[1] for (_, a2), v in best.items() if a2 == arm]
                k = sum(1 for v in vals if v >= thr)
                entry[f"{arm}_rate_at_cal_{tag}"] = {
                    "rate": k / len(vals) if vals else float("nan"),
                    "k": k, "n": len(vals),
                    "wilson95": wilson_ci(k, len(vals)),
                }
        # Per-generator marked recall at cal 5% threshold.
        thr = thresholds[method]["fpr05"]
        gen = defaultdict(lambda: [0, 0])
        for (_, arm), (meta, s) in best.items():
            if arm == "ai_marked":
                gen[meta["generator"]][1] += 1
                gen[meta["generator"]][0] += int(s >= thr)
        entry["marked_recall_by_generator_at_cal_fpr05"] = {
            g: {"recall": k / n, "k": k, "n": n}
            for g, (k, n) in sorted(gen.items())}
        # Per-view AUC (marked vs real), secondary.
        entry["per_view_auc_marked_vs_real"] = {}
        for view in VIEWS:
            vr = [r for r in test if r["view"] == view
                  and r["arm"] in ("ai_marked", "real")]
            entry["per_view_auc_marked_vs_real"][view] = auc_score(
                [r["label"] for r in vr],
                [method_score(method, r) for r in vr])
        results["methods"][method] = entry
        log(f"test {method}: marked AUC={entry['ai_marked']['auc_vs_real']:.4f} "
            f"unmarked AUC={entry['ai_unmarked']['auc_vs_real']:.4f} "
            f"marked recall@cal5%="
            f"{entry['ai_marked_rate_at_cal_fpr05']['rate']:.4f} "
            f"photo FPR@cal5%={entry['real_rate_at_cal_fpr05']['rate']:.4f}")

    # Paired source-cluster bootstrap: rescue vs tuned confidence union and
    # vs ufd_only, marked recall at each method's calibrated 5% threshold,
    # resampling test sources (marked AI + real together by source where
    # available; arms are separate sources here except caption groups).
    def recall_diff(sample, m1, m2):
        out = []
        for m in (m1, m2):
            thr = thresholds[m]["fpr05"]
            vals = [s for (_, arm), (_, s) in
                    ((k, per_source[m][k]) for k in sample)
                    if arm == "ai_marked"]
            out.append(sum(1 for v in vals if v >= thr) / max(len(vals), 1))
        return out[0] - out[1]

    test_keys = list(per_source["rescue"].keys())
    results["bootstrap_marked_recall_diff_at_cal_fpr05"] = {
        "rescue_minus_tuned_confidence_union": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "rescue",
                                             "tuned_confidence_union"),
            n_boot=n_boot),
        "rescue_minus_ufd_only": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "rescue", "ufd_only"),
            n_boot=n_boot),
        "gate_v2_minus_static_fusion": paired_bootstrap_diff(
            test_keys, lambda s: recall_diff(s, "gate_v2", "static_fusion"),
            n_boot=n_boot),
    }

    # Watermark recovery diagnostics (test split).
    rec = {}
    for arm in ["ai_marked", "ai_unmarked", "real"]:
        for view in VIEWS:
            vr = [r for r in test if r["arm"] == arm and r["view"] == view]
            rec[f"{arm}/{view}"] = {
                "exact_rate": sum(int(r["exact"]) for r in vr) / max(len(vr), 1),
                "present_rate": sum(int(r["present"]) for r in vr) / max(len(vr), 1),
                "mean_agreement": sum(float(r["agreement"]) for r in vr)
                / max(len(vr), 1),
                "n": len(vr),
            }
    results["trustmark_recovery_test"] = rec

    # Preserve per-source method scores.
    with open(out_dir / "scores_by_method.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source_id", "split", "arm", "label", "generator",
                    "method", "any_view_score"])
        for method in METHODS:
            for (sid, arm), (meta, s) in sorted(per_source[method].items()):
                w.writerow([sid, meta["split"], arm, meta["label"],
                            meta["generator"], method, f"{s:.6f}"])
    with open(out_dir / "results.json", "w") as fh:
        json.dump(results, fh, indent=2, default=str)
    return results


def write_summary(out_dir, results, manifest, native):
    lines = [
        "# UFD + TrustMark strong-detector validation — SUMMARY",
        "",
        "Fresh rebuild on public cohort (original data deleted; draft numbers",
        "must be replaced by these). Cohort: Defactify/MS-COCOAI validation",
        "split, caption-group source-disjoint fit/tune/calibrate/test.",
        f"Sources: {len(manifest)} "
        f"(real={sum(1 for r in manifest if int(r['label'])==0)}, "
        f"AI={sum(1 for r in manifest if int(r['label'])==1)}).",
        "Detector: official UniversalFakeDetect fc probe on CLIP ViT-L/14.",
        "Watermark: TrustMark Q BCH_5. Gate: replacement gate v2 (explicit",
        "closed form in results.json); original psi-gamma form is missing.",
        "",
        "| Method | Marked AUC | Unmarked AUC | Marked recall@cal5% | "
        "Unmarked recall@cal5% | Photo FPR@cal5% | Photo FPR@cal1% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in METHODS:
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", default="/workspace/prior-work-results/ufd-trustmark")
    ap.add_argument("--n-real", type=int, default=1500)  # validation split has 1,500 real
    ap.add_argument("--n-ai-per-gen", type=int, default=300)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--bootstrap", type=int, default=1000)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    print(LICENCE_NOTES)
    t_start = time.time()
    out_dir = Path(args.out)
    (out_dir / "downloads").mkdir(parents=True, exist_ok=True)
    log("Runtime estimate: downloads ~1.6 GB (Defactify val 0.68 GB + CLIP "
        "0.89 GB + TrustMark models); scoring ~20-50 min on A40; total <2 h. "
        "STOP and report if downloads exceed caps or scoring ETA >90 min.")

    parquet_paths = []
    for rel, cap in DEFACTIFY_FILES:
        url = (f"https://huggingface.co/datasets/wx0111/Defactify_Image_Dataset"
               f"/resolve/{DEFACTIFY_REV}/{rel}")
        parquet_paths.append(download(
            url, out_dir / "downloads" / Path(rel).name, cap))
    fc_path = download(UFD_FC_URL, out_dir / "downloads" / "fc_weights.pth",
                       100_000, expected_size=UFD_FC_SIZE)

    manifest = build_manifest(parquet_paths, out_dir,
                              args.n_real, args.n_ai_per_gen)
    images, native = load_images(parquet_paths, manifest)
    raw_path = score_raw(manifest, images, fc_path, out_dir, args.batch_size)
    results = evaluate(raw_path, out_dir, args.bootstrap)
    write_summary(out_dir, results, manifest, native)

    record = {
        "seed": SEED, "payload": PAYLOAD, "views": VIEWS,
        "defactify_revision": DEFACTIFY_REV,
        "ufd_commit": UFD_COMMIT,
        "cohort": {"n_real": args.n_real, "n_ai_per_gen": args.n_ai_per_gen,
                   "sources": len(manifest)},
        "native_sizes_sample": dict(list(native.items())[:5]),
        "runtime_seconds": time.time() - t_start,
        "note": "Fresh rebuild; original data deleted. Gate v2 replaces "
                "missing psi-gamma closed form.",
    }
    try:
        import torch
        record["torch"] = torch.__version__
        record["gpu"] = (torch.cuda.get_device_name(0)
                         if torch.cuda.is_available() else None)
    except Exception as exc:  # pragma: no cover
        record["torch_error"] = str(exc)
    (out_dir / "run_record.json").write_text(json.dumps(record, indent=2))
    sums = []
    for name in ["manifest.csv", "scores_raw.csv", "scores_by_method.csv",
                 "results.json", "SUMMARY.md", "run_record.json"]:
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
