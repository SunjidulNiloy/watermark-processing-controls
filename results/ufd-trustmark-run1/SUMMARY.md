# UFD + TrustMark strong-detector validation — SUMMARY

Fresh rebuild on public cohort (original data deleted; draft numbers
must be replaced by these). Cohort: Defactify/MS-COCOAI validation
split, caption-group source-disjoint fit/tune/calibrate/test.
Sources: 3000 (real=1500, AI=1500).
Detector: official UniversalFakeDetect fc probe on CLIP ViT-L/14.
Watermark: TrustMark Q BCH_5. Gate: replacement gate v2 (explicit
closed form in results.json); original psi-gamma form is missing.

| Method | Marked AUC | Unmarked AUC | Marked recall@cal5% | Unmarked recall@cal5% | Photo FPR@cal5% | Photo FPR@cal1% |
|---|---:|---:|---:|---:|---:|---:|
| ufd_only | 0.3818 | 0.3699 | 0.0199 | 0.0155 | 0.0420 | 0.0088 |
| static_fusion | 1.0000 | 0.3808 | 1.0000 | 0.0265 | 0.0398 | 0.0044 |
| tuned_confidence_union | 0.9994 | 0.3717 | 0.9978 | 0.0177 | 0.0442 | 0.0088 |
| complete_message_union | 1.0000 | 0.3699 | 1.0000 | 0.0155 | 0.0420 | 0.0088 |
| gate_v2 | 0.9455 | 0.3708 | 0.1258 | 0.0155 | 0.0420 | 0.0088 |
| rescue | 0.7809 | 0.3720 | 0.3620 | 0.0177 | 0.0420 | 0.0088 |

Bootstrap marked-recall differences (cal 5% thresholds):

- rescue_minus_tuned_confidence_union: mean -0.6360, 95% CI [-0.6783, -0.5919] (1000 resamples)
- rescue_minus_ufd_only: mean 0.3419, 95% CI [0.3004, 0.3885] (1000 resamples)
- gate_v2_minus_static_fusion: mean -0.8739, 95% CI [-0.9030, -0.8426] (1000 resamples)

Full metrics, per-generator and per-view breakdowns,
thresholds and TrustMark recovery: results.json.
Per-source scores: scores_raw.csv, scores_by_method.csv.
Manifest + hashes: manifest.csv, SHA256SUMS.txt, run_record.json.
