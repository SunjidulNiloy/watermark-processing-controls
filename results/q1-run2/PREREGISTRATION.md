# Run2 pre-registration (written before scoring)

Seed 20261214; payload Q1WM2027; attacker payload ATTACK26.
Cohort: Defactify TEST split, 4 shards, n_real=2400,
n_ai_per_gen=320; caption-group splits [('fit', 0.25), ('tune', 0.15), ('calibrate', 0.25), ('test', 0.35)].
Arms: ['real', 'real_attacker_marked', 'ai_unmarked', 'ai_marked']. Views: ['identity', 'jpeg70', 'jpeg50', 'jpeg30', 'jpeg10', 'resize50', 'resize25', 'crop70', 'crop50', 'blur2', 'noise15', 'rotate10', 'lowres32'].
Primary views: ['jpeg30', 'resize25', 'crop50', 'blur2', 'noise15', 'rotate10']. Controls: ['identity', 'lowres32'].
Methods: ['ufd_only', 'static_fusion', 'confidence_union', 'complete_union', 'present_union', 'gate_prob', 'rescue_centered'] (all probability-space; see script docstring).
Primary metric: mean primary-view marked recall at per-view calibrated 5%
FPR (calibrate real arm only) + mean marked AUC.
Primary comparisons: gate_prob-static, rescue_centered-static,
rescue_centered-confidence_union, gate_prob-confidence_union (paired source
bootstrap, 1000 resamples); attacker FPR gate_prob vs
present_union (safety). Tuning on tune split only (mean primary TPR@5%).
Sanity gates abort before test evaluation unless --override-sanity.
Detector: UFD fc probe on ViT-L-14-quickgelu (openai weights).
Watermark: TrustMark Q BCH_5, soft pre-BCH bit logits.
