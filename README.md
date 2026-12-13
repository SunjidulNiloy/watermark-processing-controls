# Reliability-gated watermark fusion — Q1 validation rebuild

Strong-detector validation of reliability-gated watermark fusion and a
learned rescue branch, rebuilt from scratch on a public cohort.

> **Fresh rebuild, not a replication.** The original experiment
> images/scores were deleted (confirmed 13 Dec 2026; co-authors hold no
> copy), so draft headline numbers are untraceable and must be replaced by
> this frozen-lockbox run's results. The original psi-gamma gate closed
> form is missing; **gate v2** (explicit closed form in
> `src/aiwstudy/q1/models.py`) is a labelled replacement. No result in
> this repository should be quoted until a run's `results.json` /
> `SUMMARY.md` exists and is preserved with its hashes.

## Method in one paragraph

A frozen UniversalFakeDetect probe (official `fc_weights.pth` on CLIP
ViT-L/14 features) scores every image; TrustMark Q (BCH_5) embeds a fixed
payload in the marked arm. Static fusion, a reliability gate (gate v2), a
bounded learned rescue, tuned confidence union and complete-message union
combine detector and decoder evidence. Matched edit views (identity,
JPEG-50, centre-crop, low-resolution round trip) are applied identically
to real, unmarked-AI and marked-AI arms. Fitting, tuning, calibration and
lockbox testing use caption-group-disjoint splits; thresholds come only
from calibration photographs.

## Layout

```
src/aiwstudy/q1/
  config.py    pinned protocol, artefacts, quotas, tuning grids
  data.py      cohort manifest, caption-group splits, image loading
  edits.py     matched edit views
  scoring.py   UFD logit + TrustMark decode (GPU, cached/resumable)
  models.py    gate v2, rescue, baselines, logistic fitter
  metrics.py   AUC, TPR@FPR, thresholds, Wilson CI, paired bootstrap
  evaluate.py  fit/tune/calibrate/lockbox evaluation + summary
  cli.py       aiw-q1 run | evaluate | self-test
scripts/run_q1_validation.py          entry point without installation
configs/q1_validation.json            default run configuration
requirements/q1-gpu.txt, q1-dev.txt  pinned environments
tests/test_q1_*.py                   synthetic tests (no downloads)
docs/results-schema.md               output file schemas
docs/licence-provenance.md           licences, pins, deleted-data note
prior-work-experiment/               audits, analogues, runbooks (history)
```

Historical phases of the earlier study remain under `docs/`, `evidence/`
and `scripts/` of the original snapshot; they are separate protocols and
their numbers must never be pooled with this rebuild.

## Reproduce

CPU checks (no downloads, no torch):

```bash
PYTHONPATH=src python3 scripts/run_q1_validation.py self-test
python3 -m pytest tests/test_q1_*.py   # or: pip install -e ".[dev]"
```

GPU run (RunPod A40 or equivalent; ~1.6 GB downloads, <2 GPU-hours):

```bash
python3 -m pip install -r requirements/q1-gpu.txt   # torch from pod image
PYTHONPATH=src python3 scripts/run_q1_validation.py run \
  --config configs/q1_validation.json \
  --out /workspace/prior-work-results/ufd-trustmark
```

Downloads are size-capped and SHA-256 hashed; raw scoring is cached in
`scores_raw.csv` and resumes row-wise. Re-evaluate from cached scores on
CPU without re-scoring:

```bash
PYTHONPATH=src python3 scripts/run_q1_validation.py evaluate \
  --raw /workspace/prior-work-results/ufd-trustmark/scores_raw.csv \
  --manifest /workspace/prior-work-results/ufd-trustmark/manifest.csv \
  --out /workspace/prior-work-results/ufd-trustmark
```

Export the output folder (manifest, scores, results, summary, run record,
hashes) before stopping the pod. Never export dataset images or weights.
See `docs/results-schema.md` for file formats and
`docs/licence-provenance.md` before any public release.

## Protocol guarantees

- Caption-aligned real/AI images never cross splits.
- Gate/bound tuning uses the tune split only; thresholds use calibration
  photographs only; the test split is a lockbox scored once.
- Primary endpoint: any-view source-level score at matched calibrated
  false-positive rates, with Wilson CIs and paired source bootstrap.
- Every artefact is pinned by revision/commit and hashed at download;
  the full config is copied into `run_record.json`.
