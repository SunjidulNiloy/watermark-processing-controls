# Tables (Tables 1–7 traceable to results/q1-run2/results.json, EVALUATION.md, SUMMARY.md; run1/CIFAKE labelled. Tables 8–9 traceable to results/q1-run3/results.json + SUMMARY.md, secondary analysis on run2 sources)

## Table 1 — Primary endpoint (test; mean jpeg30/resize25/crop50/blur2/noise15/rotate10; cal5% thresholds)

| Method | Marked recall@cal5% | Marked AUC | Unmarked AUC | Photo FPR@cal5% | Attacker FPR@cal5% |
|---|---:|---:|---:|---:|---:|
| UFD only | 0.0881 | 0.5445 | 0.5370 | 0.0649 | 0.0647 |
| Static fusion | 0.6953 | 0.8330 | 0.5379 | 0.0601 | 0.6921 |
| Confidence union | 0.6962 | 0.8505 | 0.5422 | 0.0581 | 0.6133 |
| Complete union (exact) | 0.5258 | 0.7779 | 0.5370 | 0.0649 | 0.0647 |
| Present union | 0.5104 | 0.7638 | 0.5346 | 0.0669 | 0.4975 |
| Reliability gate | 0.6962 | 0.8457 | 0.5408 | 0.0595 | 0.6812 |
| Centred rescue | 0.7126 | 0.8868 | 0.5047 | 0.0601 | 0.7184 |

Bootstrap (1,000 paired source resamples): rescue−static +0.0173 [0.0107, 0.0245]; rescue−confidence +0.0164 [0.0088, 0.0252]; gate−static +0.0009 [−0.0022, 0.0044]; gate−confidence +0.0000 [−0.0016, 0.0016]; attacker gate−present +0.1833 [0.1724, 0.1940].

## Table 2 — Per-view marked recall@cal5% + recovery (test)

| View | UFD | Static | Confidence | Complete | Present | Gate | Rescue | Exact | a_soft |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| identity (control) | 0.130 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.998 |
| jpeg70 | 0.117 | 1.000 | 1.000 | 0.981 | 0.000 | 1.000 | 1.000 | 0.975 | 0.984 |
| jpeg50 | 0.102 | 1.000 | 1.000 | 0.919 | 0.915 | 1.000 | 1.000 | 0.908 | 0.966 |
| jpeg30* | 0.111 | 1.000 | 0.998 | 0.570 | 0.555 | 1.000 | 1.000 | 0.519 | 0.914 |
| jpeg10 | 0.087 | 0.821 | 0.715 | 0.087 | 0.079 | 0.777 | 0.830 | 0.000 | 0.610 |
| resize50 | 0.089 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.997 |
| resize25* | 0.091 | 1.000 | 1.000 | 0.734 | 0.715 | 1.000 | 1.000 | 0.694 | 0.931 |
| crop70 | 0.100 | 0.479 | 0.349 | 0.100 | 0.053 | 0.396 | 0.940 | 0.000 | 0.521 |
| crop50* | 0.068 | 0.089 | 0.077 | 0.068 | 0.045 | 0.075 | 0.183 | 0.000 | 0.498 |
| blur2* | 0.074 | 1.000 | 1.000 | 0.970 | 0.968 | 1.000 | 1.000 | 0.968 | 0.983 |
| noise15* | 0.089 | 1.000 | 1.000 | 0.717 | 0.700 | 1.000 | 1.000 | 0.689 | 0.927 |
| rotate10* | 0.096 | 0.083 | 0.102 | 0.096 | 0.079 | 0.102 | 0.092 | 0.000 | 0.501 |
| lowres32 (control) | 0.109 | 0.513 | 0.277 | 0.109 | 0.091 | 0.366 | 0.647 | 0.000 | 0.561 |

\* primary. Present-union zeros = binary-score threshold artefact, as measured.

## Table 3 — Per-generator marked recall@cal5% (mean primary views, test)

| Generator | UFD | Static | Confidence | Complete | Present | Gate | Rescue |
|---|---:|---:|---:|---:|---:|---:|---:|
| DALL·E 3 | 0.0812 | 0.6928 | 0.6884 | 0.5739 | 0.5710 | 0.6884 | 0.7014 |
| Midjourney | 0.1031 | 0.6942 | 0.6873 | 0.4863 | 0.4725 | 0.6924 | 0.7131 |
| SD2.1 | 0.1154 | 0.7037 | 0.7137 | 0.5499 | 0.5171 | 0.7123 | 0.7350 |
| SD3 | 0.0650 | 0.6983 | 0.7000 | 0.5167 | 0.5017 | 0.6967 | 0.7067 |
| SDXL | 0.0726 | 0.6865 | 0.6898 | 0.4901 | 0.4785 | 0.6898 | 0.7046 |

## Table 4 — Cohort and splits (manifest.csv)

| Split | Real | AI | Role |
|---|---:|---:|---|
| fit | 604 | 411 | Platt, static, rescue fitting |
| tune | 370 | 237 | hyperparameter tuning |
| calibrate | 614 | 422 | thresholds (real arm only) |
| test | 812 | 530 | evaluated once (override disclosed) |
| total | 2,400 | 1,600 (320 × 5 generators) | 4,000 sources; 104,000 rows |

