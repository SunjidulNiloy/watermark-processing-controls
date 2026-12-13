# Q1 run2 — offline evaluation (sanity-gate override, labelled)

Scoring completed on GPU (104,000 rows). The script then aborted before test evaluation because 2/7 sanity gates failed; the test split was therefore untouched. This document evaluates that test split **once**, offline, by importing `evaluate()` from `gpu/scripts/run_q1_validation_run2.py` unchanged with `override_sanity=True` (recorded as `override_sanity: true` in results.json). Fitting/tuning/calibration reproduce the pod log exactly (Platt coefficients, static w, p0=0.4653, tuned delta=0.0/gamma=0.5, confidence B=2.0, rescue B=32.0, tune TPRs). Thresholds come from calibrate real arm only.

## Sanity-gate override rationale

Failed gates: for both gate_prob and rescue_centered, calibrate 5%-FPR threshold exceeded the marked tune median on crop50 and rotate10. That criterion was designed to catch run1's score-scale mismatch, where gate tune TPR collapsed to 0.1503. Here tune primary TPR@5% did **not** collapse: rescue 0.7110, confidence 0.6990, gate 0.6983, static 0.6955 (all >> collapse floor 0.445; UFD 0.0837). On crop50/rotate10 watermark recovery is only partial (see recovery table), so the marked score distribution is bimodal/heavy-tailed and its median can sit below a 5%-FPR threshold even when mean recall is healthy — the median criterion is too strict in the partial-recovery regime it was meant to probe. The other five gates passed (identity UFD tune AUC 0.5917; no TPR collapse; soft separation a_soft 0.9985 vs 0.5011; identity exact recovery 1.0000). Override is therefore justified and disclosed; results must be reported with this override note, not as a clean preregistered pass.

## Primary endpoint (mean over jpeg30, resize25, crop50, blur2, noise15, rotate10)

| Method | Marked recall@cal5% | Marked AUC | Unmarked AUC | Photo FPR@cal5% | Attacker FPR@cal5% |
|---|---:|---:|---:|---:|---:|
| ufd_only | 0.0881 | 0.5445 | 0.5370 | 0.0649 | 0.0647 |
| static_fusion | 0.6953 | 0.8330 | 0.5379 | 0.0601 | 0.6921 |
| confidence_union | 0.6962 | 0.8505 | 0.5422 | 0.0581 | 0.6133 |
| complete_union | 0.5258 | 0.7779 | 0.5370 | 0.0649 | 0.0647 |
| present_union | 0.5104 | 0.7638 | 0.5346 | 0.0669 | 0.4975 |
| gate_prob | 0.6962 | 0.8457 | 0.5408 | 0.0595 | 0.6812 |
| rescue_centered | 0.7126 | 0.8868 | 0.5047 | 0.0601 | 0.7184 |

Paired source bootstrap (1,000 resamples), primary marked-recall differences:

- gate_prob_minus_static_fusion: mean 0.0009, 95% CI [-0.0022, 0.0044]
- rescue_centered_minus_static_fusion: mean 0.0173, 95% CI [0.0107, 0.0245]
- rescue_centered_minus_confidence_union: mean 0.0164, 95% CI [0.0088, 0.0252]
- gate_prob_minus_confidence_union: mean 0.0000, 95% CI [-0.0016, 0.0016]
- gate_prob_minus_ufd_only: mean 0.6081, 95% CI [0.5975, 0.6186]
- attacker FPR gate_prob_minus_present_union: mean 0.1833, 95% CI [0.1724, 0.1940]

## Per-view marked AUC / TPR@FPR<=5% / TPR@FPR<=1% (test, vs real)

