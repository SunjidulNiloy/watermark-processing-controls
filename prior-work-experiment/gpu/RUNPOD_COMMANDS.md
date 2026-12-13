# RunPod web-terminal commands — priority order

Pod: A40 48GB, US$0.60/hr, balance ~US$4.98 (~8h). Flag/stop before any single run expected >2 GPU-hours.
SSH from local VM blocked; use web terminal/Jupyter. Do not paste secrets. Export results before stopping pod.

## 0. Setup + provenance (5-10 min)
```bash
cd /workspace
nvidia-smi
python -V
git clone https://github.com/researchainew-boop/watermark-processing-controls.git
cd watermark-processing-controls
git rev-parse HEAD  # expected 914b03190c36b425099b28279d766aa529b54b37
mkdir -p /workspace/prior-work-results
python - <<'PY'
import torch, json, platform
print(json.dumps({'torch':torch.__version__,'cuda':torch.cuda.is_available(),'gpu':torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,'python':platform.python_version()},indent=2))
PY
```

## 1. Highest value: strong detector + gate/rescue (UFD/B-Free)
Prerequisite: common cohort images + per-source manifest must be uploaded/cloned; repo alone has no images/scores.
- Run official detector inference first on locked subset (500 real + 500 AI unmarked + marked copies), batch>=32.
- Save per-source scores; then fit gate/rescue only on fit/tune/calibrate splits, evaluate lockbox once.
- Expected: inference <1 GPU-hour for 2-4k images; flag if dataset/model download >10GB or runtime estimate >2h.
- Third-party code/weights: only run after user approval recorded; verify hashes/licences.

## 2. Stable Signature extractor (30-60 min)
- Download official extractor only (size-check first), run on real/unmarked/marked arms.
- Report bit agreement, exact recovery, photo false recovery. Generation/finetuning separate >2h flag.

## 3. WAVES attacks subset (1-2h max initially)
- Distortions CPU/GPU cheap; regeneration/adversarial on locked 200-source subset first.
- Stop/flag before expanding beyond 2 GPU-hours.

## 4. Tree-Ring pilot (flag >2h likely at scale)
- 50-100 images generation + DDIM inversion pilot; benchmark sec/image, extrapolate before full run.

## Export
```bash
cd /workspace && tar -czf prior-work-results.tgz prior-work-results && ls -lh prior-work-results.tgz && sha256sum prior-work-results.tgz
```
Download archive via Jupyter/web terminal, verify hash locally, then stop pod.
