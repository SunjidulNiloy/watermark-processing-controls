#!/usr/bin/env python3
"""Preflight for the RunPod A40 pod. Read-only; installs/downloads/rents nothing.

Checks: GPU visible (nvidia-smi), disk free, manifest validity + split/arm
counts, config placeholders still unset (listed, not fatal in --report mode).
Run this first on the pod and save its output into the run record.
"""
import argparse
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import environment_record, read_manifest


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", default=None)
    p.add_argument("--configs-dir", default=str(Path(__file__).resolve().parent.parent / "configs"))
    p.add_argument("--min-free-gb", type=float, default=100.0,
                   help="warn below this (SD checkpoints + attacked images are multi-GB)")
    args = p.parse_args()

    report = {"environment": environment_record(),
              "disk_free_gb": round(shutil.disk_usage(".").free / 1e9, 1)}
    if report["disk_free_gb"] < args.min_free_gb:
        print(f"WARNING: only {report['disk_free_gb']} GB free (< {args.min_free_gb}); "
              "check volume size before any SD/WAVES download.", file=sys.stderr)
    if not report["environment"]["nvidia_smi"]:
        print("WARNING: nvidia-smi found no GPU. On RunPod this means wrong pod/image; "
              "do not start GPU jobs. (Expected on a CPU-only dev box.)", file=sys.stderr)
    if args.manifest:
        rows = read_manifest(args.manifest, require_images_exist=False)
        report["manifest"] = {
            "rows": len(rows),
            "by_split_arm": dict(sorted(Counter(f"{r['split']}/{r['arm']}" for r in rows).items())),
            "sources": len({r["source_id"] for r in rows}),
            "calibrate_real_sources": len({r["source_id"] for r in rows
                                           if r["split"] == "calibrate" and r["label"] == "0"}),
        }
        n = report["manifest"]["calibrate_real_sources"]
        print(f"calibrate real sources={n}: finest FPR step={1/n:.4%}" if n else
              "WARNING: no calibrate real sources; matched-FPR thresholds impossible.",
              file=sys.stderr)
    unset = {}
    for cfg_path in sorted(Path(args.configs_dir).glob("*.json")):
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        bad = [k for k, v in cfg.items()
               if v is None or (isinstance(v, str) and v.strip().upper().startswith("TODO"))]
        if bad:
            unset[cfg_path.name] = bad
    report["configs_with_unset_fields"] = unset
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
