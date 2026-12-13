#!/usr/bin/env python3
"""Q1 validation RUN3 -- secondary arms on the run2 cohort (same sources).

Purpose (reviewer gaps from q1-paper/submission-checklist.md):
  1. Modern strong-detector arm with OFFICIAL weights: B-Free
     (Guillaro et al., CVPR 2025; grip-unina/B-Free @ c6a9f898, weights
     BFREE_dino2reg4.zip MD5 f3f53fa647848b16cf81c913f148a198).  This is
     simultaneously the exact Guillaro official-model-inference comparison
     (retraining the matched paradigm remains infeasible and is NOT claimed).
     B-Free alone + B-Free-passive rescue fusion vs run2 UFD/rescue.
  2. Regeneration attacks (WAVES-style, labelled as such -- NOT the WAVES
     benchmark): VAE round-trip (stabilityai/sd-vae-ft-mse) on
     calibrate+test; diffusion img2img (runwayml/stable-diffusion-v1-5,
     strength 0.3/0.6, 20 steps) on a seeded subset.
  3. Adaptive white-box attack: PGD (Linf eps=8/255, 20 steps) minimising
     TrustMark soft agreement on marked test subset + real control.
  Exact prior-work status is recorded in results.json (DeepFakeBuster/Wu/
  ImageDetectBench/Tree-Ring/Stable-Signature-generation: blocked or cut,
  with reasons -- see RUNBOOK_RUN3.md).

LOCKBOX STATUS: run3 reuses run2 sources/splits.  The run2 primary endpoint
is unchanged and already evaluated; run3 is a SECONDARY analysis on the same
test sources (thresholds from calibrate split only; B-Free Platt/rescue-B
fit/tuned on fit/tune splits only).  It must be reported as secondary, not
as a fresh lockbox replication.

Budget: RunPod balance US$2.57, A40 ~US$0.60/hr, target <2.5 GPU-hours.
Stages are resumable (cached CSVs) and individually selectable so the pod
can stop between stages: --stages bfree,regen_vae,regen_diff,pgd,evaluate

Reuse: imports run_q1_validation_run2.py from the same directory (manifest,
image loading, views, TrustMark soft decode, metrics, bootstrap).  Pod
volume is expected to still hold run2 downloads/manifest/scores at
/workspace/prior-work-results/q1-run2/ (override with --run2-dir).

Self-test / synthetic test need no torch/GPU:
  python3 run_q1_validation_run3.py --self-test
  python3 run_q1_validation_run3.py --synthetic-test
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import random
import subprocess
import sys
import time
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "run2", HERE / "run_q1_validation_run2.py")
run2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run2)
log, die = run2.log, run2.die

SEED3 = 20261215
BFREE_REPO = "https://github.com/grip-unina/B-Free.git"
BFREE_COMMIT = "c6a9f898782fb466b29af01f21960b67415afb0e"
BFREE_WEIGHTS_URL = ("https://www.grip.unina.it/download/prog/B-Free/"
                     "weights/BFREE_dino2reg4.zip")
BFREE_WEIGHTS_MD5 = "f3f53fa647848b16cf81c913f148a198"
BFREE_WEIGHTS_CAP = 1_500_000_000
BFREE_VIEWS = ["identity", "jpeg30", "crop50"]
VAE_MODEL = "stabilityai/sd-vae-ft-mse"
DIFF_MODEL = "runwayml/stable-diffusion-v1-5"
DIFF_STRENGTHS = [0.3, 0.6]
PGD_EPS = 8.0 / 255.0
PGD_STEPS = 20
STAGES = ["bfree", "regen_vae", "regen_diff", "pgd", "evaluate"]

LICENCE_NOTES = """
LICENCE / PROVENANCE NOTES (read before running):
- B-Free code/weights: GRIP-UNINA, informational/nonprofit only; do not
  redistribute weights. Official repo pinned by commit; weights MD5-checked.
- sd-vae-ft-mse / stable-diffusion-v1-5: Stability AI / RunwayML model
  licences (CreativeML Open RAIL-M); research use, no redistribution here.
- Defactify/MS-COCOAI: as run2 (no clear dataset licence; research only,
  do NOT redistribute images). TrustMark/UFD/CLIP: as run2.
