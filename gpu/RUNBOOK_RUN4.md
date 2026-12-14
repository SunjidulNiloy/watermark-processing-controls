# Runbook — Q1 validation RUN4 (clean replication + exact prior-work arms)

Script: `gpu/scripts/run_q1_validation_run4.py` (imports run2 script from
the same directory; both must be on the pod).

## Budget reality

Balance **US$0.56**, A40 ~US$0.60/hr → **0.93 GPU-hours**. Run4 does not
fit. Estimates (`--estimate-only`, anchors: run2/run3 actuals + official
protocol costs):

| Priority | Stage | GPU-h | Cost US$ |
|---|---|---:|---:|
| 1 | replication (fresh lockbox, corrected gates, no override) | 0.8–1.4 | 0.48–0.84 |
| 2 | stablesig (250 pairs, official decoder+extractor) | 0.6–1.1 | 0.36–0.66 |
| 3 | treering (250 pairs, 3 attacks, DDIM inversion) | 1.2–3.0 | 0.72–1.80 |
| 4 | waves (families on TrustMark arms, 500/arm) | 0.6–1.5 | 0.36–0.90 |
| 5 | evaluate+export | 0.1–0.3 | 0.06–0.18 |
| | **Total** | **3.3–7.3** | **1.98–4.38** |

**Top-up needed: US$1.42–3.82 beyond balance**; recommend topping to
~US$5 total credit (high estimate + crash/download reserve). Replication
alone is borderline on current balance (0.8–1.4 h vs 0.93 h available) —
do not start it without top-up or explicit acceptance it may die
mid-scoring (resumable, but pod stops when balance hits zero).
Stages are selectable/resumable; stop the pod between stages.

## Feasibility table (exactness, evidence rechecked 14 Dec 2026)

| Gap | Verdict | Evidence / licence |
|---|---|---|
| Clean replication | **Exact protocol, fresh lockbox** | Shards 4–7 (run2 used 0–3), seed 20261216, payload Q1WM2028/ATTACK27, run2-manifest exclusion check, corrected gates v2, no override flag exists |
| Tree-Ring | **Official algorithm pilot** | github.com/YuxinWenRick/tree-ring-watermark @3015283, MIT; channel 3, ring, r=10, 50-step gen CFG 7.5, 50-step empty-prompt DDIM inversion. Paper SD2; SD2.1-base upstream withdrawn/gated → default public SD1.5 is a labelled deviation, or pass `--sd-model <SD2.1-base mirror/cache>` and record revision+hashes. Old pins (torch1.13/diffusers0.11.1) → modern-diffusers reimplementation, key imported from cloned official repo or stage dies |
| Stable Signature | **Official decoder+extractor pilot** | github.com/facebookresearch/stable_signature, CC-BY-NC; extractor dec_48b_whit.torchscript.pt + sd2_decoder.pth from dl.fbaipublicfiles.com; key from official README example, smoke-gated (gap ≥0.2 or abort). Paper headline model was internal; this validates released SD2 instantiation. SD1.5 base = labelled deviation |
| DeepFakeBuster | **Blocked exact** | No official code/weights (paper data-availability + search); Kaggle face data account-gated, different domain. CIFAKE analogue already reported; never label analogue as DeepFakeBuster |
| Wu AdvMark / conditional | **Blocked exact** | AdvMark repo reference-only (intermediate code not saved), retraining pipeline; conditional watermarking no code, paywalled paper. Interference analogue already reported |
| ImageDetectBench | **Blocked benchmark** | Official repo: no data, no licence, no run instructions; 88k images incl. paid DALL·E 3 regeneration. Cite-only |
| Full WAVES | **Blocked at protocol scale; families subset run** | ~5.85M attacked images (3 watermarks × 3 datasets × 5,000 × 26 attacks × ~5 strengths), TPR@0.1%FPR; est. 100–1,000+ GPU-h. Run4: 18 attack conditions (distortion singles/composites, VAE regen+rinsing, diffusion regen s0.3/0.6, adversarial embedding grey-VAE + black-ResNet) on 500/arm TrustMark test arms; AUC + TPR@1%/5%. Registry in script lists every not-run item (surrogate, strength sweeps, identification, 0.1% protocol) |
| Guillaro training | Retraining infeasible | 360k images ViT; official inference exact in run3 |

## Corrected sanity gates (why run4 can pass cleanly)

