#!/usr/bin/env python3
"""Backwards-compatible shim for the original single-file GPU script.

The implementation now lives in src/aiwstudy/q1/ (config, data, scoring,
models, metrics, evaluate, cli). Old invocations keep working:

    python3 run_ufd_trustmark_validation.py --self-test
    python3 run_ufd_trustmark_validation.py --n-real 1500 --n-ai-per-gen 300 \
        --out /workspace/prior-work-results/ufd-trustmark
"""
import sys
from pathlib import Path

# Locate the repo root (this file: prior-work-experiment/gpu/scripts/).
for parent in Path(__file__).resolve().parents:
    if (parent / "src" / "aiwstudy" / "q1").is_dir():
        sys.path.insert(0, str(parent / "src"))
        break
from aiwstudy.q1.cli import main  # noqa: E402

if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "--self-test":
        argv = ["self-test"]
    elif not argv or argv[0].startswith("--"):
        argv = ["run"] + argv
    raise SystemExit(main(argv))
