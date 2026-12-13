"""Raw scoring: UniversalFakeDetect logit + TrustMark decode per row.

Detector: official UniversalFakeDetect linear probe (Ojha et al., CVPR
2023), ``fc_weights.pth`` from the official repo at a pinned commit, on
frozen OpenAI CLIP ViT-L/14 features (768-d) via open_clip. Backbone
weights are OpenAI's; preprocessing is open_clip's, a documented deviation
from the original ``clip`` package preprocessing.

Watermark: TrustMark variant Q, BCH_5, official ``trustmark`` PyPI package,
fixed payload from config. Decoder features derive from the public
``decode()`` API (secret string, present flag, schema); raw 100-bit decoder
logits are not exposed by that API.

Arms: real sources get the ``real`` arm; AI sources get ``ai_unmarked`` and
``ai_marked``. Every arm is scored under every view. Output is cached in
``scores_raw.csv`` and resumed row-wise on rerun.
"""
from __future__ import annotations

import csv
import time
from pathlib import Path

from .config import Q1Config
from .edits import apply_view
from .io_utils import die, log
from .models import payload_agreement

RAW_FIELDS = ["source_id", "split", "arm", "label", "generator", "view",
              "ufd_logit", "agreement", "present", "schema", "exact",
              "decoded"]


def work_list(manifest, cfg: Q1Config, done: set):
    work = []
    for r in manifest:
        arms = ["real"] if int(r["label"]) == 0 else ["ai_unmarked", "ai_marked"]
        for arm in arms:
            for view in cfg.views:
                if (r["source_id"], arm, view) not in done:
                    work.append((r, arm, view))
    return work


def score_raw(manifest, images, fc_path, out_dir: Path, cfg: Q1Config):
    raw_path = out_dir / "scores_raw.csv"
    done = set()
    if raw_path.is_file():
        with open(raw_path, newline="") as fh:
            for r in csv.DictReader(fh):
                done.add((r["source_id"], r["arm"], r["view"]))
        log(f"cached raw scores: {len(done)} rows")
    work = work_list(manifest, cfg, done)
    if not work:
        log("raw scoring already complete")
        return raw_path
    log(f"raw scoring {len(work)} source/arm/view rows "
        f"(est. {len(work) / 600:.0f}-{len(work) / 250:.0f} min on A40)")

    import torch
    if not torch.cuda.is_available():
        die("CUDA not available; this stage is for the GPU pod")
    device = "cuda"
    log(f"GPU: {torch.cuda.get_device_name(0)} torch={torch.__version__}")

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
                images[r["source_id"]], cfg.payload)
        if (i + 1) % 500 == 0:
            log(f"trustmark encode {i + 1}/{len(ai_sources)} "
                f"({time.time() - t0:.0f}s)")

    import open_clip
    clip_model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-L-14", pretrained="openai")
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
    log("UFD probe loaded: official fc_weights on CLIP ViT-L/14 features")

    mode = "a" if raw_path.is_file() else "w"
    with open(raw_path, mode, newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=RAW_FIELDS)
        if mode == "w":
            writer.writeheader()
        t0 = time.time()
        for start in range(0, len(work), cfg.batch_size):
            chunk = work[start:start + cfg.batch_size]
            pil_views = []
            for r, arm, view in chunk:
                base = (marked_cache[r["source_id"]] if arm == "ai_marked"
                        else images[r["source_id"]])
                pil_views.append(apply_view(base, view))
            tensors = torch.stack([preprocess(im) for im in pil_views]).to(device)
            with torch.no_grad():
                feats = clip_model.encode_image(tensors).float()
                logits = (feats @ fc_w.T + fc_b).squeeze(1).cpu().tolist()
            for (r, arm, view), im, zp in zip(chunk, pil_views, logits):
                secret, present, schema = tm.decode(im)
                secret = secret or ""
                writer.writerow({
                    "source_id": r["source_id"], "split": r["split"],
                    "arm": arm, "label": r["label"],
                    "generator": r["generator"], "view": view,
                    "ufd_logit": f"{zp:.6f}",
                    "agreement": f"{payload_agreement(secret, cfg.payload):.6f}",
                    "present": int(bool(present)),
                    "schema": schema,
                    "exact": int(secret == cfg.payload and bool(present)),
                    "decoded": secret,
                })
            fh.flush()
            done_n = start + len(chunk)
            if done_n % (cfg.batch_size * 10) < cfg.batch_size or done_n == len(work):
                rate = done_n / max(time.time() - t0, 1e-9)
                log(f"scored {done_n}/{len(work)} rows "
                    f"({rate:.1f} rows/s, eta {(len(work) - done_n) / rate:.0f}s)")
    log(f"raw scores complete -> {raw_path}")
    return raw_path