Arms: real, real_attacker_marked (wrong payload), ai_unmarked, ai_marked. Views: 13 (6 primary, 2 controls, 5 additional sweep). PSNR sampled: ai_marked 44.68 dB, attacker 44.79 dB (n=200 each; run.log).

## Table 5 — Ablation reading (primary, test)

| Component | Comparison | Δ marked recall |
|---|---|---:|
| Soft vs exact signal | static − complete | +0.1695 |
| Confidence adaptivity | confidence − static | +0.0009 |
| Reliability gate | gate − static | +0.0009 [−0.0022, 0.0044] |
| Decoder-feature rescue | rescue − static | +0.0173 [0.0107, 0.0245] |
| Rescue vs strongest simple | rescue − confidence | +0.0164 [0.0088, 0.0252] |
| Attacker cost of gate | attacker FPR gate − present | +0.1833 [0.1724, 0.1940] |

## Table 6 — Diagnostic run1 (exploratory, test reused; NOT lockbox)

| Finding | Value |
|---|---|
| UFD identity AUC (unmarked) | 0.5968 |
| UFD lowres32 AUC | 0.3451 |
| UFD any-view-max AUC | 0.3699 |
| Per-generator identity AUC | SD2.1 0.7565; SDXL 0.6104; DALL·E 3 0.5661; SD3 0.5615; Midjourney 0.5009 |
| Exact recovery (marked test) | identity/crop80 1.000; jpeg50 0.872; lowres32 0.000 |
| Original gate/rescue recall (artefacts) | 0.1258 / 0.3620 — do not report as performance |
| Corrected variants | tie static at binary ceiling |

## Table 7 — CIFAKE analogues (separate cohort; NOT exact systems)

| Analogue | AUC | TPR@FPR≤5% |
|---|---:|---:|
| FFT / colour / pixel detector analogues | 0.874 / 0.767 / 0.708 | 0.510 / 0.266 / 0.238 |
| DeepFakeBuster analogue: average / global-weighted / confidence-adaptive | 0.913 / 0.920 / 0.915 | 0.603 / 0.641 / 0.627 |
| Guillaro analogue: unmatched / matched format (JPEG test) | 0.790 / 0.848 | 0.274 / 0.473 |
| Wu interference analogue: unmarked → marked | 0.702 → 0.702 | 0.096 → 0.092 |
| DWT-DCT recovery | JPEG50 0.986; JPEG19 0.494; rotate10 0.024; crop80 0.000; lowres32 0.018 | — |

## Table 8 — Secondary B-Free official inference (run3; same test sources, NOT fresh lockbox; cal5% thresholds)

| View | Method | Marked AUC | Marked rate@cal5 | Unmarked AUC | Photo FPR | Attacker FPR |
|---|---|---:|---:|---:|---:|---:|
| identity | bfree_only | 0.8071 | 0.3887 | 0.8018 | 0.0480 | 0.0431 |
| identity | bfree_rescue | 1.0000 | 1.0000 | 0.7968 | 0.0443 | 1.0000 |
| jpeg30 | bfree_only | 0.6915 | 0.2491 | 0.7115 | 0.0640 | 0.0579 |
| jpeg30 | bfree_rescue | 0.9977 | 1.0000 | 0.7083 | 0.0653 | 0.9951 |
| crop50 | bfree_only | 0.8150 | 0.4453 | 0.8057 | 0.0591 | 0.0702 |
| crop50 | bfree_rescue | 0.8238 | 0.4717 | 0.8053 | 0.0616 | 0.0800 |

B-Free: official code pinned c6a9f898, weights MD5-verified, batched inference hard-checked vs single-image. Platt fit-split, rescue B tune-split (8/4/4), thresholds calibrate-only. 24,000 scored rows.

## Table 9 — Secondary attacks (run3; WAVES-style subset, NOT full WAVES; diffusion cut, not run)

| Attack | Arm | n | mean a_soft | exact | PSNR dB |
|---|---|---:|---:|---:|---:|
| regen_vae | ai_marked | 952 | 0.7055 | 0.1313 | 29.65 |
| regen_vae | ai_unmarked | 952 | 0.5019 | 0.0000 | 29.67 |
| regen_vae | real | 1426 | 0.5015 | 0.0000 | 28.71 |
| regen_vae | real_attacker_marked | 1426 | 0.5740 | 0.0000 | 28.73 |
| pgd_eps8 | ai_marked | 300 | 0.0651 | 0.0000 | 33.73 |
| pgd_eps8 | real | 300 | 0.0451 | 0.0000 | 33.78 |

regen_vae means pool calibrate+test; a_soft AUC marked vs real (test only) 0.9598. PGD: Linf eps 8/255, 20 steps, white-box vs soft agreement, seeded test subset; a_soft AUC 0.6848. Tarball q1-run3-results.tgz sha256 dd8d23e4d572fe58009895f1bddd5de0ffe620de0d270695c0360ec17739dfcb (verified locally).
