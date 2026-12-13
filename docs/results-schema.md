# Results schema (Q1 validation rebuild)

All files are written to the `--out` folder. Export the whole folder before
stopping the pod. Never export dataset images or model weights.

## manifest.csv
One row per source (no pixels): `source_id, shard, row, caption_group,
split, label, generator, label_b`. Splits are caption-group disjoint:
fit / tune / calibrate / test (lockbox). `label` 0=real, 1=AI;
`generator` in {real_coco, sd21, sdxl, sd3, dalle3, midjourney}.

## scores_raw.csv
One row per source/arm/view: `source_id, split, arm, label, generator,
view, ufd_logit, agreement, present, schema, exact, decoded`.
Arms: `real`, `ai_unmarked`, `ai_marked`. Views: `identity`, `jpeg50`,
`crop80`, `lowres32`. `agreement` is decoded-payload bit agreement in
[0,1] (0.5 = no information). This file is the cached, resumable record
of GPU scoring; evaluation can be rerun from it on CPU.

## scores_by_method.csv
Any-view (max over views) source-level scores: `source_id, split, arm,
label, generator, method, any_view_score` for methods `ufd_only`,
`static_fusion`, `tuned_confidence_union`, `complete_message_union`,
`gate_v2`, `rescue` (test split).

## results.json
- `gate_v2_params`: tuned delta/gamma + explicit closed-form definition.
- `tuned`: confidence_B, rescue_B (tune split).
- `thresholds`: per method, calibrate-split real any-view thresholds at
  5%/1% FPR targets + calibration n.
- `methods.<name>`: marked/unmarked AUC vs real, TPR@FPR<=5%/1%,
  recall and photographic FPR at calibrated thresholds with Wilson 95%
  CIs, per-generator marked recall, per-view marked AUC.
- `bootstrap_marked_recall_diff_at_cal_fpr05`: paired source bootstrap
  (mean, 95% CI, n_boot) for rescue-confidence, rescue-UFD, gate-static.
- `trustmark_recovery_test`: exact/present rates and mean agreement by
  arm/view on the test split.

## SUMMARY.md / run_record.json / SHA256SUMS.txt
Human-readable headline table; full config + runtime + GPU/torch record;
SHA-256 of every output and downloaded artefact.
