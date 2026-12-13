# Prior-work comparison protocol (draft, pending audit)

## Scope rule
A method is not called reproduced unless official code/model and a comparable evaluation were actually run. Categories: exact reproduction; official model inference; faithful reimplementation; analogue baseline; infeasible/blocked.

## Evaluation principles
- Source-level split; no source in more than one partition.
- Matched operating points; primary low-FPR endpoint TPR at FPR<=0.05, plus AUC and recall at frozen cut.
- Marked, unmarked, real-photo outcomes reported separately.
- Source-cluster bootstrap uncertainty when per-source scores exist.
- Draft numbers and Phase 6 numbers never pooled.
- Any new public-data experiment is a separate scope and cannot replace original test results.

## Candidate missing comparisons
DeepFakeBuster; Wu watermark retraining/conditional watermarking; Guillaro matched training; Tree-Ring; Stable Signature; ImageDetectBench; full WAVES attacks.

Feasibility and implementation decisions pending parallel audit.
