"""Cohort manifest, caption-group splits and image loading.

Cohort: Defactify / MS-COCOAI validation split (pinned revision in config):
MS-COCO real images + caption-aligned synthetic images (SD2.1, SDXL, SD3,
DALL-E 3, Midjourney v6) at native resolution, centre-cropped to 256x256.
Only the two validation parquet shards are downloaded (~679 MB).

Splits are source-disjoint by caption group: caption-aligned real/AI images
of the same caption never cross splits. Split assignment is a deterministic
hash of (caption group, seed): fit .30 / tune .20 / calibrate .20 /
test .30 (lockbox). The manifest stores no pixels.
"""
from __future__ import annotations

import csv
import hashlib
import io
import random
from collections import defaultdict
from pathlib import Path

from .config import Q1Config
from .io_utils import die, log

MANIFEST_FIELDS = ["source_id", "shard", "row", "caption_group", "split",
                   "label", "generator", "label_b"]


def caption_group(caption) -> str:
    norm = " ".join(str(caption).lower().split())
    return hashlib.sha256(norm.encode()).hexdigest()[:16]


def split_of_group(group: str, seed: int) -> str:
    h = int(hashlib.sha256((group + str(seed)).encode()).hexdigest()[:8], 16)
    r = h % 100
    return "fit" if r < 30 else "tune" if r < 50 else "calibrate" if r < 70 else "test"


def build_manifest(parquet_paths, out_dir: Path, cfg: Q1Config):
    """Sample the stratified cohort; returns manifest rows (cached to CSV)."""
    manifest_path = out_dir / "manifest.csv"
    if manifest_path.is_file():
        with open(manifest_path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        log(f"cached manifest: {len(rows)} sources")
        return rows
    try:
        import pyarrow.parquet as pq
    except ImportError:
        die("pyarrow missing: pip install pyarrow==16.1.0 (see README)")
    pool = []  # (shard_idx, row_idx, caption, label_a, label_b)
    for si, path in enumerate(parquet_paths):
        table = pq.read_table(path, columns=["Caption", "Label_A", "Label_B"])
        caps = table["Caption"].to_pylist()
        la = table["Label_A"].to_pylist()
        lb = table["Label_B"].to_pylist()
        for ri in range(len(caps)):
            pool.append((si, ri, caps[ri], int(la[ri]), int(lb[ri])))
        log(f"shard {si}: {len(caps)} rows")
    rng = random.Random(cfg.seed)
    rng.shuffle(pool)
    quotas = {0: cfg.n_real}
    for g in range(1, 6):
        quotas[g] = cfg.n_ai_per_gen
    picked, counts = [], defaultdict(int)
    for si, ri, cap, la, lb in pool:
        if counts[lb] >= quotas.get(lb, 0):
            continue
        grp = caption_group(cap)
        picked.append({
            "source_id": f"defactify-val-s{si}-r{ri}",
            "shard": si, "row": ri, "caption_group": grp,
            "split": split_of_group(grp, cfg.seed),
            "label": la, "generator": cfg.generators.get(lb, f"label_b_{lb}"),
            "label_b": lb,
        })
        counts[lb] += 1
        if all(counts[g] >= quotas[g] for g in quotas):
            break
    short = {g: (counts[g], quotas[g]) for g in quotas if counts[g] < quotas[g]}
    if short:
        die(f"cohort quota shortfall (got, wanted) by Label_B: {short}")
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
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS)
        w.writeheader()
        w.writerows(picked)
    log(f"manifest written: {len(picked)} sources -> {manifest_path}")
    return picked


def load_images(parquet_paths, manifest):
    """Decode sampled images to 256x256 centre-crop PIL images by source_id.

    Returns (images, native_sizes). Pixels stay in memory / on the pod;
    only scores, manifests and hashes are exported.
    """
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
            native[f"defactify-val-s{si}-r{ri}"] = f"{im.width}x{im.height}"
            side = min(im.width, im.height)
            left, top = (im.width - side) // 2, (im.height - side) // 2
            im = im.crop((left, top, left + side, top + side)).resize(
                (256, 256), Image.BILINEAR)
            images[f"defactify-val-s{si}-r{ri}"] = im
        log(f"decoded shard {si}: {len(wanted[si])} images")
    return images, native