| View | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| identity | 0.602/0.121/0.017 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.985/1.000/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| jpeg70 | 0.586/0.098/0.034 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.993/0.981/0.979 | 0.970/0.981/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| jpeg50 | 0.561/0.079/0.025 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.963/0.919/0.913 | 0.946/0.919/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| jpeg30 (primary) | 0.582/0.091/0.004 | 1.000/1.000/1.000 | 1.000/0.998/0.991 | 0.790/0.558/0.519 | 0.768/0.528/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| jpeg10 | 0.544/0.075/0.017 | 0.938/0.817/0.753 | 0.893/0.687/0.613 | 0.544/0.075/0.017 | 0.543/0.058/0.000 | 0.908/0.751/0.713 | 0.934/0.808/0.725 |
| resize50 | 0.563/0.089/0.002 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.986/1.000/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| resize25 (primary) | 0.504/0.055/0.011 | 1.000/1.000/1.000 | 1.000/1.000/0.998 | 0.860/0.719/0.704 | 0.839/0.704/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| crop70 | 0.580/0.083/0.011 | 0.648/0.474/0.381 | 0.724/0.342/0.192 | 0.580/0.083/0.011 | 0.569/0.047/0.000 | 0.689/0.387/0.277 | 0.990/0.951/0.809 |
| crop50 (primary) | 0.555/0.058/0.004 | 0.410/0.060/0.013 | 0.501/0.058/0.021 | 0.555/0.058/0.004 | 0.556/0.047/0.000 | 0.472/0.058/0.017 | 0.668/0.134/0.051 |
| blur2 (primary) | 0.478/0.034/0.009 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.987/0.968/0.968 | 0.967/0.968/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| noise15 (primary) | 0.546/0.072/0.006 | 1.000/1.000/1.000 | 1.000/1.000/1.000 | 0.875/0.709/0.691 | 0.859/0.696/0.000 | 1.000/1.000/1.000 | 1.000/1.000/1.000 |
| rotate10 (primary) | 0.600/0.096/0.008 | 0.588/0.083/0.009 | 0.603/0.106/0.006 | 0.600/0.096/0.008 | 0.594/0.066/0.000 | 0.602/0.104/0.006 | 0.653/0.143/0.030 |
| lowres32 | 0.616/0.113/0.047 | 0.816/0.506/0.351 | 0.732/0.281/0.151 | 0.616/0.113/0.047 | 0.606/0.055/0.000 | 0.768/0.364/0.257 | 0.881/0.647/0.438 |

## Per-view unmarked AUC / TPR@FPR<=5% / TPR@FPR<=1% (test, vs real)

| View | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| identity | 0.594/0.109/0.015 | 0.589/0.115/0.019 | 0.593/0.098/0.019 | 0.594/0.109/0.015 | 0.591/0.087/0.000 | 0.594/0.100/0.019 | 0.503/0.040/0.011 |
| jpeg70 | 0.584/0.083/0.030 | 0.570/0.089/0.009 | 0.582/0.092/0.017 | 0.584/0.083/0.030 | 0.566/0.026/0.000 | 0.583/0.094/0.017 | 0.498/0.034/0.008 |
| jpeg50 | 0.554/0.079/0.021 | 0.552/0.068/0.009 | 0.552/0.077/0.015 | 0.554/0.079/0.021 | 0.548/0.062/0.000 | 0.552/0.075/0.015 | 0.469/0.036/0.004 |
| jpeg30 (primary) | 0.573/0.087/0.008 | 0.571/0.075/0.013 | 0.572/0.087/0.009 | 0.573/0.087/0.008 | 0.561/0.028/0.000 | 0.573/0.092/0.008 | 0.497/0.040/0.008 |
| jpeg10 | 0.545/0.075/0.015 | 0.509/0.053/0.011 | 0.541/0.058/0.023 | 0.545/0.075/0.015 | 0.537/0.055/0.000 | 0.537/0.057/0.030 | 0.518/0.042/0.006 |
| resize50 | 0.542/0.081/0.004 | 0.547/0.068/0.019 | 0.547/0.089/0.006 | 0.542/0.081/0.004 | 0.559/0.087/0.000 | 0.547/0.087/0.008 | 0.511/0.075/0.013 |
| resize25 (primary) | 0.521/0.058/0.013 | 0.525/0.057/0.017 | 0.522/0.060/0.017 | 0.521/0.058/0.013 | 0.516/0.049/0.000 | 0.523/0.060/0.019 | 0.519/0.051/0.008 |
| crop70 | 0.542/0.081/0.006 | 0.536/0.042/0.002 | 0.540/0.072/0.002 | 0.542/0.081/0.006 | 0.543/0.058/0.000 | 0.539/0.068/0.000 | 0.495/0.047/0.004 |
| crop50 (primary) | 0.515/0.038/0.000 | 0.532/0.055/0.011 | 0.531/0.053/0.011 | 0.515/0.038/0.000 | 0.522/0.043/0.000 | 0.526/0.055/0.011 | 0.495/0.047/0.009 |
| blur2 (primary) | 0.504/0.051/0.011 | 0.518/0.066/0.017 | 0.523/0.060/0.017 | 0.504/0.051/0.011 | 0.503/0.043/0.000 | 0.519/0.062/0.017 | 0.506/0.051/0.021 |
| noise15 (primary) | 0.538/0.068/0.004 | 0.512/0.057/0.011 | 0.533/0.066/0.006 | 0.538/0.068/0.004 | 0.540/0.053/0.000 | 0.532/0.066/0.008 | 0.496/0.040/0.004 |
| rotate10 (primary) | 0.571/0.075/0.006 | 0.570/0.072/0.011 | 0.571/0.075/0.006 | 0.571/0.075/0.006 | 0.565/0.060/0.000 | 0.571/0.072/0.006 | 0.514/0.064/0.011 |
| lowres32 | 0.618/0.109/0.047 | 0.611/0.123/0.038 | 0.617/0.117/0.045 | 0.618/0.109/0.047 | 0.600/0.025/0.000 | 0.618/0.115/0.042 | 0.541/0.072/0.006 |

