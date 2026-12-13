#!/usr/bin/env python3
"""WAVES (An et al., ICML 2024) attacks on the locked subset — stub.

Official code: https://github.com/umd-huang-lab/WAVES (README says MIT, no
licence file detected; vendored guided_diffusion/ldm/tree_ring keep their
own terms — audit §7). Pins: torch 2.1.0+cu118, diffusers 0.23.1, xformers
cu118 -> separate .venv-waves. Regeneration needs SD/VAE models (multi-GB);
adversarial embedding needs CLIP/VAE/ResNet extractors; surrogate attacks
need surrogate training. All downloads explicit + hash-checked.

Families: distortions | regeneration | adversarial. Run distortions first
(cheap sanity), pilot regeneration/adversarial on a timed subset, then scale.
Attacked images are NOT scores: write them to --attacked-dir with a manifest
(same source_id/split/arm, view='waves_<attack>_<strength>'), then re-score
with each detector/watermark stub and compute matched-FPR metrics.
Label results 'WAVES <family> attacks on locked subset', not 'WAVES benchmark'
unless the full official protocol (26 attacks, 5k images, TPR@0.1%FPR) ran.
"""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_json_config
from official_adapter import add_common_args, run_official

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    add_common_args(p, weights=False)
    p.add_argument("--family", required=True,
                   choices=["distortions", "regeneration", "adversarial"])
    p.add_argument("--attacked-dir", required=True,
                   help="where attacked images + attacked manifest are written")
    args = p.parse_args()
    cfg = load_json_config(args.config, "waves")
    key = f"command_template_{args.family}"
    if not cfg.get(key):
        die(f"waves config missing {key!r}; fill it from the pinned official README/CLI "
            "for that family (env vars DATA_DIR/MODEL_DIR/... must be recorded in config).")
    if args.family != "distortions" and not cfg.get("model_sha256"):
        die(f"WAVES {args.family} needs external models; record model_sha256 (+ licence) "
            "in configs/waves.json after explicit download approval. Refusing unpinned models.")
    cfg["command_template"] = cfg[key]
    cfg.setdefault("weights_sha256", cfg.get("model_sha256"))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(cfg, fh)
        args.config = fh.name
    try:
        # output = attacked manifest CSV; attacked images go to --attacked-dir
        run_official(f"waves_{args.family}", args, weights=False,
                     extra_placeholders={"attacked_dir": args.attacked_dir,
                                         "family": args.family})
    finally:
        os.unlink(args.config)
