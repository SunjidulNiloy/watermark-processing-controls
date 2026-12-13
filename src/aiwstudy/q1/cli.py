"""Command-line entry points.

    aiw-q1 self-test
    aiw-q1 run --out /workspace/prior-work-results/ufd-trustmark
    aiw-q1 evaluate --raw scores_raw.csv --out results/   # CPU, no downloads

``run`` downloads pinned artefacts (size-capped, hashed), builds the
manifest, scores on GPU (cached/resumable), evaluates the lockbox and
writes manifest.csv, scores_raw.csv, scores_by_method.csv, results.json,
SUMMARY.md, run_record.json and SHA256SUMS.txt. Export the output folder
before stopping the pod; never export dataset images or model weights.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from dataclasses import replace
from pathlib import Path

from .config import LICENCE_NOTES, Q1Config
from .io_utils import download, log, sha256_file


def _config(args) -> Q1Config:
    cfg = Q1Config.from_json(args.config) if args.config else Q1Config()
    overrides = {}
    for key in ("n_real", "n_ai_per_gen", "batch_size", "bootstrap"):
        val = getattr(args, key, None)
        if val is not None:
            overrides[key] = val
    return replace(cfg, **overrides) if overrides else cfg


def cmd_run(args) -> int:
    from .data import build_manifest, load_images
    from .evaluate import evaluate, write_summary
    from .scoring import score_raw

    cfg = _config(args)
    print(LICENCE_NOTES)
    t_start = time.time()
    out_dir = Path(args.out)
    (out_dir / "downloads").mkdir(parents=True, exist_ok=True)
    log("Runtime estimate: downloads ~1.6 GB (Defactify val 0.68 GB + CLIP "
        "0.89 GB + TrustMark models); scoring ~20-50 min on A40; total <2 h. "
        "STOP and report if downloads exceed caps or scoring ETA >90 min.")
    parquet_paths = [
        download(cfg.defactify_url(rel),
                 out_dir / "downloads" / Path(rel).name, cap)
        for rel, cap in cfg.defactify_files]
    fc_path = download(cfg.ufd_fc_url, out_dir / "downloads" / "fc_weights.pth",
                       100_000, expected_size=cfg.ufd_fc_size)
    manifest = build_manifest(parquet_paths, out_dir, cfg)
    images, native = load_images(parquet_paths, manifest)
    raw_path = score_raw(manifest, images, fc_path, out_dir, cfg)
    results = evaluate(raw_path, out_dir, cfg)
    write_summary(out_dir, results, manifest, cfg)
    record = {
        "config": cfg.to_dict(),
        "native_sizes_sample": dict(list(native.items())[:5]),
        "runtime_seconds": time.time() - t_start,
        "note": "Fresh rebuild; original data deleted. Gate v2 replaces "
                "missing psi-gamma closed form.",
    }
    try:
        import torch
        record["torch"] = torch.__version__
        record["gpu"] = (torch.cuda.get_device_name(0)
                         if torch.cuda.is_available() else None)
    except Exception as exc:  # pragma: no cover
        record["torch_error"] = str(exc)
    (out_dir / "run_record.json").write_text(json.dumps(record, indent=2))
    sums = []
    for name in ["manifest.csv", "scores_raw.csv", "scores_by_method.csv",
                 "results.json", "SUMMARY.md", "run_record.json"]:
        p = out_dir / name
        if p.is_file():
            sums.append(f"{sha256_file(p)}  {name}")
    for p in sorted((out_dir / "downloads").glob("*")):
        sums.append(f"{sha256_file(p)}  downloads/{p.name}")
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
    log(f"ALL DONE in {(time.time() - t_start) / 60:.1f} min. "
        f"Export {out_dir} before stopping the pod.")
    return 0


def cmd_evaluate(args) -> int:
    from .evaluate import evaluate, write_summary
    cfg = _config(args)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = evaluate(Path(args.raw), out_dir, cfg)
    manifest = []
    if args.manifest and Path(args.manifest).is_file():
        with open(args.manifest, newline="") as fh:
            manifest = list(csv.DictReader(fh))
    write_summary(out_dir, results, manifest, cfg)
    return 0


def cmd_self_test(args) -> int:
    from .metrics import (auc_score, paired_bootstrap_diff, threshold_at_fpr,
                          tpr_at_fpr, wilson_ci)
    from .models import fit_logistic, gate_weight, payload_agreement, predict_logistic
    cfg = Q1Config()
    assert abs(auc_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) - 0.75) < 1e-9
    assert auc_score([0, 1], [0.5, 0.5]) == 0.5
    tpr, fpr = tpr_at_fpr([0] * 20 + [1] * 20,
                          [i / 100 for i in range(20)] + [0.9] * 20, 0.05)
    assert tpr == 1.0 and fpr <= 0.05
    thr = threshold_at_fpr([float(i) for i in range(100)], 0.05)
    assert sum(1 for i in range(100) if i >= thr) <= 5
    lo, hi = wilson_ci(5, 100)
    assert 0.0 <= lo < 0.05 < hi <= 1.0
    assert gate_weight(0.5, 0.1, 2.0) == 0.0
    assert gate_weight(1.0, 0.1, 2.0) == 1.0
    assert payload_agreement(cfg.payload, cfg.payload) == 1.0
    assert payload_agreement("", cfg.payload) == 0.5
    m = fit_logistic([[0.0], [0.1], [2.0], [2.1]], [0, 0, 1, 1],
                     l2=0.01, epochs=500)
    assert predict_logistic(m, [2.0]) > 0.8 > predict_logistic(m, [0.0])
    boot = paired_bootstrap_diff(list(range(50)),
                                 lambda s: sum(s) / len(s) - 24.5, n_boot=200)
    assert boot["ci95"][0] < 0 < boot["ci95"][1]
    print("SELF-TEST OK: metrics, gate v2, agreement, logistic, bootstrap")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="aiw-q1", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--config", default=None,
                       help="JSON config (default: configs/q1_validation.json values)")
        p.add_argument("--n-real", type=int, default=None)
        p.add_argument("--n-ai-per-gen", type=int, default=None)
        p.add_argument("--batch-size", type=int, default=None)
        p.add_argument("--bootstrap", type=int, default=None)

    p_run = sub.add_parser("run", help="download, score (GPU) and evaluate")
    common(p_run)
    p_run.add_argument("--out", default="/workspace/prior-work-results/ufd-trustmark")
    p_run.set_defaults(fn=cmd_run)

    p_eval = sub.add_parser("evaluate", help="evaluate cached raw scores (CPU)")
    common(p_eval)
    p_eval.add_argument("--raw", required=True)
    p_eval.add_argument("--manifest", default=None)
    p_eval.add_argument("--out", required=True)
    p_eval.set_defaults(fn=cmd_evaluate)

    p_test = sub.add_parser("self-test", help="pure-python checks, no downloads")
    p_test.set_defaults(fn=cmd_self_test)

    # Backwards compatibility: the original single-file script accepted
    # `--self-test` and bare run flags. Keep both working.
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