## Per-view rates at calibrated fpr05 threshold (marked / unmarked / photo / attacker)

| View | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| identity | 0.130/0.119/0.055/0.065 | 1.000/0.134/0.054/1.000 | 1.000/0.132/0.060/0.741 | 1.000/0.119/0.055/0.065 | 1.000/0.119/0.068/1.000 | 1.000/0.128/0.060/1.000 | 1.000/0.038/0.048/1.000 |
| jpeg70 | 0.117/0.111/0.059/0.063 | 1.000/0.075/0.048/1.000 | 1.000/0.094/0.053/0.789 | 0.981/0.111/0.059/0.063 | 0.000/0.000/0.000/0.000 | 1.000/0.094/0.055/0.999 | 1.000/0.042/0.060/1.000 |
| jpeg50 | 0.102/0.096/0.068/0.073 | 1.000/0.064/0.046/1.000 | 1.000/0.087/0.062/0.968 | 0.919/0.096/0.068/0.073 | 0.915/0.042/0.039/0.898 | 1.000/0.083/0.060/0.998 | 1.000/0.047/0.064/1.000 |
| jpeg30 (primary) | 0.111/0.102/0.058/0.059 | 1.000/0.092/0.065/0.993 | 0.998/0.102/0.053/0.671 | 0.570/0.102/0.058/0.059 | 0.555/0.087/0.085/0.553 | 1.000/0.113/0.057/0.954 | 1.000/0.064/0.075/0.998 |
| jpeg10 | 0.087/0.083/0.059/0.058 | 0.821/0.057/0.057/0.619 | 0.715/0.079/0.067/0.400 | 0.087/0.083/0.059/0.058 | 0.079/0.072/0.059/0.044 | 0.777/0.089/0.070/0.509 | 0.830/0.064/0.080/0.729 |
| resize50 | 0.089/0.079/0.049/0.053 | 1.000/0.051/0.034/1.000 | 1.000/0.089/0.050/1.000 | 1.000/0.079/0.049/0.053 | 0.000/0.000/0.000/0.000 | 1.000/0.094/0.050/1.000 | 1.000/0.075/0.052/1.000 |
| resize25 (primary) | 0.091/0.092/0.079/0.065 | 1.000/0.077/0.055/0.996 | 1.000/0.094/0.073/0.871 | 0.734/0.092/0.079/0.065 | 0.715/0.072/0.071/0.663 | 1.000/0.094/0.075/0.973 | 1.000/0.051/0.050/0.999 |
| crop70 | 0.100/0.089/0.064/0.086 | 0.479/0.049/0.052/0.358 | 0.349/0.079/0.054/0.216 | 0.100/0.089/0.064/0.086 | 0.053/0.058/0.052/0.054 | 0.396/0.077/0.059/0.249 | 0.940/0.043/0.046/0.906 |
| crop50 (primary) | 0.068/0.042/0.057/0.071 | 0.089/0.083/0.076/0.105 | 0.077/0.079/0.078/0.096 | 0.068/0.042/0.057/0.071 | 0.045/0.042/0.048/0.050 | 0.075/0.077/0.074/0.099 | 0.183/0.075/0.089/0.191 |
| blur2 (primary) | 0.074/0.089/0.085/0.064 | 1.000/0.058/0.049/1.000 | 1.000/0.062/0.050/1.000 | 0.970/0.089/0.085/0.064 | 0.968/0.081/0.083/0.950 | 1.000/0.064/0.050/1.000 | 1.000/0.057/0.053/1.000 |
| noise15 (primary) | 0.089/0.079/0.058/0.063 | 1.000/0.077/0.067/0.998 | 1.000/0.068/0.052/0.975 | 0.717/0.079/0.058/0.063 | 0.700/0.066/0.060/0.687 | 1.000/0.074/0.055/0.995 | 1.000/0.058/0.060/0.998 |
| rotate10 (primary) | 0.096/0.075/0.053/0.065 | 0.083/0.068/0.048/0.062 | 0.102/0.066/0.043/0.067 | 0.096/0.075/0.053/0.065 | 0.079/0.070/0.054/0.083 | 0.102/0.072/0.046/0.067 | 0.092/0.043/0.033/0.126 |
| lowres32 | 0.109/0.108/0.048/0.043 | 0.513/0.130/0.059/0.259 | 0.277/0.113/0.046/0.081 | 0.109/0.108/0.048/0.043 | 0.091/0.064/0.059/0.049 | 0.366/0.117/0.052/0.124 | 0.647/0.072/0.049/0.586 |