Run2's failing gate (calibrate threshold ≤ marked tune median, all
primary views) is unsatisfiable in partial-recovery views (crop50/
rotate10 marked recall ~0.09–0.18 ⇒ threshold at 82–91st percentile).
Run4 replaces it, pre-registered before scoring, with boundedness
(all scores/thresholds in [0,1] — run1 thresholds were 5.19/14.18) +
direction (mean marked > mean real, primary views). Collapse floor,
UFD AUC, soft separation, exact-recovery gates unchanged. **No
override**: failure writes SANITY_GATE_FAILURE.json and aborts before
test evaluation; test stays untouched/reusable after a pipeline fix
derived from fit/tune/calibrate only.

## Pod setup

```bash
cd /workspace
curl -fsSL -o run_q1_validation_run2.py https://raw.githubusercontent.com/SunjidulNiloy/watermark-processing-controls/main/gpu/scripts/run_q1_validation_run2.py
curl -fsSL -o run_q1_validation_run4.py https://raw.githubusercontent.com/SunjidulNiloy/watermark-processing-controls/main/gpu/scripts/run_q1_validation_run4.py
python3 -m pip install "pyarrow==16.1.0" "Pillow>=10" "open_clip_torch>=2.24" "trustmark==0.7.0" diffusers transformers accelerate pandas tqdm
python3 run_q1_validation_run4.py --self-test
python3 run_q1_validation_run4.py --synthetic-test
python3 run_q1_validation_run4.py --estimate-only
ls prior-work-results/q1-run2/manifest.csv   # exclusion set; if absent, shard-offset only (logged deviation)
```

Notes: git clones go to /tmp (volume forbids git chmod, run3 lesson).
Check for cached SD2/SD2.1-base on the volume before accepting SD1.5
deviation. Do not reinstall torch.

## Run (stage by stage; stop pod between stages if needed)

```bash
cd /workspace
mkdir -p prior-work-results/q1-run4
# 1 replication (highest reviewer value)
nohup python3 run_q1_validation_run4.py --stages replication,evaluate \
  --out /workspace/prior-work-results/q1-run4 \
  --run2-dir /workspace/prior-work-results/q1-run2 \
  > prior-work-results/q1-run4/run-replication.log 2>&1 &
# 2 stablesig smoke is inside the stage (20-pair gate before full extract)
nohup python3 run_q1_validation_run4.py --stages stablesig,evaluate \
  --out /workspace/prior-work-results/q1-run4 \
  > prior-work-results/q1-run4/run-stablesig.log 2>&1 &
# 3 treering (projection guard aborts if inversion ETA > cap)
nohup python3 run_q1_validation_run4.py --stages treering,evaluate \
  --out /workspace/prior-work-results/q1-run4 \
  --max-stage-gpu-hours 3.0 \
  > prior-work-results/q1-run4/run-treering.log 2>&1 &
# 4 waves (needs replication manifest)
nohup python3 run_q1_validation_run4.py --stages waves,evaluate \
  --out /workspace/prior-work-results/q1-run4 \
  > prior-work-results/q1-run4/run-waves.log 2>&1 &
```

Smoke first if balance tight: `--n-pairs 20` for treering/stablesig
(verify clean separation + seconds/image), then full 250.
Reduced-scope options: `--n-pairs 100` (treering inversions 600),
`--waves-n 250`. Replication cohort must NOT be shrunk (lockbox power
matches run2).

## Failure handling

- Replication gate failure: test untouched; fix from fit/tune/calibrate
  evidence only, rerun same lockbox. Never add an override.
- TreeRing pattern import failure: stage dies listing official
  candidates; inspect `/tmp/tree-ring-watermark/optim_utils.py`, adapt
  `treering_key_from_official`, record change. Do not approximate key.
- StableSig smoke failure: check key vs decoding.ipynb pinned commit
  (`--stablesig-key`), SD base compatibility (decoder key-match % in log).
- Balance < US$0.30: export partial (CSVs checkpoint per batch/attack),
  stop pod (Stop, not Terminate), report. Never top up without approval.

## Export

```bash
cd /workspace/prior-work-results
tar --exclude='q1-run4/replication/downloads' -czf q1-run4-results.tgz q1-run4
sha256sum q1-run4-results.tgz
```

Download, verify hash locally, stop pod, then update paper §6/§7.3 +
checklist: replication replaces override disclosure if gates pass;
treering/stablesig/waves reported with SD-base deviation labels;
blocked items stay blocked with registry evidence.
