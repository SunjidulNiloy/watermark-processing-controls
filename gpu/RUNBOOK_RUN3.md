# Runbook — Q1 validation RUN3 (secondary arms, RunPod A40)

Script: `gpu/scripts/run_q1_validation_run3.py` (imports run2 script from the
same directory; both must be on the pod). Reuses run2 cohort/manifest/scores
from the pod volume (`/workspace/prior-work-results/q1-run2/`).

**Budget:** balance US$2.57 (≈ ৳318), A40 US$0.59–0.60/hr (≈ ৳73–74/hr).
Target <2.5 GPU-hours (≈ US$1.50, ৳185), leaving reserve. No top-up.
Stages are resumable and selectable; stop the pod between stages if needed.

**Lockbox:** secondary analysis on run2 test sources. Primary endpoint
unchanged. Thresholds calibrate-only; B-Free Platt fit on fit split,
rescue-B tuned on tune split. Report as secondary, never as fresh lockbox.

## Scope by reviewer value per GPU-hour (cuts stated)

| Priority | Arm | Est. GPU time | Why |
|---|---|---:|---|
| 1 | B-Free official inference (identity/jpeg30/crop50, all splits/arms, ~24k forwards) + B-Free-rescue fusion | 25–45 min | Modern strong detector AND exact Guillaro comparison in one arm |
| 2 | VAE regeneration (cal+test, ~4.8k images) | 5–10 min | WAVES-style Regen-VAE, cheap |
| 3 | PGD adaptive (300 marked + 300 real test, eps 8/255, 20 steps) | 10–20 min | White-box adaptive attack |
| 4 | Diffusion regeneration (200/arm × 4 arms × strengths 0.3/0.6, SD1.5 img2img 20 steps) | 20–40 min + ~4 GB download | WAVES-style Regen-Diff; cut first if time/balance tight |
| — | Setup/downloads/eval/export | 15–25 min | B-Free weights zip, VAE, SD1.5 |

Total estimate 1.5–2.5 h. If B-Free exceeds 60 min, cut diffusion stage
(`--stages bfree,regen_vae,pgd,evaluate`).

**Cut / blocked (do not claim):** FatFormer/AIDE/NPR (B-Free stronger and
more modern; budget), Tree-Ring generation+DDIM inversion (old pins,
per-image inversion cost), Stable Signature generation (needs SD decoder;
extractor-only false-positive check is low reviewer value), DeepFakeBuster
exact (no official code/weights), Wu AdvMark/conditional (reference-only /
no code, retraining), ImageDetectBench (repo/data incomplete), full WAVES
benchmark (26 attacks × 5k images × TPR@0.1%FPR), all retraining routes.

## Pod setup

```bash
cd /workspace
ls prior-work-results/q1-run2/   # manifest.csv, scores_raw.csv, downloads/
curl -fsSL -o run_q1_validation_run2.py https://raw.githubusercontent.com/SunjidulNiloy/watermark-processing-controls/main/gpu/scripts/run_q1_validation_run2.py
curl -fsSL -o run_q1_validation_run3.py https://raw.githubusercontent.com/SunjidulNiloy/watermark-processing-controls/main/gpu/scripts/run_q1_validation_run3.py
python3 -m pip install "pyarrow==16.1.0" "Pillow>=10" "open_clip_torch>=2.24" "trustmark==0.7.0" diffusers transformers accelerate pyyaml pandas tqdm
python3 run_q1_validation_run3.py --self-test
python3 run_q1_validation_run3.py --synthetic-test
```

Notes: torch/torchvision from the RunPod image; do not reinstall torch.
B-Free clone is pinned to commit c6a9f898 and weights MD5-verified in-script.
Batched B-Free inference is a documented deviation from official batch-1
code (same model/transform; script hard-checks batched==single logit).
Diffusion uses runwayml/stable-diffusion-v1-5 (public) instead of SD2.1 —
documented deviation; guidance_scale=1.0, empty prompt, seeded.

## Run (stage by stage recommended)

```bash
cd /workspace
mkdir -p prior-work-results/q1-run3
nohup python3 run_q1_validation_run3.py --stages bfree,regen_vae,pgd,evaluate \
  > prior-work-results/q1-run3/run.log 2>&1 &
echo PID $!; sleep 120; tail -40 prior-work-results/q1-run3/run.log
# then, if time/balance allow:
nohup python3 run_q1_validation_run3.py --stages regen_diff,evaluate \
  >> prior-work-results/q1-run3/run.log 2>&1 &
```

Stop conditions: any FATAL; B-Free MD5 mismatch; batched!=single check;
ETA pushing total past 2.5 h (cut diffusion); balance below US$0.60
(≈ ৳74) before starting a new stage.

## Export

```bash
cd /workspace/prior-work-results
tar -czf q1-run3-results.tgz q1-run3/bfree_scores.csv q1-run3/regen_vae_scores.csv \
  q1-run3/regen_diff_scores.csv q1-run3/pgd_scores.csv q1-run3/results.json \
  q1-run3/SUMMARY.md q1-run3/PREREGISTRATION_RUN3.md q1-run3/run.log
sha256sum q1-run3-results.tgz; ls -lh q1-run3-results.tgz
```

Download via Jupyter, verify sha256 locally, push small files to
SunjidulNiloy/watermark-processing-controls main `results/q1-run3/`
(no branch), update paper tables/limitations, then **stop the pod**
(Stop, not Terminate).