- Run3 = secondary analysis on run2 test sources; primary endpoint unchanged.
"""


# --------------------------------------------------------------------------
# Pure-python helpers (unit-testable)
# --------------------------------------------------------------------------

def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seeded_subset(rows, n, seed=SEED3):
    rows = sorted(rows, key=lambda r: r["source_id"])
    rng = random.Random(seed)
    rng.shuffle(rows)
    return rows[:n]


def rate_at(scores, thr):
    return sum(1 for s in scores if s >= thr) / max(len(scores), 1)


def method_metrics(pos, neg, cal_neg):
    """AUC + TPR@FPR + calibrated-threshold rate for one method/view."""
    y = [1] * len(pos) + [0] * len(neg)
    s = list(pos) + list(neg)
    out = {"auc": run2.auc_score(y, s),
           "tpr_at_fpr05": run2.tpr_at_fpr(y, s, 0.05)[0],
           "tpr_at_fpr01": run2.tpr_at_fpr(y, s, 0.01)[0]}
    for name, fpr in (("cal5", 0.05), ("cal1", 0.01)):
        thr = run2.threshold_at_fpr(cal_neg, fpr)
        out[f"rate_at_{name}"] = rate_at(pos, thr)
        out[f"thr_{name}"] = thr
    return out


def rescue_score(p_passive, p_rescue, p0, B):
    return run2.sigmoid(run2.logit(p_passive) + B * (p_rescue - p0))


def pgd_loss_sign(bit_logits, expected_bits):
    """Gradient sign target: minimise mean sigmoid(s_i * logit_i)."""
    return [1 if b else -1 for b in expected_bits]


# --------------------------------------------------------------------------
# Cohort / images (reuse run2 artefacts on the pod volume)
# --------------------------------------------------------------------------

def load_run2(run2_dir, out_dir):
    manifest_path = Path(run2_dir) / "manifest.csv"
    if not manifest_path.is_file():
        die(f"run2 manifest not found: {manifest_path} "
            f"(pod volume /workspace must hold run2 artefacts)")
    with open(manifest_path, newline="") as fh:
        manifest = list(csv.DictReader(fh))
    shards = sorted((Path(run2_dir) / "downloads").glob("test-*.parquet"))
    if len(shards) < 4:
        die(f"expected 4 Defactify test shards in {run2_dir}/downloads, "
            f"found {len(shards)}")
    images, _ = run2.load_images([str(s) for s in shards[:4]], manifest)
    log(f"run3 cohort: {len(manifest)} sources, {len(images)} images")
    return manifest, images


def arm_images(manifest, images, tm, splits=None):
    """Yield (row, arm, PIL base image); encodes marked arms once."""
    cache = {}
    for r in manifest:
        if splits and r["split"] not in splits:
            continue
        arms = run2.ARMS_REAL if int(r["label"]) == 0 else run2.ARMS_AI
        for arm in arms:
            if arm in ("ai_marked", "real_attacker_marked"):
                key = (r["source_id"], arm)
                if key not in cache:
                    payload = (run2.PAYLOAD if arm == "ai_marked"
                               else run2.ATTACKER_PAYLOAD)
                    cache[key] = tm.encode(images[r["source_id"]], payload)
                yield r, arm, cache[key]
            else:
                yield r, arm, images[r["source_id"]]


def load_trustmark():
    from trustmark import TrustMark
    return TrustMark(verbose=False, model_type="Q",
                     encoding_type=TrustMark.Encoding.BCH_5)


def load_ufd(run2_dir, device):
    import torch
    import open_clip
    fc_path = Path(run2_dir) / "downloads" / "fc_weights.pth"
    if not fc_path.is_file():
        run2.download(run2.UFD_FC_URL, fc_path, 100_000,
                      expected_size=run2.UFD_FC_SIZE)
    model, _, preprocess = open_clip.create_model_and_transforms(
        run2.CLIP_MODEL, pretrained=run2.CLIP_PRETRAINED)
    model = model.to(device).eval()
    state = torch.load(fc_path, map_location="cpu", weights_only=True)
    if isinstance(state, dict) and "weight" not in state:
        for v in state.values():
            if isinstance(v, dict) and "weight" in v:
                state = v
                break
    return model, preprocess, state["weight"].float().to(device), \
        state["bias"].float().to(device)


def score_trustmark_ufd(tm, ufd, pil_list, device):
    """Return list of dicts: ufd_logit, a_soft, exact, present."""
    import torch
    model, preprocess, fc_w, fc_b = ufd
    expected = run2.expected_codeword(tm, run2.PAYLOAD)
    out = []
    bs = 64
    for i in range(0, len(pil_list), bs):
        chunk = pil_list[i:i + bs]
        tensors = torch.stack([preprocess(im) for im in chunk]).to(device)
        with torch.no_grad():
            feats = model.encode_image(tensors).float()
            zp = (feats @ fc_w.T + fc_b).squeeze(1).cpu().tolist()
        bls = run2.soft_decode_batch(tm, chunk, device)
        for z, bl in zip(zp, bls):
            soft = run2.soft_agreement(bl, expected)
            secret, present, _ = run2.hard_decode_fields(tm, bl)
            out.append({"ufd_logit": z, "a_soft": soft["a_soft"],
                        "a_hard": soft["a_hard"],
                        "mean_abs_logit": soft["mean_abs_logit"],
                        "mean_signed_logit": soft["mean_signed_logit"],
                        "present": present,
                        "exact": int(secret == run2.PAYLOAD and present == 1)})
    return out


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    log(f"wrote {path} ({len(rows)} rows)")


def read_csv(path):
    if not Path(path).is_file():
        return None
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


# --------------------------------------------------------------------------
# Stage 1: B-Free official inference (modern detector + Guillaro exact)
# --------------------------------------------------------------------------

def fetch_bfree(out_dir):
    repo = pathlib.Path("/tmp/B-Free")  # /workspace volume forbids git chmod
    if not (repo / "code" / "main_bfree.py").is_file():
        repo.parent.mkdir(parents=True, exist_ok=True)
        log(f"cloning B-Free @ {BFREE_COMMIT}")
        subprocess.run(["git", "clone", "--quiet", BFREE_REPO, str(repo)],
                       check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "--quiet",
                        BFREE_COMMIT], check=True)
    weights_zip = pathlib.Path("/tmp/BFREE_dino2reg4.zip")
    run2.download(BFREE_WEIGHTS_URL, weights_zip, BFREE_WEIGHTS_CAP)
    md5 = md5_file(weights_zip)
    if md5 != BFREE_WEIGHTS_MD5:
        die(f"B-Free weights MD5 {md5} != official {BFREE_WEIGHTS_MD5}")
    weights_dir = repo / "code" / "weights"
    if not (weights_dir / "BFREE_dino2reg4" / "model_epoch_best.pth").is_file():
        weights_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(weights_zip) as zf:
            zf.extractall(weights_dir)
    log("B-Free official code + weights ready (MD5 verified)")
    return repo


def stage_bfree(manifest, images, out_dir, run2_dir, device, batch_size):
    out_csv = out_dir / "bfree_scores.csv"
    if read_csv(out_csv):
        log("bfree: cached scores, skipping")
        return
    import torch
    repo = fetch_bfree(out_dir)
    sys.path.insert(0, str(repo / "code"))
    from main_bfree import get_config          # official code
    from networks import get_network, load_weights
    from utils.normalization import get_list_norm
    from torchvision.transforms import Compose
    # get_config resolves ./weights relative to CWD in official code
    import os
    cwd = os.getcwd()
    os.chdir(repo / "code")
    try:
        _, model_path, arch, norm_type = get_config("BFREE_dino2reg4")
        model = load_weights(get_network(arch), model_path)
    finally:
        os.chdir(cwd)
    model = model.to(device).eval()
    transform = Compose(get_list_norm(norm_type))
    tm = load_trustmark()

    work = []
    for r, arm, base in arm_images(manifest, images, tm):
        for view in BFREE_VIEWS:
            work.append((r, arm, run2.apply_view(base, view, r["source_id"]),
                         view))
    log(f"bfree: scoring {len(work)} arm/view images "
        f"(batched adaptation of official batch-1 code; same model/transform)")
    rows, t0 = [], time.time()
    # Validate batched == single on first 4 (documented deviation check)
    with torch.no_grad():
        for start in range(0, len(work), batch_size):
            chunk = work[start:start + batch_size]
            tensors = torch.stack(
                [transform(im) for _, _, im, _ in chunk]).to(device)
            out = model(tensors).float().cpu()
            if out.shape[1] == 1:
                logits = out[:, 0].tolist()
            elif out.shape[1] == 2:
                logits = (out[:, 1] - out[:, 0]).tolist()
            else:
                die(f"B-Free output width {out.shape[1]} unexpected")
            if start == 0:
                single = model(tensors[:1]).float().cpu()
                s_logit = float(single[0, 0] if single.shape[1] == 1
                                else single[0, 1] - single[0, 0])
                if abs(s_logit - logits[0]) > 1e-4:
                    die("batched B-Free logit != single-image logit; "
                        "batching deviation is not safe, abort")
                log("bfree: batched==single validated on first image")
            for (r, arm, _, view), lg in zip(chunk, logits):
                rows.append({"source_id": r["source_id"], "split": r["split"],
                             "arm": arm, "label": r["label"],
                             "generator": r["generator"], "view": view,
                             "bfree_logit": f"{lg:.6f}"})
            done = start + len(chunk)
            if done % (batch_size * 50) < batch_size or done == len(work):
                rate = done / max(time.time() - t0, 1e-9)
                log(f"bfree {done}/{len(work)} ({rate:.1f}/s, "
                    f"eta {(len(work)-done)/rate:.0f}s)")
    write_csv(out_csv, rows, list(rows[0].keys()))


# --------------------------------------------------------------------------
# Stage 2/3: regeneration attacks
# --------------------------------------------------------------------------

def stage_regen_vae(manifest, images, out_dir, run2_dir, device):
    out_csv = out_dir / "regen_vae_scores.csv"
    if read_csv(out_csv):
        log("regen_vae: cached, skipping")
        return
    import torch
    from diffusers import AutoencoderKL
    from PIL import Image
    import numpy as np
    vae = AutoencoderKL.from_pretrained(
        VAE_MODEL, torch_dtype=torch.float16).to(device).eval()
    tm, ufd = load_trustmark(), load_ufd(run2_dir, device)
    work = [(r, arm, base) for r, arm, base in
            arm_images(manifest, images, tm, splits=("calibrate", "test"))]
    log(f"regen_vae: {len(work)} arm images, VAE round-trip")
    rows, t0 = [], time.time()
    bs = 32
    for start in range(0, len(work), bs):
        chunk = work[start:start + bs]
        arr = np.stack([np.asarray(im) for _, _, im in chunk]).astype(
            np.float32) / 127.5 - 1.0
        x = torch.from_numpy(arr).permute(0, 3, 1, 2).to(
            device, dtype=torch.float16)
        with torch.no_grad():
            recon = vae.decode(vae.encode(x).latent_dist.sample()).sample
        recon = ((recon.float().cpu().numpy().transpose(0, 2, 3, 1) + 1)
                 * 127.5).clip(0, 255).astype("uint8")
        pil = [Image.fromarray(a) for a in recon]
        scores = score_trustmark_ufd(tm, ufd, pil, device)
        for (r, arm, base), sc, rp in zip(chunk, scores, pil):
            rows.append({"source_id": r["source_id"], "split": r["split"],
                         "arm": arm, "label": r["label"],
                         "generator": r["generator"], "attack": "regen_vae",
                         "psnr_db": f"{run2.psnr_db(base, rp):.3f}", **sc})
        if (start // bs) % 20 == 0:
            log(f"regen_vae {start+len(chunk)}/{len(work)} "
                f"({time.time()-t0:.0f}s)")
    write_csv(out_csv, rows, list(rows[0].keys()))


def stage_regen_diff(manifest, images, out_dir, run2_dir, device, n_per_arm):
    out_csv = out_dir / "regen_diff_scores.csv"
    if read_csv(out_csv):
        log("regen_diff: cached, skipping")
        return
    import torch
    from diffusers import StableDiffusionImg2ImgPipeline
    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        DIFF_MODEL, torch_dtype=torch.float16, safety_checker=None)
    pipe = pipe.to(device)
    pipe.set_progress_bar_config(disable=True)
    tm, ufd = load_trustmark(), load_ufd(run2_dir, device)
    by_arm = defaultdict(list)
    for r, arm, base in arm_images(manifest, images, tm, splits=("test",)):
        by_arm[arm].append((r, base))
    work = []
    for arm, items in by_arm.items():
        chosen = seeded_subset([r for r, _ in items], n_per_arm)
        chosen_ids = {r["source_id"] for r in chosen}
        work += [(r, arm, base) for r, base in items
                 if r["source_id"] in chosen_ids]
    log(f"regen_diff: {len(work)} arm images x strengths {DIFF_STRENGTHS}")
    rows, t0 = [], time.time()
    gen = torch.Generator(device=device).manual_seed(SEED3)
    for strength in DIFF_STRENGTHS:
        for start in range(0, len(work), 8):
            chunk = work[start:start + 8]
            out = pipe(prompt=[""] * len(chunk),
                       image=[base for _, _, base in chunk],
                       strength=strength, num_inference_steps=20,
                       guidance_scale=1.0, generator=gen).images
            scores = score_trustmark_ufd(tm, ufd, out, device)
            for (r, arm, base), sc, rp in zip(chunk, scores, out):
                rows.append({"source_id": r["source_id"], "split": r["split"],
                             "arm": arm, "label": r["label"],
                             "generator": r["generator"],
                             "attack": f"regen_diff_s{strength}",
                             "psnr_db": f"{run2.psnr_db(base, rp):.3f}", **sc})
            log(f"regen_diff s={strength} {start+len(chunk)}/{len(work)} "
                f"({time.time()-t0:.0f}s)")
    write_csv(out_csv, rows, list(rows[0].keys()))


# --------------------------------------------------------------------------
# Stage 4: adaptive white-box PGD against TrustMark soft agreement
# --------------------------------------------------------------------------

def stage_pgd(manifest, images, out_dir, run2_dir, device, n_per_arm):
    out_csv = out_dir / "pgd_scores.csv"
    if read_csv(out_csv):
        log("pgd: cached, skipping")
        return
    import torch
    import numpy as np
    from PIL import Image
    tm, ufd = load_trustmark(), load_ufd(run2_dir, device)
    expected = run2.expected_codeword(tm, run2.PAYLOAD)
    signs = torch.tensor(pgd_loss_sign(None, expected),
                         dtype=torch.float32, device=device)
    by_arm = defaultdict(list)
    for r, arm, base in arm_images(manifest, images, tm, splits=("test",)):
        if arm in ("ai_marked", "real"):
            by_arm[arm].append((r, base))
    work = []
    for arm, items in by_arm.items():
        chosen = {r["source_id"] for r in
                  seeded_subset([r for r, _ in items], n_per_arm)}
        work += [(r, arm, base) for r, base in items
                 if r["source_id"] in chosen]
    log(f"pgd: {len(work)} images, eps={PGD_EPS:.4f}, steps={PGD_STEPS}")
    rows, t0 = [], time.time()
    bs = 16
    for start in range(0, len(work), bs):
        chunk = work[start:start + bs]
        arr = np.stack([np.asarray(base) for _, _, base in chunk]).astype(
            np.float32) / 255.0
        x0 = torch.from_numpy(arr).permute(0, 3, 1, 2).to(device)
        x = x0.clone().detach()
        alpha = PGD_EPS / 4
        for _ in range(PGD_STEPS):
            x.requires_grad_(True)
            # TrustMark decoder input range [-1,1] (see run2 soft decode)
            logits = tm.decoder.decoder(x * 2.0 - 1.0)
            loss = torch.sigmoid(signs * logits).mean()  # minimise agreement
            grad = torch.autograd.grad(loss, x)[0]
            x = (x.detach() - alpha * grad.sign())
            x = torch.max(torch.min(x, x0 + PGD_EPS), x0 - PGD_EPS)
            x = x.clamp(0, 1).detach()
        adv = (x.cpu().numpy().transpose(0, 2, 3, 1) * 255).clip(
            0, 255).astype("uint8")
        pil = [Image.fromarray(a) for a in adv]
        scores = score_trustmark_ufd(tm, ufd, pil, device)
        for (r, arm, base), sc, rp in zip(chunk, scores, pil):
            rows.append({"source_id": r["source_id"], "split": r["split"],
                         "arm": arm, "label": r["label"],
                         "generator": r["generator"], "attack": "pgd_eps8",
                         "psnr_db": f"{run2.psnr_db(base, rp):.3f}", **sc})
        log(f"pgd {start+len(chunk)}/{len(work)} ({time.time()-t0:.0f}s)")
    write_csv(out_csv, rows, list(rows[0].keys()))


# --------------------------------------------------------------------------
# Evaluation (pure python; thresholds calibrate-only)
# --------------------------------------------------------------------------

def evaluate(out_dir, run2_dir, n_boot):
    results = {"secondary_analysis": True,
               "primary_endpoint_unchanged": True,
               "exact_prior_work_status": {
                   "bfree_guillaro": "official model inference (this run)",
                   "deepfakebuster": "blocked: no official code/weights",
                   "wu_advmark": "blocked: reference-only code, retraining",
                   "wu_conditional": "blocked: no code, paywalled",
                   "imagedetectbench": "blocked: repo/data incomplete",
                   "tree_ring": "cut: generation+inversion cost/old pins",
                   "stable_signature": "cut: generation needs SD decoder; "
                                       "extractor-only FP low value",
                   "fatformer_aide_npr": "cut: B-Free is stronger/modern; "
                                         "budget",
                   "waves_full": "not claimed; WAVES-style regen/PGD subset"}}
    # --- B-Free ---
    bf = read_csv(out_dir / "bfree_scores.csv")
    run2_raw = read_csv(Path(run2_dir) / "scores_raw.csv")
    if bf and run2_raw:
        rescue_rows = {}
        fit = [r for r in run2_raw if r["split"] == "fit"
               and r["arm"] in ("real", "ai_marked")]
        # rescue model refit exactly as run2 (decoder features, fit split)
        X = [run2.decoder_features(r) for r in fit]
        y = [int(r["label"]) for r in fit]
        rmodel = run2.fit_logistic(X, y)
        p0 = sum(run2.predict_logistic(rmodel, run2.decoder_features(r))
                 for r in fit if r["arm"] == "real") / max(
                     sum(1 for r in fit if r["arm"] == "real"), 1)
        for r in run2_raw:
            rescue_rows[(r["source_id"], r["arm"], r["view"])] = \
                run2.predict_logistic(rmodel, run2.decoder_features(r))
        results["bfree"] = {}
        for view in BFREE_VIEWS:
            def sel(split, arm):
                return [r for r in bf if r["split"] == split
                        and r["arm"] == arm and r["view"] == view]
            platt = run2.fit_platt(
                [float(r["bfree_logit"]) for r in sel("fit", "real") +
                 sel("fit", "ai_unmarked")],
                [int(r["label"]) for r in sel("fit", "real") +
                 sel("fit", "ai_unmarked")])
            def p_passive(r):
                return run2.sigmoid(platt["a"] * float(r["bfree_logit"])
                                    + platt["b"])
            # tune rescue B on tune split (marked recall@cal5 proxy: AUC)
            cal_neg_bf = [float(r["bfree_logit"]) for r in sel("calibrate", "real")]
            best_B, best_tpr = None, -1
            for B in (0, 2, 4, 8, 16, 32, 64):
                pos = [rescue_score(p_passive(r),
                                    rescue_rows[(r["source_id"], r["arm"], view)],
                                    p0, B) for r in sel("tune", "ai_marked")]
                neg = [rescue_score(p_passive(r),
                                    rescue_rows[(r["source_id"], r["arm"], view)],
                                    p0, B) for r in sel("tune", "real")]
                tpr = run2.tpr_at_fpr([1] * len(pos) + [0] * len(neg),
                                      pos + neg, 0.05)[0]
                if tpr > best_tpr:
                    best_B, best_tpr = B, tpr
            entry = {"platt": platt, "rescue_B_tuned": best_B}
            for name, score_fn in (
                    ("bfree_only", lambda r: float(r["bfree_logit"])),
                    ("bfree_rescue", lambda r, B=best_B: rescue_score(
                        p_passive(r),
                        rescue_rows[(r["source_id"], r["arm"], view)], p0, B))):
                cal_neg = [score_fn(r) for r in sel("calibrate", "real")]
                entry[name] = {
                    "marked": method_metrics(
                        [score_fn(r) for r in sel("test", "ai_marked")],
                        [score_fn(r) for r in sel("test", "real")], cal_neg),
                    "unmarked": method_metrics(
                        [score_fn(r) for r in sel("test", "ai_unmarked")],
                        [score_fn(r) for r in sel("test", "real")], cal_neg),
                    "attacker_rate_at_cal5": rate_at(
                        [score_fn(r) for r in sel("test", "real_attacker_marked")],
                        run2.threshold_at_fpr(cal_neg, 0.05)),
                    "photo_rate_at_cal5": rate_at(
                        [score_fn(r) for r in sel("test", "real")],
                        run2.threshold_at_fpr(cal_neg, 0.05))}
            results["bfree"][view] = entry
    # --- Attacks ---
    for stage, fname in (("regen_vae", "regen_vae_scores.csv"),
                         ("regen_diff", "regen_diff_scores.csv"),
                         ("pgd", "pgd_scores.csv")):
        rows = read_csv(out_dir / fname)
        if not rows:
            continue
        results[stage] = {}
        for attack in sorted({r["attack"] for r in rows}):
            sub = [r for r in rows if r["attack"] == attack]
            entry = {}
            for arm in sorted({r["arm"] for r in sub}):
                a = [r for r in sub if r["arm"] == arm]
                entry[arm] = {
                    "n": len(a),
                    "mean_a_soft": sum(float(r["a_soft"]) for r in a) / len(a),
                    "exact_rate": sum(float(r["exact"]) for r in a) / len(a),
                    "mean_psnr_db": sum(float(r["psnr_db"]) for r in a) / len(a)}
            # marked vs real AUC on a_soft (test rows; regen_vae has cal too)
            test = [r for r in sub if r["split"] == "test"]
            pos = [float(r["a_soft"]) for r in test if r["arm"] == "ai_marked"]
            neg = [float(r["a_soft"]) for r in test if r["arm"] == "real"]
            if pos and neg:
                entry["a_soft_auc_marked_vs_real"] = run2.auc_score(
                    [1] * len(pos) + [0] * len(neg), pos + neg)
            results[stage][attack] = entry
    (out_dir / "results.json").write_text(json.dumps(results, indent=1))
    lines = ["# Q1 run3 — secondary analysis (same test sources as run2)", "",
             "Primary endpoint unchanged. Thresholds calibrate-only.", ""]
    if "bfree" in results:
        lines += ["## B-Free official (modern detector / Guillaro exact "
                  "inference)", "",
                  "| View | Method | Marked AUC | Marked rate@cal5 | "
                  "Unmarked AUC | Photo FPR | Attacker FPR |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for view, e in results["bfree"].items():
            for m in ("bfree_only", "bfree_rescue"):
                d = e[m]
                lines.append(
                    f"| {view} | {m} | {d['marked']['auc']:.4f} | "
                    f"{d['marked']['rate_at_cal5']:.4f} | "
                    f"{d['unmarked']['auc']:.4f} | "
                    f"{d['photo_rate_at_cal5']:.4f} | "
                    f"{d['attacker_rate_at_cal5']:.4f} |")
        lines.append("")
    for stage in ("regen_vae", "regen_diff", "pgd"):
        if stage in results:
            lines += [f"## {stage}", ""]
            for attack, e in results[stage].items():
                lines.append(f"### {attack}")
                for arm, d in e.items():
                    if isinstance(d, dict):
                        lines.append(
                            f"- {arm}: n={d['n']} a_soft={d['mean_a_soft']:.4f} "
                            f"exact={d['exact_rate']:.4f} "
                            f"PSNR={d['mean_psnr_db']:.2f} dB")
                if "a_soft_auc_marked_vs_real" in e:
                    lines.append("- a_soft AUC marked vs real: "
                                 f"{e['a_soft_auc_marked_vs_real']:.4f}")
            lines.append("")
    lines += ["## Exact prior-work status", ""]
    for k, v in results["exact_prior_work_status"].items():
        lines.append(f"- {k}: {v}")
    (out_dir / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    log(f"evaluation written -> {out_dir}/SUMMARY.md, results.json")
    return results


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------

def self_test():
    assert abs(rescue_score(0.5, 0.5, 0.5, 32) - 0.5) < 1e-9
    assert rescue_score(0.5, 0.9, 0.5, 32) > 0.99
    m = method_metrics([0.9, 0.8], [0.1, 0.2], [0.1, 0.2, 0.3])
    assert m["auc"] == 1.0 and m["rate_at_cal5"] == 1.0
    rows = [{"source_id": f"s{i}"} for i in range(100)]
    assert seeded_subset(rows, 10) == seeded_subset(rows, 10)
    assert pgd_loss_sign(None, [1, 0, 1]) == [1, -1, 1]
    print("SELF-TEST OK: rescue, metrics, subset, pgd signs")


def synthetic_test():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        out, run2_dir = Path(td) / "out", Path(td) / "run2"
        out.mkdir(); run2_dir.mkdir()
        rng = random.Random(1)
        bf, raw = [], []
        for split in ("fit", "tune", "calibrate", "test"):
            for i in range(60):
                for arm, label, base in (("real", 0, -2), ("ai_unmarked", 1, 1),
                                         ("ai_marked", 1, 1),
                                         ("real_attacker_marked", 0, -2)):
                    if (label == 0) != arm.startswith("real"):
                        continue
                    sid = f"{split}-{arm}-{i}"
                    for view in BFREE_VIEWS:
                        bf.append({"source_id": sid, "split": split, "arm": arm,
                                   "label": label, "generator": "x",
                                   "view": view,
                                   "bfree_logit": base + rng.gauss(0, 0.5)})
                        a = 0.95 if arm == "ai_marked" else 0.5
                        raw.append({"source_id": sid, "split": split, "arm": arm,
                                    "label": label, "generator": "x",
                                    "view": view, "ufd_logit": 0, "a_soft": a,
                                    "a_hard": a, "mean_abs_logit": 1,
                                    "mean_signed_logit": 1 if a > 0.6 else 0,
                                    "a_soft_attacker": 0.5, "present": int(a > 0.6),
                                    "schema": 1, "exact": int(a > 0.6),
                                    "exact_attacker": 0, "agreement_text": a,
                                    "decoded": "", "bit_logits": ""})
        write_csv(out / "bfree_scores.csv", bf, list(bf[0].keys()))
        write_csv(run2_dir / "scores_raw.csv", raw, list(raw[0].keys()))
        write_csv(out / "pgd_scores.csv",
                  [{"source_id": "s", "split": "test", "arm": "ai_marked",
                    "label": 1, "generator": "x", "attack": "pgd_eps8",
                    "psnr_db": 40, "ufd_logit": 0, "a_soft": 0.55,
                    "a_hard": 0.5, "mean_abs_logit": 1, "mean_signed_logit": 0,
                    "present": 0, "exact": 0},
                   {"source_id": "t", "split": "test", "arm": "real",
                    "label": 0, "generator": "x", "attack": "pgd_eps8",
                    "psnr_db": 40, "ufd_logit": 0, "a_soft": 0.5,
                    "a_hard": 0.5, "mean_abs_logit": 1, "mean_signed_logit": 0,
                    "present": 0, "exact": 0}],
                  ["source_id", "split", "arm", "label", "generator", "attack",
                   "psnr_db", "ufd_logit", "a_soft", "a_hard",
                   "mean_abs_logit", "mean_signed_logit", "present", "exact"])
        res = evaluate(out, run2_dir, 10)
        assert res["bfree"]["identity"]["bfree_only"]["marked"]["auc"] > 0.9
        assert (out / "SUMMARY.md").is_file()
    print("SYNTHETIC-TEST OK: bfree fusion + attack evaluation end-to-end")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--synthetic-test", action="store_true")
    ap.add_argument("--out", default="/workspace/prior-work-results/q1-run3")
    ap.add_argument("--run2-dir",
                    default="/workspace/prior-work-results/q1-run2")
    ap.add_argument("--stages", default=",".join(STAGES))
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--n-diff-per-arm", type=int, default=200)
    ap.add_argument("--n-pgd-per-arm", type=int, default=300)
    ap.add_argument("--bootstrap", type=int, default=1000)
    args = ap.parse_args()
    if args.self_test:
        self_test(); return
    if args.synthetic_test:
        synthetic_test(); return
    print(LICENCE_NOTES)
    out_dir, run2_dir = Path(args.out), Path(args.run2_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stages = [s.strip() for s in args.stages.split(",") if s.strip()]
    unknown = set(stages) - set(STAGES)
    if unknown:
        die(f"unknown stages {unknown}; choose from {STAGES}")
    (out_dir / "PREREGISTRATION_RUN3.md").write_text(
        "# Run3 preregistration (secondary analysis)\n\n"
        f"Stages: {stages}. B-Free views {BFREE_VIEWS}; diffusion strengths "
        f"{DIFF_STRENGTHS} n/arm={args.n_diff_per_arm}; PGD eps={PGD_EPS} "
        f"steps={PGD_STEPS} n/arm={args.n_pgd_per_arm}. Thresholds "
        "calibrate-only; Platt/rescue-B fit/tune only. Primary run2 "
        "endpoint unchanged.\n")
    if stages == ["evaluate"]:
        evaluate(out_dir, run2_dir, args.bootstrap); return
    import torch
    if not torch.cuda.is_available():
        die("CUDA not available; run3 GPU stages need the A40 pod")
    device = "cuda"
    log(f"GPU: {torch.cuda.get_device_name(0)} torch={torch.__version__}")
    manifest, images = load_run2(run2_dir, out_dir)
    t0 = time.time()
    if "bfree" in stages:
        stage_bfree(manifest, images, out_dir, run2_dir, device,
                    args.batch_size)
    if "regen_vae" in stages:
        stage_regen_vae(manifest, images, out_dir, run2_dir, device)
    if "regen_diff" in stages:
        stage_regen_diff(manifest, images, out_dir, run2_dir, device,
                         args.n_diff_per_arm)
    if "pgd" in stages:
        stage_pgd(manifest, images, out_dir, run2_dir, device,
                  args.n_pgd_per_arm)
    if "evaluate" in stages:
        evaluate(out_dir, run2_dir, args.bootstrap)
    log(f"ALL DONE in {(time.time()-t0)/60:.1f} min. Export {out_dir} "
        f"before stopping the pod.")


if __name__ == "__main__":
    main()