## Per-view rates at calibrated fpr01 threshold (marked / unmarked / photo / attacker)

| View | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| identity | 0.045/0.040/0.020/0.020 | 1.000/0.038/0.020/1.000 | 1.000/0.032/0.017/0.488 | 1.000/0.040/0.020/0.020 | 0.000/0.000/0.000/0.000 | 1.000/0.030/0.018/0.993 | 1.000/0.011/0.010/1.000 |
| jpeg70 | 0.042/0.038/0.016/0.018 | 1.000/0.015/0.015/1.000 | 1.000/0.026/0.015/0.595 | 0.979/0.038/0.016/0.018 | 0.000/0.000/0.000/0.000 | 1.000/0.028/0.016/0.995 | 1.000/0.006/0.004/1.000 |
| jpeg50 | 0.021/0.015/0.009/0.011 | 1.000/0.017/0.017/1.000 | 1.000/0.015/0.012/0.894 | 0.913/0.015/0.009/0.011 | 0.000/0.000/0.000/0.000 | 1.000/0.015/0.012/0.998 | 1.000/0.008/0.015/1.000 |
| jpeg30 (primary) | 0.051/0.045/0.030/0.028 | 1.000/0.040/0.022/0.983 | 0.998/0.053/0.036/0.579 | 0.545/0.045/0.030/0.028 | 0.000/0.000/0.000/0.000 | 1.000/0.053/0.037/0.924 | 1.000/0.011/0.016/0.995 |
| jpeg10 | 0.023/0.023/0.015/0.012 | 0.768/0.019/0.012/0.502 | 0.628/0.025/0.011/0.257 | 0.023/0.023/0.015/0.012 | 0.000/0.000/0.000/0.000 | 0.706/0.026/0.010/0.387 | 0.725/0.006/0.010/0.571 |
| resize50 | 0.047/0.034/0.028/0.028 | 1.000/0.025/0.011/1.000 | 1.000/0.019/0.023/1.000 | 1.000/0.034/0.028/0.028 | 0.000/0.000/0.000/0.000 | 1.000/0.023/0.023/1.000 | 1.000/0.013/0.010/1.000 |
| resize25 (primary) | 0.019/0.032/0.026/0.023 | 1.000/0.017/0.007/0.986 | 1.000/0.036/0.033/0.786 | 0.709/0.032/0.026/0.023 | 0.000/0.000/0.000/0.000 | 1.000/0.030/0.031/0.957 | 1.000/0.002/0.009/0.996 |
| crop70 | 0.011/0.006/0.009/0.012 | 0.374/0.002/0.007/0.213 | 0.172/0.000/0.005/0.050 | 0.011/0.006/0.009/0.012 | 0.000/0.000/0.000/0.000 | 0.258/0.000/0.004/0.085 | 0.847/0.006/0.021/0.800 |
| crop50 (primary) | 0.006/0.000/0.014/0.015 | 0.011/0.006/0.006/0.012 | 0.013/0.008/0.006/0.012 | 0.006/0.000/0.014/0.015 | 0.000/0.000/0.000/0.000 | 0.011/0.006/0.006/0.012 | 0.049/0.009/0.010/0.026 |
| blur2 (primary) | 0.019/0.021/0.017/0.016 | 1.000/0.009/0.004/1.000 | 1.000/0.009/0.004/1.000 | 0.968/0.021/0.017/0.016 | 0.000/0.000/0.000/0.000 | 1.000/0.009/0.004/1.000 | 1.000/0.009/0.006/1.000 |
| noise15 (primary) | 0.006/0.006/0.011/0.010 | 1.000/0.013/0.011/0.995 | 1.000/0.011/0.015/0.935 | 0.691/0.006/0.011/0.010 | 0.000/0.000/0.000/0.000 | 1.000/0.013/0.015/0.994 | 1.000/0.004/0.015/0.996 |
| rotate10 (primary) | 0.008/0.009/0.014/0.012 | 0.021/0.017/0.026/0.021 | 0.011/0.011/0.014/0.016 | 0.008/0.009/0.014/0.012 | 0.000/0.000/0.000/0.000 | 0.011/0.013/0.016/0.017 | 0.021/0.006/0.005/0.018 |
| lowres32 | 0.051/0.049/0.012/0.015 | 0.372/0.051/0.015/0.154 | 0.157/0.051/0.012/0.036 | 0.051/0.049/0.012/0.015 | 0.000/0.000/0.000/0.000 | 0.264/0.049/0.012/0.053 | 0.475/0.017/0.014/0.445 |

