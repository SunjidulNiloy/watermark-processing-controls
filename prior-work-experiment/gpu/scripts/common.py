"""Shared safety guards, manifest validation, hashing, and matched-FPR metrics.

Stdlib only, on purpose: every stub must fail with a clear message on a bare
machine (no torch, no data, no weights) instead of an ImportError traceback.
Nothing in this module downloads, rents, creates accounts, or imports
third-party method code.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

EXIT_BLOCKED = 2  # missing approval / data / weights / config (expected, not a crash)

ARMS = {"real", "ai_unmarked", "ai_marked", "real_opposite_message", "real_attacker_marked"}
SPLITS = {"fit", "tune", "calibrate", "lockbox"}
# Columns every input manifest must carry (one row per image/view).
MANIFEST_COLUMNS = ["source_id", "image_id", "image_path", "split", "arm", "label", "view"]
# Columns every per-source score output must carry (one row per source/arm/view).
SCORE_COLUMNS = ["source_id", "split", "arm", "label", "view", "method", "score", "n_images"]


def die(message: str) -> "SystemExit":
    print(f"BLOCKED: {message}", file=sys.stderr)
    print("No download, rental, account creation, or third-party code was run.", file=sys.stderr)
    raise SystemExit(EXIT_BLOCKED)


def require_approval(flag_value: bool, flag_name: str, what: str) -> None:
    if not flag_value:
        die(f"{what} requires explicit {flag_name}. Re-run only after the user approves it.")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def require_file(path_str: str | None, what: str, expected_sha256: str | None = None) -> Path:
    if not path_str:
        die(f"{what} not supplied. Pass its path explicitly; nothing is auto-downloaded.")
    path = Path(path_str).expanduser()
    if not path.is_file():
        die(f"{what} not found: {path}")
    if expected_sha256:
        if len(expected_sha256) != 64 or any(c not in "0123456789abcdef" for c in expected_sha256.lower()):
            die(f"expected SHA-256 for {what} is not 64 hex chars: {expected_sha256!r}")
        actual = sha256_file(path)
        if actual != expected_sha256.lower():
            die(f"SHA-256 mismatch for {what} ({path}):\n  expected {expected_sha256.lower()}\n  actual   {actual}")
    return path


def require_dir(path_str: str | None, what: str) -> Path:
    if not path_str:
        die(f"{what} not supplied. Pass its path explicitly; nothing is auto-cloned/downloaded.")
    path = Path(path_str).expanduser()
    if not path.is_dir():
        die(f"{what} is not a directory: {path}")
    return path


def load_json_config(path_str: str | None, what: str) -> dict:
    path = require_file(path_str, f"{what} config")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"{what} config is not valid JSON ({path}): {exc}")
    if not isinstance(cfg, dict):
        die(f"{what} config must be a JSON object: {path}")
    return cfg


def check_no_placeholders(cfg: dict, required: list[str], what: str) -> None:
    """Fail if required config keys are missing/null/TODO — never guess values."""
    bad = [k for k in required
           if cfg.get(k) is None or (isinstance(cfg.get(k), str) and cfg[k].strip().upper().startswith("TODO"))]
    if bad:
        die(f"{what} config has unset required field(s): {', '.join(bad)}. "
            "Fill them from the pinned official repo/README on the pod and record the source; "
            "this stub will not invent entrypoints, weights, or hyperparameters.")


def verify_git_head(repo: Path, expected_sha: str | None, what: str) -> str:
    """Read-only check that a manually cloned official repo is at the pinned commit."""
    if not expected_sha:
        die(f"{what}: no pinned commit SHA in config. Pin the exact commit you reviewed; "
            "refusing to run unpinned third-party code.")
    try:
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=30, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"],
                               capture_output=True, text=True, timeout=30, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        die(f"{what}: cannot read git HEAD in {repo} ({exc}). Clone it manually at the pinned commit first.")
    if head != expected_sha:
        die(f"{what}: repo HEAD {head} != pinned {expected_sha}. Check out the pinned commit or re-review and re-pin.")
    if dirty:
        die(f"{what}: repo working tree is dirty; record/commit deviations explicitly before running:\n{dirty}")
    return head


def read_manifest(path_str: str | None, *, require_images_exist: bool = False) -> list[dict]:
    path = require_file(path_str, "input manifest CSV")
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        die(f"manifest is empty: {path}")
    missing = [c for c in MANIFEST_COLUMNS if c not in rows[0]]
    if missing:
        die(f"manifest {path} missing column(s): {', '.join(missing)} (required: {', '.join(MANIFEST_COLUMNS)})")
    seen_sources: dict[str, str] = {}
    for i, r in enumerate(rows, start=2):
        if r["split"] not in SPLITS:
            die(f"manifest line {i}: split {r['split']!r} not in {sorted(SPLITS)}")
        if r["arm"] not in ARMS:
            die(f"manifest line {i}: arm {r['arm']!r} not in {sorted(ARMS)}")
        if r["label"] not in {"0", "1"}:
            die(f"manifest line {i}: label must be 0 (real) or 1 (AI), got {r['label']!r}")
        if (r["arm"].startswith("real")) != (r["label"] == "0"):
            die(f"manifest line {i}: arm {r['arm']!r} inconsistent with label {r['label']!r}")
        prev = seen_sources.setdefault(r["source_id"], r["split"])
        if prev != r["split"]:
            die(f"source_id {r['source_id']!r} appears in splits {prev!r} and {r['split']!r}; "
                "source-level splits must be disjoint")
        if require_images_exist and not Path(r["image_path"]).expanduser().is_file():
            die(f"manifest line {i}: image not found: {r['image_path']}")
    return rows


def write_scores(rows: list[dict], out_str: str | None, method: str) -> Path:
    if not out_str:
        die("output path not supplied (--output). Per-source scores must be written explicitly.")
    out = Path(out_str).expanduser()
    if out.exists():
        die(f"output already exists, refusing to overwrite: {out} (move it aside or pick a new run dir)")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=SCORE_COLUMNS)
        writer.writeheader()
        for r in rows:
            writer.writerow({c: r[c] for c in SCORE_COLUMNS})
    print(f"wrote {len(rows)} per-source score rows ({method}) -> {out}")
    return out


def aggregate_per_source(image_rows: list[dict], method: str, how: str = "max") -> list[dict]:
    """Collapse image/view rows (with 'score') to one row per source/arm/view.

    Primary endpoint is any-view: callers pass view='any' rows pre-aggregated
    with how='max' across views; per-view rows are kept as secondary output.
    """
    groups: dict[tuple, list[dict]] = {}
    for r in image_rows:
        groups.setdefault((r["source_id"], r["split"], r["arm"], r["label"], r["view"]), []).append(r)
    out = []
    for (sid, split, arm, label, view), rs in sorted(groups.items()):
        scores = [float(r["score"]) for r in rs]
        agg = max(scores) if how == "max" else sum(scores) / len(scores)
        out.append({"source_id": sid, "split": split, "arm": arm, "label": label,
                    "view": view, "method": method, "score": f"{agg:.10g}", "n_images": len(rs)})
    return out


def environment_record(extra: dict | None = None) -> dict:
    rec = {"python": sys.version.split()[0], "platform": sys.platform,
           "cwd": os.getcwd(), "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES")}
    try:  # best-effort only; absence of torch/nvidia-smi is recorded, not fatal here
        rec["nvidia_smi"] = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=30).stdout.strip() or None
    except OSError:
        rec["nvidia_smi"] = None
    if extra:
        rec.update(extra)
    return rec


def write_run_record(out_dir_str: str | None, record: dict) -> None:
    if not out_dir_str:
        return
    out = Path(out_dir_str).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- matched FPR
def threshold_at_fpr(real_scores: list[float], fpr_target: float) -> float:
    """Lowest threshold t (predict AI iff score >= t) with FPR <= target.

    Exact/discrete: candidates are the observed real scores plus +inf.
    With n real sources the finest nonzero FPR step is 1/n, so a 0.1% target
    needs ~50k real sources to be meaningful (see README); this function
    still returns the exact discrete threshold and callers report achieved FPR.
    """
    if not real_scores:
        die("no real (label=0) calibration sources; cannot set a matched-FPR threshold")
    if not (0.0 < fpr_target < 1.0):
        die(f"fpr_target must be in (0,1), got {fpr_target}")
    ordered = sorted(real_scores, reverse=True)
    allowed_fp = int(math.floor(fpr_target * len(ordered)))
    if allowed_fp >= len(ordered):
        return ordered[-1]
    # t must exceed the (allowed_fp+1)-th largest real score; next distinct
    # candidate above it gives FPR <= target with maximal TPR.
    boundary = ordered[allowed_fp]
    above = [s for s in ordered if s > boundary]
    return min(above) if above else math.inf


def auc(pos: list[float], neg: list[float]) -> float:
    if not pos or not neg:
        return float("nan")
    wins = sum(1.0 if p > n else 0.5 if p == n else 0.0 for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def matched_fpr_metrics(cal_real: list[float], eval_rows: list[dict],
                        fpr_targets=(0.05, 0.01)) -> list[dict]:
    """eval_rows: per-source dicts with arm/label/score. One summary row per target."""
    out = []
    arms = sorted({r["arm"] for r in eval_rows})
    for target in fpr_targets:
        thr = threshold_at_fpr(cal_real, target)
        row = {"fpr_target": target, "threshold": thr,
               "calibration_real_n": len(cal_real),
               "achieved_calibration_fpr": sum(s >= thr for s in cal_real) / len(cal_real)}
        for arm in arms:
            scores = [float(r["score"]) for r in eval_rows if r["arm"] == arm]
            rate = sum(s >= thr for s in scores) / len(scores) if scores else float("nan")
            row[f"{arm}_n"] = len(scores)
            row[f"{arm}_rate_at_threshold"] = rate  # TPR for ai_* arms, FPR for real* arms
        pos = [float(r["score"]) for r in eval_rows if str(r["label"]) == "1"]
        neg = [float(r["score"]) for r in eval_rows if str(r["label"]) == "0"]
        row["auc_eval"] = auc(pos, neg)
        out.append(row)
    return out


def cluster_bootstrap_ci(rows: list[dict], statistic, resamples: int = 2000,
                         seed: int = 20261213) -> tuple[float, float]:
    """Source-cluster bootstrap: resample source_ids with replacement."""
    by_source: dict[str, list[dict]] = {}
    for r in rows:
        by_source.setdefault(r["source_id"], []).append(r)
    sources = sorted(by_source)
    if len(sources) < 2:
        die("cluster bootstrap needs >=2 sources")
    rng = random.Random(seed)
    stats = []
    for _ in range(resamples):
        sample = [row for _ in sources for row in by_source[rng.choice(sources)]]
        try:
            value = statistic(sample)
        except Exception:
            continue
        if value == value:  # drop NaN
            stats.append(value)
    if not stats:
        die("cluster bootstrap produced no valid resamples")
    stats.sort()
    return stats[int(0.025 * len(stats))], stats[min(len(stats) - 1, int(0.975 * len(stats)))]
