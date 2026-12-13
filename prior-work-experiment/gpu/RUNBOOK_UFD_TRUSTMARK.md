# Runbook — UFD + TrustMark strong-detector validation (RunPod A40)

Fresh rebuild on a public cohort. Original experiment data was deleted;
this run's numbers replace the draft headline numbers. Budget: <2 GPU-hours,
~1.6 GB downloads. Pod balance ~US$4.98 at US$0.60/hr — do not leave idle.

## Cohort choice (why not CIFAKE)
Primary: **Defactify / MS-COCOAI validation split** (HF
`wx0111/Defactify_Image_Dataset`, pinned revision in script): MS-COCO real +
caption-aligned SD2.1/SDXL/SD3/DALL-E 3/Midjourney v6 at native resolution,
centre-cropped to 256×256. Only 2 validation parquet shards (~679 MB).
Preferred over CIFAKE (32×32 upscaled) because TrustMark and UFD behave
differently on upscaled thumbnails; CIFAKE remains an analogue cohort only.
Licence: dataset card states no clear licence (queries to authors); COCO
terms apply to real images. Research use, no image redistribution; confirm
licence before releasing derived data. Preserve scores/manifest/hashes only.

Sample: 1,500 real (all validation real) + 300 AI × 5 generators = 3,000 sources.
Splits: caption-group disjoint fit/tune/calibrate/test ≈ 30/20/20/30.
Arms: real, ai_unmarked, ai_marked (TrustMark Q, BCH_5, payload `Q1WM2026`).
Views: identity, jpeg50, crop80, lowres32. Any-view max = primary endpoint.

## Web-terminal commands (paste block by block)
SSH is blocked from the local VM; use the RunPod web terminal / Jupyter.

```bash
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python3 --version
mkdir -p /workspace/prior-work-results/ufd-trustmark
```

Get the script onto the pod (choose ONE):
- Paste/upload `run_ufd_trustmark_validation.py` via Jupyter file upload to
  `/workspace/`, or
- clone the repo once GitHub collaborator access lands and copy from
  `gpu/scripts/`.

```bash
cd /workspace
python3 -m pip install --upgrade pip
python3 -m pip install "pyarrow==16.1.0"  # newer pyarrow needs NumPy>=2; pod image has 1.26 "Pillow>=10" "open_clip_torch>=2.24" "trustmark==0.7.0"
python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python3 run_ufd_trustmark_validation.py --self-test
```

Notes: torch/torchvision come from the RunPod PyTorch image — do not
reinstall torch. `trustmark` fetches its Q model files on first use;
`open_clip` downloads OpenAI CLIP ViT-L/14 (~890 MB) on first use. The script
itself downloads Defactify validation shards + official UFD `fc_weights.pth`
(pinned commit, size-checked) and prints every size + SHA-256.

## Run
```bash
cd /workspace
nohup python3 run_ufd_trustmark_validation.py \
  --out /workspace/prior-work-results/ufd-trustmark \
  > /workspace/prior-work-results/ufd-trustmark/run.log 2>&1 &
tail -f /workspace/prior-work-results/ufd-trustmark/run.log
```
Expected: downloads 5–15 min; TrustMark encode 1,500 images; scoring
18,000 source/arm/view rows ~20–50 min; evaluation/bootstrap ~2 min.
**Stop and report** if: any download exceeds its cap, scoring ETA >90 min,
CUDA unavailable, quota shortfall, or TrustMark/UFD load errors. Rerunning
the same command resumes from cached downloads/manifest/raw scores.

Optional smaller pilot first (10 min, sanity only — do not report as result):
```bash
python3 run_ufd_trustmark_validation.py --n-real 1000 --n-ai-per-gen 200 \
  --out /workspace/prior-work-results/ufd-trustmark-pilot
```

## Export BEFORE stopping the pod
```bash
cd /workspace/prior-work-results
ls -lh ufd-trustmark/
cat ufd-trustmark/SUMMARY.md
tar -czf ufd-trustmark-results.tgz \
  ufd-trustmark/manifest.csv ufd-trustmark/scores_raw.csv \
  ufd-trustmark/scores_by_method.csv ufd-trustmark/results.json \
  ufd-trustmark/SUMMARY.md ufd-trustmark/run_record.json \
  ufd-trustmark/SHA256SUMS.txt ufd-trustmark/run.log
sha256sum ufd-trustmark-results.tgz
```
Download `ufd-trustmark-results.tgz` via Jupyter, verify SHA-256 locally,
archive it with the paper files, THEN stop the pod. Do not export dataset
images or model weights.

## What the results can / cannot claim
- Can: strong-detector (UFD) gate v2 / rescue vs static fusion, tuned
  confidence union, complete-message union on this cohort, matched
  calibrated FPR, marked vs unmarked, per-generator, per-view, bootstrap CIs.
- Cannot: replication of deleted draft numbers; original psi-gamma gate
  (missing — gate v2 is a labelled replacement); Q1 acceptance guarantee;
  photographic safety certification beyond this cohort's real sample
  (calibrate ≈400 real, test ≈600 real — 1% FPR estimates are coarse).
- Phase B cohort (next, if results warrant): larger real-photo lockbox
  (≥1,000/collection), second real collection (e.g. Open Images), GenImage
  generators under its CC BY-NC-SA terms, WAVES regeneration/adversarial
  attacks, attacker-marked real arm, raw TrustMark decoder-logit features.