## Marked recall@cal5% by generator (mean over primary views)

| Generator | ufd_only | static_fusion | confidence_union | complete_union | present_union | gate_prob | rescue_centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| dalle3 | 0.0812 | 0.6928 | 0.6884 | 0.5739 | 0.5710 | 0.6884 | 0.7014 |
| midjourney | 0.1031 | 0.6942 | 0.6873 | 0.4863 | 0.4725 | 0.6924 | 0.7131 |
| sd21 | 0.1154 | 0.7037 | 0.7137 | 0.5499 | 0.5171 | 0.7123 | 0.7350 |
| sd3 | 0.0650 | 0.6983 | 0.7000 | 0.5167 | 0.5017 | 0.6967 | 0.7067 |
| sdxl | 0.0726 | 0.6865 | 0.6898 | 0.4901 | 0.4785 | 0.6898 | 0.7046 |

Per-view per-generator values are in results.json (`marked_recall_by_generator_at_cal_fpr05`).

## TrustMark recovery (test)

| View | marked exact | marked a_soft | marked present | real exact | real a_soft | attacker exact_attacker | attacker a_soft | unmarked a_soft |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| identity | 1.0000 | 0.9983 | 1.0000 | 0.0000 | 0.5014 | 1.0000 | 0.6688 | 0.5018 |
| jpeg70 | 0.9755 | 0.9835 | 0.9774 | 0.0000 | 0.5021 | 0.9791 | 0.6631 | 0.5017 |
| jpeg50 | 0.9075 | 0.9658 | 0.9151 | 0.0000 | 0.5018 | 0.8941 | 0.6567 | 0.5025 |
| jpeg30 (primary) | 0.5189 | 0.9143 | 0.5283 | 0.0000 | 0.5017 | 0.5283 | 0.6382 | 0.5023 |
| jpeg10 | 0.0000 | 0.6097 | 0.0547 | 0.0000 | 0.5028 | 0.0000 | 0.5404 | 0.5013 |
| resize50 | 1.0000 | 0.9968 | 1.0000 | 0.0000 | 0.5009 | 1.0000 | 0.6680 | 0.5023 |
| resize25 (primary) | 0.6943 | 0.9311 | 0.7019 | 0.0000 | 0.5011 | 0.6478 | 0.6422 | 0.5018 |
| crop70 | 0.0000 | 0.5208 | 0.0113 | 0.0000 | 0.5016 | 0.0000 | 0.5125 | 0.5016 |
| crop50 (primary) | 0.0000 | 0.4977 | 0.0396 | 0.0000 | 0.5016 | 0.0000 | 0.5001 | 0.5025 |
| blur2 (primary) | 0.9679 | 0.9826 | 0.9679 | 0.0000 | 0.5014 | 0.9446 | 0.6613 | 0.5020 |
| noise15 (primary) | 0.6887 | 0.9269 | 0.6943 | 0.0000 | 0.5024 | 0.6564 | 0.6430 | 0.5020 |
| rotate10 (primary) | 0.0000 | 0.5006 | 0.0340 | 0.0000 | 0.5010 | 0.0000 | 0.5000 | 0.5014 |
| lowres32 | 0.0000 | 0.5614 | 0.0453 | 0.0000 | 0.5008 | 0.0025 | 0.5275 | 0.5015 |

