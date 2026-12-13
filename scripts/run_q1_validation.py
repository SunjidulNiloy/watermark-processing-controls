#!/usr/bin/env python3
"""Thin entry point; see aiwstudy.q1.cli. Works without installation:

    PYTHONPATH=src python3 scripts/run_q1_validation.py self-test
    PYTHONPATH=src python3 scripts/run_q1_validation.py run --out results/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aiwstudy.q1.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
