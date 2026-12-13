# RunPod GPU validation package (A40; scripts never rent/create accounts)

Goal: head-to-head validation of reliability-gated fusion/rescue vs prior work
at matched operating points. Design/stub package: every script fails clearly
(exit 2, `BLOCKED: ...`) until data, weights, pinned commits, and explicit
approval flags are supplied. No third-party code was run to build this package.

## Recommended pod (rent manually, outside these scripts)
- 1x **A40 48GB** (Ampere sm_86; old torch 1.12/1.13 cu11x wheels support it),
  >=16 vCPU, >=32GB RAM, >=150GB volume. PyTorch CUDA image, Python 3.11
  (3.10 also fine for old-pin venvs). Record GPU/driver/CUDA/package versions,
  git SHAs, seeds, hashes in the run record. Stop the pod after exporting results.
- Repo verified 2026-12-13: local main = remote main = 914b03190c36b425099b28279d766aa529b54b37.

## File map
| Path | Purpose |
|---|---|
| `scripts/preflight.py` | Read-only pod/manifest/config check; run first |
| `scripts/fetch_artifacts.py` | ONE explicit download: `--allow-download --i-approve-this-download --sha256 --max-bytes`, https + host allowlist, hash mismatch deletes file |
| `scripts/setup_venvs.sh` | Per-method venvs; dry-run default, `--execute --approve-install` on pod only |
| `scripts/run_ufd_gate_rescue.py` | UFD-only / gate / rescue per-source scores from precomputed score CSV |
| `scripts/run_bfree_official.py` | B-Free official inference wrapper (guard-railed) |
| `scripts/run_stable_signature_extractor.py` | Stable Signature extractor-only wrapper |
| `scripts/run_tree_ring.py` | Tree-Ring `--mode generate\|detect` wrapper |
| `scripts/run_waves_attacks.py` | WAVES `--family distortions\|regeneration\|adversarial` wrapper |
| `scripts/compute_matched_fpr.py` | Matched-FPR metrics + paired cluster-bootstrap CIs (stdlib) |
| `scripts/common.py`, `scripts/official_adapter.py` | Guards, hashing, manifest/schema validation, metrics |
| `configs/validation.yaml` + `configs/*.json` | Protocol + per-method configs (placeholders are null on purpose) |
| `requirements/` | Per-venv requirements + `README-venvs.md` (never one shared env) |
| `results/` | Run outputs (per-source CSVs, summary.json, pip freezes, environment) |

## Safety contract (all scripts)
- No renting, account creation, terms acceptance, gated/paid downloads, or
  token reading. Downloads only via `fetch_artifacts.py` with both approval
  flags, expected SHA-256, and a size cap.
- Third-party code runs only with `--approve-third-party-code`, a clean repo
  at the pinned commit in config, weights SHA-256 matching config, and a
  `command_template` filled from that pinned repo's README (argv list, no
  shell). Stubs never guess official CLIs/entrypoints. Dry-run is default;
  `--execute` runs. Existing outputs are never overwritten.
- Licences (audit/official-availability.md): B-Free nonprofit/informational;
  Stable Signature CC-BY-NC; Tree-Ring MIT code + checkpoint terms; WAVES
  README-MIT/no licence file + vendored terms. Do not redistribute weights/data.
  Do not download: B-Free 360k training set, SD checkpoints, or benchmark
  data without separate explicit approval.

## Schemas
Input manifest CSV (one row per image/view), source-disjoint splits enforced:
`source_id,image_id,image_path,split,arm,label,view`
(split in fit/tune/calibrate/lockbox; arm in real, ai_unmarked, ai_marked,
real_opposite_message, real_attacker_marked; label 0=real, 1=AI)

Per-source score CSV (one row per source/arm/view, higher = more AI-like):
`source_id,split,arm,label,view,method,score,n_images`
Primary endpoint `view=any` (max over views); per-view rows are secondary.

## Run order on the pod
1. `python3 scripts/preflight.py --manifest <manifest.csv>` — fix warnings first.
2. Manually clone each official repo; review README/licence; pin commit +
   weights SHA-256 + `command_template` in `configs/<method>.json`.
3. `scripts/setup_venvs.sh --execute --approve-install` (diff requirements
   against pinned official requirements first; freezes land in `results/`).
4. Fetch weights one at a time via `fetch_artifacts.py` (hash + size cap).
5. Priority jobs, each dry-run then `--execute`, pilot N first:
   1. **UFD + gate/rescue** (most important): official UFD scores, then
      `run_ufd_gate_rescue.py`. Gate/rescue `combine()` is a placeholder
      interface — confirm semantics vs project code + fitted-on-fit/tune
      params in config before any number is produced.
   2. **B-Free official inference** on common cohort, marked/unmarked arms.
   3. **Stable Signature extractor** on existing images (+ FP bit agreement).
   4. **WAVES distortions**, then regeneration/adversarial pilots on locked
      subset; attacked images get a new manifest (`view=waves_<attack>_<strength>`)
      and are re-scored by each detector stub.
   5. **Tree-Ring** generate + DDIM-inversion detect on locked subset
      (pilot-time inversion; SD checkpoint ~5.2GB+ needs licence approval).
6. `python3 scripts/compute_matched_fpr.py --scores <a.csv> <b.csv> --output results/summary.json`

## Common protocol
- Source-level fit/tune/calibrate/lockbox splits; per-source random payloads;
  opposite-message and attacker-marked photo arms.
- Thresholds set per method ONLY on calibrate-split real sources; primary
  any-view FPR targets 5% and 1% (0.1% only with ~50k real sources — the
  metrics script warns below that and reports achieved discrete FPR).
- Metrics: AUC, TPR@FPR<=5%/1% per AI arm, FPR per real arm, marked vs
  unmarked recall, coverage/selective accuracy, runtime.
- Paired source-cluster bootstrap CIs (2000 resamples, seed 20261213);
  practical-margin verdicts; never pool draft/Phase 6/new cohort.
- Labelling per `../PROTOCOL.md`: "official model inference" only when
  official code+weights produced the scores; WAVES families labelled by
  family/subset, not "WAVES benchmark", unless the full protocol ran.
- Save per-source scores, configs, seeds, hashes, environment, raw logs.
