"""Shared guard-railed runner for OFFICIAL third-party inference code.

Used by the B-Free / Stable Signature / Tree-Ring / WAVES stubs. It never
guesses an official CLI: the exact command template must be filled into the
method's JSON config from the pinned repo's README (reviewed on the pod),
e.g. ["python", "code/infer.py", "--manifest", "{manifest}", ...].
Placeholders: {repo} {manifest} {weights} {output} {device} {seed}.

Refuses to run unless ALL hold:
  --approve-third-party-code given (user approval to execute that code/weights)
  manifest valid (source-disjoint splits), images present if required
  official repo dir present, clean, at the pinned commit SHA from config
  weights file present and SHA-256 matches config (when the method has weights)
  command_template filled in config (no TODO/null)
  output path does not already exist
Dry-run is the default: without --execute it only prints the resolved plan.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (check_no_placeholders, die, environment_record, load_json_config,
                    read_manifest, require_approval, require_dir, require_file,
                    verify_git_head, write_run_record)


def add_common_args(parser: argparse.ArgumentParser, *, weights: bool = True) -> None:
    parser.add_argument("--config", required=True, help="method JSON config (see ../configs/)")
    parser.add_argument("--manifest", required=True, help="input manifest CSV (see README schema)")
    parser.add_argument("--official-repo-dir", required=True,
                        help="manually cloned official repo, checked out at the pinned commit")
    if weights:
        parser.add_argument("--weights", required=True, help="official weights file (never auto-downloaded)")
    parser.add_argument("--output", required=True, help="per-source score CSV to write (must not exist)")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--approve-third-party-code", action="store_true",
                        help="explicit user approval to execute this third-party code/weights")
    parser.add_argument("--execute", action="store_true",
                        help="actually run; without it, print the resolved plan only (dry-run)")


def run_official(method: str, args: argparse.Namespace, *, weights: bool = True,
                 require_images: bool = True, extra_placeholders: dict | None = None) -> None:
    cfg = load_json_config(args.config, method)
    required = ["pinned_commit_sha", "command_template", "expected_output_columns"]
    if weights:
        required.append("weights_sha256")
    check_no_placeholders(cfg, required, method)
    require_approval(args.approve_third_party_code, "--approve-third-party-code",
                     f"running official {method} code/weights")
    rows = read_manifest(args.manifest, require_images_exist=require_images)
    repo = require_dir(args.official_repo_dir, f"official {method} repo")
    head = verify_git_head(repo, cfg["pinned_commit_sha"], method)
    weights_path = None
    if weights:
        weights_path = require_file(args.weights, f"{method} weights", cfg["weights_sha256"])
    out = Path(args.output).expanduser()
    if out.exists():
        die(f"output already exists, refusing to overwrite: {out}")
    template = cfg["command_template"]
    if not isinstance(template, list) or not template or not all(isinstance(x, str) for x in template):
        die(f"{method} config command_template must be a non-empty list of strings (argv, no shell)")
    values = {"repo": str(repo), "manifest": str(Path(args.manifest).expanduser()),
              "weights": str(weights_path) if weights_path else "",
              "output": str(out), "device": args.device,
              "seed": str(cfg.get("seed", 20261213))}
    if extra_placeholders:
        values.update(extra_placeholders)
    try:
        argv = [part.format(**values) for part in template]
    except (KeyError, IndexError) as exc:
        die(f"{method} command_template has unknown placeholder {exc}; "
            f"allowed: {', '.join(sorted(values))}")
    print(f"[{method}] manifest rows={len(rows)} repo HEAD={head}")
    print(f"[{method}] licence/terms note from config: {cfg.get('licence_note', 'MISSING - fill in config')}")
    print(f"[{method}] resolved argv (no shell): {argv}")
    if not args.execute:
        print(f"[{method}] DRY-RUN only. Re-run with --execute on the pod to run it.")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    write_run_record(str(out.parent), environment_record(
        {"method": method, "repo_head": head, "argv": argv, "config": cfg}))
    # argv list, shell=False: config cannot smuggle shell commands.
    result = subprocess.run(argv, cwd=str(repo), check=False)
    if result.returncode != 0:
        die(f"official {method} command exited {result.returncode}; see its output above. "
            "Do not patch official code silently - record any deviation in the run record.")
    if not out.is_file():
        die(f"official {method} command succeeded but wrote no {out}. "
            "Check command_template/output adapter against the pinned README.")
    print(f"[{method}] done -> {out}. Next: validate schema + matched-FPR metrics "
          "(scripts/compute_matched_fpr.py). Report as 'official model inference' only "
          "if official code+weights produced these scores (see ../PROTOCOL.md).")
