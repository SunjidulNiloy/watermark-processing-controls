#!/usr/bin/env python3
"""Tree-Ring (Wen et al., NeurIPS 2023) generation + DDIM inversion — stub.

Official code: https://github.com/YuxinWenRick/tree-ring-watermark (MIT).
Old pins (torch 1.13.0, transformers 4.23.1, diffusers 0.11.1): use the
separate .venv-treering (Python 3.10/3.11), never the modern env.
No watermark weights; needs a full diffusion checkpoint (SD 2.1-base alone
~5.21 GB, possibly gated depending on mirror) — download only with explicit
--allow-download via fetch_artifacts.py, a recorded SHA-256, and licence
approval. Detection = DDIM inversion per image: budget the locked subset
size from a timed pilot (e.g. 20 images) before committing the full run.

--mode generate|detect selects the config command_template_<mode>.
Score convention: higher = more watermark-like (record exact statistic,
e.g. negative ring distance / p-value transform, in configs/tree_ring.json).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_json_config
from official_adapter import add_common_args, run_official

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    add_common_args(p, weights=True)  # --weights = diffusion checkpoint file/dir entry
    p.add_argument("--mode", required=True, choices=["generate", "detect"])
    args = p.parse_args()
    cfg = load_json_config(args.config, "tree_ring")
    key = f"command_template_{args.mode}"
    if not cfg.get(key):
        die(f"tree_ring config missing {key!r}; fill it from the pinned official README "
            "(generate and detect have different entrypoints/flags - do not guess them).")
    cfg["command_template"] = cfg[key]
    # Reuse the guard-railed runner with the mode-specific template injected
    # via a temp in-memory override: write it back is NOT done (config stays
    # the reviewed source of truth); instead pass through environment-free argv.
    import json, tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(cfg, fh)
        args.config = fh.name
    try:
        run_official(f"tree_ring_{args.mode}", args, weights=True,
                     require_images=(args.mode == "detect"))
    finally:
        os.unlink(args.config)
