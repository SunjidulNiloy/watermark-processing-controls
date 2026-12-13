#!/usr/bin/env python3
"""Stable Signature (Fernandez et al., ICCV 2023) extractor inference — stub.

Official code: https://github.com/facebookresearch/stable_signature
Extractor weights: dec_48b.pth / dec_48b_whit.torchscript.pt via
dl.fbaipublicfiles.com (audit §5). Licence: majority CC-BY-NC.
Scope here is EXTRACTOR ONLY on existing images (bit agreement vs the
per-source payload in the manifest/config). Generation with the watermarked
SD2 decoder needs a full SD checkpoint + licence approval and is a separate,
explicitly approved job — not enabled by this stub.

Meaningful only on Stable-Signature-carrying images, plus false-positive
bit agreement on non-carriers; it cannot detect other schemes' watermarks.
Fill configs/stable_signature.json from the pinned README; dry-run first.
Score convention: higher = more AI/watermark-like (e.g. bit agreement or
-log10 p-value); record the exact definition in the config.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from official_adapter import add_common_args, run_official

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    add_common_args(p, weights=True)
    p.add_argument("--payload-file", default=None,
                   help="per-source 48-bit payload CSV (required for bit-agreement scoring)")
    args = p.parse_args()
    run_official("stable_signature_extractor", args, weights=True,
                 extra_placeholders={"payload_file": args.payload_file or ""})
