# Runbook — Q1 validation RUN2 (RunPod A40)

Fresh-lockbox rerun fixing every run1 defect (see
`results/ufd-trustmark-run1/DEBUG_ANALYSIS.md`). Script:
`gpu/scripts/run_q1_validation_run2.py` (self-contained, resumable).

**Budget:** pod balance ~US$4 at US$0.60/hr. Target **<90 min wall**
(~US$0.90, ≈ ৳112). Do not leave the pod idle; export, then stop it.
Downloads are size-capped in-script: ≤4 Defactify TEST shards × 450 MB
(expected ~340 MB each ≈ 1.4 GB) + UFD fc probe 4 KB + CLIP ViT-L/14
~0.89 GB only if the open_clip cache from run1 is not reused (the
`-quickgelu` config uses the same OpenAI weights file).

## What changed vs run1 (one line each)

| Run1 defect | Run2 fix |
|---|---|
| Any-view max of raw logits (lowres32 poisoned it, AUC 0.370) | Per-view primary endpoint; no any-view max anywhere |
| Gate/rescue score-scale mismatch (recall 0.126/0.362 artefacts) | All fusion in probability space; per-view Platt p_passive; centred rescue |
| Binary watermark signal (public decode string) | Soft pre-BCH 100-bit logits via `tm.decoder.decoder`, expected codeword via `tm.ecc.encode_text`; a_soft graded reliability |
| Ceiling/floor views only | Attack sweep for partial recovery: jpeg70/50/30/10, resize50/25, crop70/50, blur2, noise15, rotate10; identity/lowres32 = controls |
| QuickGELU mismatch + extra resize | `ViT-L-14-quickgelu` + OpenAI weights; official fc probe on unnormalised features |
| No attacker control | `real_attacker_marked` arm (wrong payload `ATTACK26` on real photos) + `present_union` baseline |
| Test split reused for diagnosis; cal/test reals 315/452 | Fresh Defactify **TEST** sources, fresh seed/payload; splits 25/15/25/35 → cal ≈600, test ≈840 reals |
| Continued despite visible tune collapse | Hard sanity gates abort before test evaluation (see below) |

Pre-registered primary views: `jpeg30, resize25, crop50, blur2, noise15,
rotate10`. Primary metric: mean primary-view marked recall at per-view
calibrated 5% FPR + mean marked AUC. `PREREGISTRATION.md` is written to the
output dir before any scoring.

## Cohort / rows

- 2,400 real + 320 AI × 5 generators = 4,000 sources (caption-group disjoint
  fit/tune/calibrate/test ≈ 25/15/25/35).
- Arms: real sources → `real`, `real_attacker_marked`; AI sources →
  `ai_unmarked`, `ai_marked`. 13 views.
- Scored rows: (2400×2 + 1600×2) × 13 = **104,000**.
- Licence: Defactify card states no clear licence; COCO terms for reals.
  Research use only, no image redistribution; preserve scores/hashes only.

## Pod setup (web terminal; SSH is blocked from the local VM)

```bash
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python3 --version
mkdir -p /workspace/prior-work-results/q1-run2
```

Get `run_q1_validation_run2.py` onto the pod (Jupyter upload to `/workspace/`,
or copy from the cloned repo `gpu/scripts/` if present). Then:

```bash
cd /workspace
python3 -m pip install "pyarrow==16.1.0" "Pillow>=10" "open_clip_torch>=2.24" "trustmark==0.7.0"
python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python3 run_q1_validation_run2.py --self-test
python3 run_q1_validation_run2.py --synthetic-test   # ~80 s CPU, optional but recommended
```

Notes: torch/torchvision come from the RunPod PyTorch image — do not
reinstall torch. `pyarrow` is pinned (newer needs NumPy ≥2; pod has 1.26).
TrustMark Q model files and CLIP weights are fetched on first use if not
already cached from run1.

