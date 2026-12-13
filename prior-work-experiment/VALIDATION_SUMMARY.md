# Prior-work validation — status and results (13 Dec 2026)

## Bottom line
Not complete. Exact prior-work validation remains blocked by absent original images/per-source scores and several unavailable official artefacts. New CPU analogue experiments ran on a public CIFAKE cohort; GPU package prepared for RunPod A40. Draft headline numbers are not traceable in repo evidence; Phase 6 is a separate protocol. Do not submit as Q1 yet; no acceptance guarantee.

## Repo verification
Local `main` = remote `main` = `914b03190c36b425099b28279d766aa529b54b37` (read-only ls-remote). Token push=false; prepare patch/fork PR or collaborator decision.

## New CPU experiment actually run
Script `scripts/run_cifake_analogues.py`; results `results/cifake_analogue_results.json`; scores `results/cifake_scores.npz`.
Cohort: CIFAKE public parquet mirror; train 15,376 after calibration removal, calibration 4,000, test 5,000 (2,500 fake/2,500 real); watermark subset 1,000 (500/500), native 32×32 upscaled to 256×256 for DWT-DCT. This is a separate analogue scope, not original data.

| Method/status | AUC | TPR@FPR≤5% | Notes |
|---|---:|---:|---|
| Color detector analogue | 0.767 [0.752,0.780] | 0.266 | internal |
| FFT detector analogue | 0.874 [0.864,0.885] | 0.510 | internal |
| Pixel detector analogue | 0.708 [0.694,0.723] | 0.238 | internal |
| DeepFakeBuster analogue simple average | 0.913 | 0.603 | not DeepFakeBuster |
| DeepFakeBuster analogue global-weighted | 0.920 | 0.641 | not DeepFakeBuster |
| DeepFakeBuster analogue confidence-adaptive | 0.915 [0.908,0.922] | 0.627 | confidence weighting did not beat global weights |
| Guillaro analogue unmatched format, JPEG test | 0.790 | 0.274 | format shortcut harm |
| Guillaro analogue matched format, JPEG test | 0.848 | 0.473 | matched training analogue helps under edit |
| Wu interference analogue passive unmarked→marked | 0.702→0.702 | 0.096→0.092 | mean fake score shift -0.00016; no material interference in this analogue |
| DWT-DCT identity fusion static / gate analogue | 0.996 / 0.998 | — / 1.000 | marked recovery 1.000, real false recovery 0.012; trivially separable agreement, not comparable to paper |
| WAVES-style distortions | see JSON | see JSON | recovery: JPEG50 .986, JPEG19 .494, blur/noise/brightness/contrast/erase 1.000, rotate10 .024, crop80 .000, lowres32 .018, combo .936 |

## Prior-method status
- UniversalFakeDetect: previously direct; UFD+gate/rescue still missing — GPU priority 1.
- B-Free/Guillaro: official inference feasible but third-party code execution blocked locally pending user approval; GPU script prepared. Retraining infeasible.
- DeepFakeBuster: exact blocked (no code/weights); analogue run above.
- Wu AdvMark/conditional: exact blocked/infeasible; interference analogue run.
- Tree-Ring: exact GPU pilot prepared; not run.
- Stable Signature: extractor GPU script prepared; not run; draft diagnostic unreported/no repo evidence.
- ImageDetectBench: benchmark blocked (repo/data incomplete); analogue passive-vs-watermark/fusion run.
- WAVES: distortion analogue run; regeneration/adversarial GPU subset prepared, not run.
- Gate ψγ: closed form absent from repo/paper; cannot recover. Existing hard/logistic gates are different.
- Photo safety: not certified; sample-size plan in q1-readiness-extras.
- +0.0233 vs 0.05: narrow claim unless GPU strong-detector run improves.

## Missing steps status
Done: audits, feasibility matrix, CIFAKE analogues, GPU/RunPod package, Q1 plan/extras, repo HEAD verification.
Partial: prior-work validation, robustness sweep, threat/Q1 text.
Blocked: exact B-Free/Stable Signature/Tree-Ring/WAVES/UFD+rescue until pod commands + data/weights approval; draft evidence archive; gate formula; author/affiliation/ORCID decisions; GitHub push permission.
