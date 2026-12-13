#!/usr/bin/env python3
"""B-Free (Guillaro et al., CVPR 2025) OFFICIAL inference wrapper — stub.

Official code: https://github.com/grip-unina/B-Free (audit/official-availability.md §3)
Weights: BFREE_dino2reg4 (model_epoch_best.pth), GRIP-UNINA informational/
nonprofit licence only; do NOT download the 360k training set (tens of GB,
retraining is out of scope). DINOv2 ViT, 504x504, five-crop averaging.

This stub does not contain or fetch B-Free code/weights and does not guess
its CLI. On the pod: clone at a reviewed commit, fill configs/bfree.json
(pinned_commit_sha, weights_sha256, command_template from that repo's README),
then run with --approve-third-party-code (dry-run first, then --execute).
Output must be per-source scores (schema in README) for matched-FPR scoring.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from official_adapter import add_common_args, run_official

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    add_common_args(p, weights=True)
    run_official("b_free", p.parse_args(), weights=True)