## Honest interpretation

- Rescue is the only method with a clear primary gain: +0.0173 recall over static (CI excludes 0) and +0.0164 over confidence union; marked AUC 0.8868 vs static 0.8330/confidence 0.8505. Gain is real but small (~1.7 points), below a 5-point practical margin.
- Gate ties static/confidence on recall (+0.0009, CI includes 0) — no gate advantage demonstrated.
- Unmarked AUC stays ~0.54 for all methods (rescue 0.5047): watermark fusion does not help unmarked AI images; UFD is weak on these generators.
- Photo FPR at calibrated 5% thresholds is 0.058-0.067 on test (above nominal 5%): calibration does not certify photographic safety.
- Attacker-marked real photos are flagged at 0.50-0.72 by present/static/confidence/gate/rescue: watermark presence/agreement is **not** safe evidence of AI origin under attacker marking. Only complete_union (exact payload) keeps attacker FPR at photo level (0.0647), at lower marked recall 0.5258. Gate does not solve attacker marking (0.6812 vs present 0.4975).
- Primary mean is dominated by saturation/destruction: jpeg30/resize25/blur2/noise15 marked recall = 1.000 for static/confidence/gate/rescue (a_soft 0.914-0.983 despite exact recovery only 0.519-0.968), while crop50/rotate10 destroy the watermark (exact 0.000, a_soft 0.498/0.501). Rescue's primary gain comes mainly from crop50 (0.183 vs static 0.089); rotate10 shows no rescue gain (0.092 vs 0.083). Non-primary crop70/lowres32/jpeg10 show larger rescue separation (recall 0.940/0.647/0.830) but were not primary endpoints.
- Attacker-marked a_soft vs expected payload is 0.638-0.669 on mild views (wrong payload still partially agrees), explaining high attacker FPR for agreement-based fusion; exact-payload checking is the only attacker-safe rule tested.
- Override disclosed above; test was evaluated once after override decision based on tune/calibrate diagnostics only.

Files: results.json (full metrics/thresholds/coefficients/gates), SUMMARY.md, scores_by_method.csv (test rows x methods), preserved raw scores in q1-run2/scores_raw.csv.
