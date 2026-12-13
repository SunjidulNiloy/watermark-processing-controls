#!/usr/bin/env python3
"""UniversalFakeDetect (UFD) + reliability gate / learned rescue — stub.

Two stages, deliberately separate:
1. UFD scoring itself is official-model inference: produce per-image UFD
   scores with the pinned official UFD code/weights via the same guard rails
   as official_adapter.py (approval flag, pinned commit, weights SHA-256),
   in .venv-ufd. This stub does not fetch or guess that CLI.
2. Gate/rescue (this file) is score-level and pure-stdlib: it consumes a CSV
   with one row per image/view:
     source_id,split,arm,label,view,ufd_score,wm_score,wm_reliability,rescue_score
   and fitted parameters from configs/ufd_gate_rescue.json.

IMPORTANT: the combination rule below is an INTERFACE PLACEHOLDER, not a
claim about the paper's exact gate/rescue formula (that code/params were not
in this package). It refuses to run until config sets
"semantics_confirmed_against_project_code": true and records the project
code SHA it was checked against; replace combine() with the project's exact
rule at that point and note the deviation. Parameters must be fitted on
fit/tune ONLY — fitting on calibrate/lockbox is refused (leakage).

Outputs per-source scores for: ufd_only, gate, rescue (three methods, same
sources) so matched-FPR comparison is paired. Any-view = max over views.
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (aggregate_per_source, check_no_placeholders, die, load_json_config,
                    write_scores)

REQUIRED = ["source_id", "split", "arm", "label", "view",
            "ufd_score", "wm_score", "wm_reliability", "rescue_score"]


def combine(row: dict, cfg: dict) -> dict:
    """PLACEHOLDER semantics — see module docstring. Confirm before any run."""
    ufd, wm = float(row["ufd_score"]), float(row["wm_score"])
    rel, rescue = float(row["wm_reliability"]), float(row["rescue_score"])
    gate = wm if rel >= float(cfg["gate_reliability_threshold"]) else ufd
    rescued = max(gate, rescue) if rel < float(cfg["gate_reliability_threshold"]) else gate
    return {"ufd_only": ufd, "gate": gate, "rescue": rescued}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", required=True)
    p.add_argument("--scores", required=True, help="per-image UFD/wm/rescue score CSV (schema above)")
    p.add_argument("--output-dir", required=True, help="dir for ufd_only/gate/rescue per-source CSVs")
    args = p.parse_args()

    cfg = load_json_config(args.config, "ufd_gate_rescue")
    check_no_placeholders(cfg, ["gate_reliability_threshold", "fitted_on_split",
                                "project_code_sha"], "ufd_gate_rescue")
    if cfg.get("semantics_confirmed_against_project_code") is not True:
        die("gate/rescue semantics not confirmed against project code. Check combine() "
            "against the project implementation, set "
            '"semantics_confirmed_against_project_code": true and project_code_sha in '
            "the config. Refusing to produce numbers from a placeholder rule.")
    if cfg["fitted_on_split"] not in {"fit", "tune"}:
        die(f"gate/rescue parameters fitted_on_split={cfg['fitted_on_split']!r}; "
            "must be 'fit' or 'tune'. Calibrate/lockbox fitting is leakage.")

    path = Path(args.scores).expanduser()
    if not path.is_file():
        die(f"score CSV not found: {path}. Produce UFD scores first (stage 1, docstring); "
            "nothing is auto-downloaded or auto-scored.")
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        die(f"score CSV is empty: {path}")
    missing = [c for c in REQUIRED if c not in rows[0]]
    if missing:
        die(f"score CSV missing column(s): {', '.join(missing)} (required: {', '.join(REQUIRED)})")

    out_dir = Path(args.output_dir).expanduser()
    for method in ("ufd_only", "gate", "rescue"):
        image_rows, any_view_rows = [], []
        for r in rows:
            score = combine(r, cfg)[method]
            image_rows.append({**r, "score": score})
            any_view_rows.append({**r, "view": "any", "score": score})
        per_source = (aggregate_per_source(any_view_rows, method, how="max")
                      + aggregate_per_source(image_rows, method, how="max"))
        write_scores(per_source, str(out_dir / f"{method}_per_source_scores.csv"), method)
    print("Next: scripts/compute_matched_fpr.py on each CSV (paired, same sources).")


if __name__ == "__main__":
    main()
