#!/usr/bin/env python3
"""Matched-FPR metrics from per-source score CSVs (pure stdlib, CPU-safe).

Protocol (../PROTOCOL.md, README): threshold per method is set ONLY on
calibrate-split real sources (any-view primary endpoint), then applied
unchanged to lockbox. Reports AUC, TPR per AI arm and FPR per real arm at
FPR targets 5% and 1% (0.1% only with ~50k real calibration sources; the
script warns and still reports achieved discrete FPR). Optional paired
source-cluster bootstrap CI for the TPR difference between two methods.
Never pool draft / Phase 6 / new-cohort scores in one file.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (SCORE_COLUMNS, cluster_bootstrap_ci, die, matched_fpr_metrics,
                    threshold_at_fpr)


def load_scores(path_str: str) -> list[dict]:
    path = Path(path_str).expanduser()
    if not path.is_file():
        die(f"score file not found: {path}")
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        die(f"score file is empty: {path}")
    missing = [c for c in SCORE_COLUMNS if c not in rows[0]]
    if missing:
        die(f"{path} missing column(s): {', '.join(missing)} (required: {', '.join(SCORE_COLUMNS)})")
    for r in rows:
        try:
            float(r["score"])
        except ValueError:
            die(f"non-numeric score in {path}: {r}")
    return rows


def summarise(rows: list[dict], view: str, targets: list[float]) -> dict:
    cal_real = [float(r["score"]) for r in rows
                if r["split"] == "calibrate" and r["label"] == "0" and r["view"] == view]
    lockbox = [r for r in rows if r["split"] == "lockbox" and r["view"] == view]
    if not cal_real:
        die(f"no calibrate-split real sources at view={view!r}; cannot set matched-FPR thresholds")
    if not lockbox:
        die(f"no lockbox rows at view={view!r}; nothing to evaluate (do not evaluate on calibrate)")
    for t in targets:
        if t <= 0.001 and len(cal_real) < 50000:
            print(f"WARNING: FPR target {t} with only {len(cal_real)} real calibration sources "
                  f"(finest step {1/len(cal_real):.4%}); treat as exploratory, not a 0.1% claim.",
                  file=sys.stderr)
    return {"method": rows[0]["method"], "view": view,
            "metrics": matched_fpr_metrics(cal_real, lockbox, targets)}


def paired_diff(rows_a, rows_b, view, target, arm, resamples, seed):
    """Bootstrap CI for TPR(arm) difference A-B at matched FPR, paired by source."""
    def prep(rows):
        cal = [float(r["score"]) for r in rows if r["split"] == "calibrate"
               and r["label"] == "0" and r["view"] == view]
        thr = threshold_at_fpr(cal, target)
        return {r["source_id"]: float(r["score"]) >= thr for r in rows
                if r["split"] == "lockbox" and r["view"] == view and r["arm"] == arm}
    a, b = prep(rows_a), prep(rows_b)
    common = sorted(set(a) & set(b))
    if not common:
        die(f"no shared lockbox sources for arm={arm!r} view={view!r}; paired diff impossible")
    paired = [{"source_id": s, "diff": int(a[s]) - int(b[s])} for s in common]
    point = sum(r["diff"] for r in paired) / len(paired)
    lo, hi = cluster_bootstrap_ci(
        paired, lambda sample: sum(r["diff"] for r in sample) / len(sample),
        resamples=resamples, seed=seed)
    return {"arm": arm, "fpr_target": target, "n_paired_sources": len(common),
            "tpr_diff_a_minus_b": point, "ci95": [lo, hi], "resamples": resamples, "seed": seed}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scores", nargs="+", required=True, help="per-source score CSV(s), one method each")
    p.add_argument("--view", default="any", help="primary endpoint view (default any = any-view max)")
    p.add_argument("--fpr-targets", default="0.05,0.01")
    p.add_argument("--bootstrap-resamples", type=int, default=2000)
    p.add_argument("--seed", type=int, default=20261213)
    p.add_argument("--output", default=None, help="summary JSON (must not exist); default stdout")
    args = p.parse_args()
    targets = [float(x) for x in args.fpr_targets.split(",")]
    loaded = [load_scores(s) for s in args.scores]
    result = {"view": args.view, "fpr_targets": targets,
              "methods": [summarise(rows, args.view, targets) for rows in loaded]}
    if len(loaded) == 2:
        result["paired_diffs"] = [
            paired_diff(loaded[0], loaded[1], args.view, t, arm,
                        args.bootstrap_resamples, args.seed)
            for t in targets for arm in ("ai_marked", "ai_unmarked")]
    text = json.dumps(result, indent=2, default=str)
    if args.output:
        out = Path(args.output).expanduser()
        if out.exists():
            die(f"output already exists, refusing to overwrite: {out}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
