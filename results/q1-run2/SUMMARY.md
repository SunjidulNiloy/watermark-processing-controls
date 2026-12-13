# Q1 validation RUN2 — SUMMARY (fresh lockbox, soft decoder)

Fresh sources (Defactify TEST split; run1 used validation and its
test split was reused for diagnosis). Per-view primary evaluation;
probability-space fusion; soft pre-BCH TrustMark bit logits;
attacker-marked real arm included. See PREREGISTRATION.md.
Sources: 4000 (real=2400, AI=1600).
Sanity gates: 5/7 passed (OVERRIDDEN -- diagnostic only).

## Primary endpoint (mean over primary views jpeg30, resize25, crop50, blur2, noise15, rotate10)

| Method | Marked recall@cal5% | Marked AUC | Unmarked AUC | Photo FPR@cal5% | Attacker FPR@cal5% |
|---|---:|---:|---:|---:|---:|
| ufd_only | 0.0881 | 0.5445 | 0.5370 | 0.0649 | 0.0647 |
| static_fusion | 0.6953 | 0.8330 | 0.5379 | 0.0601 | 0.6921 |
| confidence_union | 0.6962 | 0.8505 | 0.5422 | 0.0581 | 0.6133 |
| complete_union | 0.5258 | 0.7779 | 0.5370 | 0.0649 | 0.0647 |
| present_union | 0.5104 | 0.7638 | 0.5346 | 0.0669 | 0.4975 |
| gate_prob | 0.6962 | 0.8457 | 0.5408 | 0.0595 | 0.6812 |
| rescue_centered | 0.7126 | 0.8868 | 0.5047 | 0.0601 | 0.7184 |

Bootstrap primary marked-recall differences (paired by source):

- gate_prob_minus_static_fusion: mean 0.0009, 95% CI [-0.0022, 0.0044] (1000 resamples)
- rescue_centered_minus_static_fusion: mean 0.0173, 95% CI [0.0107, 0.0245] (1000 resamples)
- rescue_centered_minus_confidence_union: mean 0.0164, 95% CI [0.0088, 0.0252] (1000 resamples)
- gate_prob_minus_confidence_union: mean 0.0000, 95% CI [-0.0016, 0.0016] (1000 resamples)
- gate_prob_minus_ufd_only: mean 0.6081, 95% CI [0.5975, 0.6186] (1000 resamples)
- attacker FPR gate_prob_minus_present_union: mean 0.1833, 95% CI [0.1724, 0.1940] (1000 resamples)

## Per-view marked recall@cal5% / exact recovery (test)

| View | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered | exact | a_soft |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| identity (control) | 0.130 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.998 |
| jpeg70 | 0.117 | 1.000 | 1.000 | 0.981 | 0.000 | 1.000 | 1.000 | 0.975 | 0.984 |
| jpeg50 | 0.102 | 1.000 | 1.000 | 0.919 | 0.915 | 1.000 | 1.000 | 0.908 | 0.966 |
| jpeg30 (primary) | 0.111 | 1.000 | 0.998 | 0.570 | 0.555 | 1.000 | 1.000 | 0.519 | 0.914 |
| jpeg10 | 0.087 | 0.821 | 0.715 | 0.087 | 0.079 | 0.777 | 0.830 | 0.000 | 0.610 |
| resize50 | 0.089 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.997 |
| resize25 (primary) | 0.091 | 1.000 | 1.000 | 0.734 | 0.715 | 1.000 | 1.000 | 0.694 | 0.931 |
| crop70 | 0.100 | 0.479 | 0.349 | 0.100 | 0.053 | 0.396 | 0.940 | 0.000 | 0.521 |
| crop50 (primary) | 0.068 | 0.089 | 0.077 | 0.068 | 0.045 | 0.075 | 0.183 | 0.000 | 0.498 |
| blur2 (primary) | 0.074 | 1.000 | 1.000 | 0.970 | 0.968 | 1.000 | 1.000 | 0.968 | 0.983 |
| noise15 (primary) | 0.089 | 1.000 | 1.000 | 0.717 | 0.700 | 1.000 | 1.000 | 0.689 | 0.927 |
| rotate10 (primary) | 0.096 | 0.083 | 0.102 | 0.096 | 0.079 | 0.102 | 0.092 | 0.000 | 0.501 |
| lowres32 (control) | 0.109 | 0.513 | 0.277 | 0.109 | 0.091 | 0.366 | 0.647 | 0.000 | 0.561 |

Full per-view/per-generator metrics, thresholds, fitted
coefficients, sanity gates and recovery: results.json.
Per-source scores: scores_raw.csv (incl. 100 soft bit logits),
scores_by_method.csv. Manifest/hashes: manifest.csv,
SHA256SUMS.txt, run_record.json.
