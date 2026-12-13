# Q1 run3 — secondary analysis (same test sources as run2)

Primary endpoint unchanged. Thresholds calibrate-only.

## B-Free official (modern detector / Guillaro exact inference)

| View | Method | Marked AUC | Marked rate@cal5 | Unmarked AUC | Photo FPR | Attacker FPR |
|---|---|---:|---:|---:|---:|---:|
| identity | bfree_only | 0.8071 | 0.3887 | 0.8018 | 0.0480 | 0.0431 |
| identity | bfree_rescue | 1.0000 | 1.0000 | 0.7968 | 0.0443 | 1.0000 |
| jpeg30 | bfree_only | 0.6915 | 0.2491 | 0.7115 | 0.0640 | 0.0579 |
| jpeg30 | bfree_rescue | 0.9977 | 1.0000 | 0.7083 | 0.0653 | 0.9951 |
| crop50 | bfree_only | 0.8150 | 0.4453 | 0.8057 | 0.0591 | 0.0702 |
| crop50 | bfree_rescue | 0.8238 | 0.4717 | 0.8053 | 0.0616 | 0.0800 |

## regen_vae

### regen_vae
- ai_marked: n=952 a_soft=0.7055 exact=0.1313 PSNR=29.65 dB
- ai_unmarked: n=952 a_soft=0.5019 exact=0.0000 PSNR=29.67 dB
- real: n=1426 a_soft=0.5015 exact=0.0000 PSNR=28.71 dB
- real_attacker_marked: n=1426 a_soft=0.5740 exact=0.0000 PSNR=28.73 dB
- a_soft AUC marked vs real: 0.9598

## pgd

### pgd_eps8
- ai_marked: n=300 a_soft=0.0651 exact=0.0000 PSNR=33.73 dB
- real: n=300 a_soft=0.0451 exact=0.0000 PSNR=33.78 dB
- a_soft AUC marked vs real: 0.6848

## Exact prior-work status

- bfree_guillaro: official model inference (this run)
- deepfakebuster: blocked: no official code/weights
- wu_advmark: blocked: reference-only code, retraining
- wu_conditional: blocked: no code, paywalled
- imagedetectbench: blocked: repo/data incomplete
- tree_ring: cut: generation+inversion cost/old pins
- stable_signature: cut: generation needs SD decoder; extractor-only FP low value
- fatformer_aide_npr: cut: B-Free is stronger/modern; budget
- waves_full: not claimed; WAVES-style regen/PGD subset
