# Code rewrite changelog — Q1 reproducibility package (13 Dec 2026)

Tree mirrors repo paths; parent pushes to SunjidulNiloy fork `main`
(no branches). Nothing here invents results: the package reproduces the
fresh-rebuild protocol; numbers exist only after a preserved run.

## Audit summary
- Original repo (`watermark-processing-controls`): anonymous snapshot,
  `src/aiwstudy/` phases 3–6 code, aggregate evidence, no images/scores/
  checkpoints. Historical protocols; numbers must not pool with rebuild.
- New code: single 938-line `gpu/scripts/run_ufd_trustmark_validation.py`
  (verified logic, self-test, running on pod) — correct but monolithic,
  constants inline, no package/tests/config/schema docs.
- Rewrite: same logic split into `src/aiwstudy/q1/` modules with pinned
  config, CLI, synthetic tests, schema/licence docs. Behaviour preserved:
  cohort, splits, arms/views, gate v2, rescue, baselines, tuning objective,
  calibration, lockbox metrics, bootstrap, output files and caching.

## Files (new = rewritten structure; logic reused from the 938-line script)
| File | Status |
|---|---|
| `README.md` | Rewritten (replaces anonymous-snapshot README; history noted) |
| `pyproject.toml` | Rewritten: pure-python core, `gpu`/`dev` extras, `aiw-q1` CLI |
| `configs/q1_validation.json` | New: default run config |
| `requirements/q1-gpu.txt` | New: pinned pod env (pyarrow==16.1.0 pin documented) |
| `requirements/q1-dev.txt` | New: pytest pin for CPU tests |
| `src/aiwstudy/q1/__init__.py` | New |
| `src/aiwstudy/q1/config.py` | New: Q1Config, pinned revisions/quotas/grids, licence notes |
| `src/aiwstudy/q1/io_utils.py` | Extracted: log/die/sha256/capped download |
| `src/aiwstudy/q1/metrics.py` | Extracted: AUC/TPR@FPR/threshold/Wilson/bootstrap |
| `src/aiwstudy/q1/models.py` | Extracted: gate v2, agreement, logistic, decoder features, MethodScorer |
| `src/aiwstudy/q1/edits.py` | Extracted: matched views |
| `src/aiwstudy/q1/data.py` | Extracted: caption groups, splits, manifest, image loading |
| `src/aiwstudy/q1/scoring.py` | Extracted: TrustMark encode/decode + UFD scoring, resume cache |
| `src/aiwstudy/q1/evaluate.py` | Extracted/refactored: fit/tune/calibrate/lockbox, summary |
| `src/aiwstudy/q1/cli.py` | New: `run` / `evaluate` / `self-test` subcommands |
| `scripts/run_q1_validation.py` | New: entry point without installation |
| `prior-work-experiment/gpu/scripts/run_ufd_trustmark_validation.py` | Replaced by backwards-compatible shim (old flags work) |
| `tests/test_q1_metrics.py` | New: synthetic metric tests |
| `tests/test_q1_models.py` | New: gate/agreement/logistic/baseline tests |
| `tests/test_q1_data.py` | New: caption-group/split/work-list/config tests |
| `tests/test_q1_evaluate.py` | New: synthetic end-to-end evaluate() test |
| `docs/results-schema.md` | New: output schemas |
| `docs/licence-provenance.md` | New: licences, pins, deleted-data note |
| `CHANGELOG_CODE_REWRITE.md` | This file |

Migration: old script path/flags still work via shim; new canonical entry
is `aiw-q1` / `scripts/run_q1_validation.py`. Output filenames/schemas
unchanged, so in-flight pod results remain compatible. `run_record.json`
now embeds the full config instead of selected fields (superset).

## Verification (local, CPU, no downloads)
- `python3 -m compileall src scripts tests prior-work-experiment` — OK.
- `scripts/run_q1_validation.py self-test` — SELF-TEST OK.
- Shim `--self-test` in simulated repo layout — OK.
- 14/14 synthetic tests pass (run via import runner; pytest not installed
  in this VM — `pip install -e ".[dev]"` then `pytest tests/test_q1_*.py`).
- GPU scoring path not re-run locally (no CUDA); logic extracted verbatim
  from the script already running on the A40.

## Remaining gaps
- Await preserved GPU run results; then commit results + hashes to repo.
- Defactify licence unconfirmed — confirm before releasing derived data;
  consider a clearly-licensed Phase B cohort (larger photo lockbox,
  second real collection, GenImage terms, WAVES attacks).
- TrustMark public API exposes no raw decoder logits; agreement is
  payload-level. Calibration/test real n (~315/~452) makes 1% FPR coarse;
  not a photographic-safety certification.
- No licence chosen for this code; author/affiliation/ORCID and co-author
  sign-off (incl. B-Free removal) still needed before submission.
- Historical phase code/tests in repo root untouched; decide archive vs
  keep before Q1 submission to avoid reviewer confusion.