Optional 5-minute pilot first (sanity only — **do not report as a result**;
uses the same fresh test sources, so treat its test split as burned if you
inspect it — prefer skipping the pilot and relying on sanity gates):

```bash
python3 run_q1_validation_run2.py --n-real 600 --n-ai-per-gen 80 --n-shards 2 \
  --out /workspace/prior-work-results/q1-run2-pilot
```

## Run

```bash
cd /workspace
nohup python3 run_q1_validation_run2.py \
  --out /workspace/prior-work-results/q1-run2 \
  > /workspace/prior-work-results/q1-run2/run.log 2>&1 &
tail -f /workspace/prior-work-results/q1-run2/run.log
```

Expected timeline (A40): shard discovery + downloads 5–15 min (less if
cached); manifest/decode ~2 min; TrustMark encode 4,000 images ~3–5 min;
soft-extraction validation <1 min; batched scoring 104k rows ~15–35 min
(PIL attack generation is the main CPU cost); fit/tune/calibrate/gates/test/
bootstrap ~5–10 min. **Total target 30–60 min, hard budget <90 min.**

The script prints scoring rate + ETA every ~1,280 rows and warns if ETA
>75 min before halfway. Rerunning the same command resumes from cached
downloads/manifest/raw scores (raw-score cache key = source/arm/view).

## Stop-and-report conditions (do not improvise past these)

- Any download exceeds its cap, or shard discovery finds no test shards
  (log prints what the HF API returned).
- `soft extraction validation failed` — batched `tm.decoder.decoder` output
  disagrees with public `tm.decode()` on marked identity samples. Means the
  installed trustmark version's internals differ; inspect
  `trustmark.__version__`/API on the pod before changing code.
- Any **sanity gate FAIL** (script aborts before test evaluation):
  identity UFD tune AUC < 0.55; gate/rescue tune TPR collapsed
  (< max(static−0.25, static/2)); calibration threshold above marked tune
  median; soft signal not separating; marked identity exact recovery ≤0.90.
  `--override-sanity` is for diagnosis only and is recorded in outputs —
  results from an overridden run are not lockbox results.
- CUDA unavailable, cohort quota shortfall (increase `--n-shards` to 6 or
  reduce `--n-real`), TrustMark/UFD load errors, QuickGELU warning reappears
  in the log (means wrong model name/config — stop).

## Export BEFORE stopping the pod

```bash
cd /workspace/prior-work-results
ls -lh q1-run2/
cat q1-run2/SUMMARY.md
tar -czf q1-run2-results.tgz \
  q1-run2/PREREGISTRATION.md q1-run2/manifest.csv q1-run2/scores_raw.csv \
  q1-run2/scores_by_method.csv q1-run2/results.json q1-run2/SUMMARY.md \
  q1-run2/run_record.json q1-run2/SHA256SUMS.txt q1-run2/run.log
sha256sum q1-run2-results.tgz
```

Download the tarball via Jupyter, verify its SHA-256 locally, then stop the
pod. `scores_raw.csv` includes the 100 soft bit logits per row, so fusion
variants can be reanalysed offline without re-scoring (any such reanalysis
of the test split is exploratory, not lockbox).

## Reading the results honestly

- Primary claim lives or dies on the bootstrap CIs for
  gate/rescue − static/confidence on primary views, plus attacker-arm FPR
  (gate vs present_union). A tie or negative result is a result — report it.
- Identity/lowres32 are ceiling/floor controls, not evidence.
- UFD is expected to remain weak on modern generators (run1 identity AUC
  0.597, Midjourney 0.501) even with QuickGELU fixed; per-generator recall
  is in `results.json`. A modern-detector arm is a separate follow-up.
- 1%-FPR thresholds are still coarse (cal ≈600 reals ⇒ ~6 allowed above
  threshold); photographic-safety certification needs the larger lockbox
  scoped in the Q1 plan, not this run alone.
