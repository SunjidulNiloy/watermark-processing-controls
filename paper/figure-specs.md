# Figure specifications (data in figure-data/*.csv, generated from results.json)

## Fig. 1 — Pipeline (schematic, no data)
Image → arms (real / attacker-marked / unmarked / marked) → edit view → [UFD probe → per-view Platt → p_passive] + [TrustMark decoder → 100 pre-BCH logits → a_soft + decoder features] → seven probability-space rules → per-view cal5% threshold → separated arm reporting. Annotate: attacker arm never fitted; test evaluated once; override disclosed. Verify every label against paper.md §4–5 before submission (prior Fig.1 consistency check was never completed — do not reuse old figure).

## Fig. 2 — Primary endpoint frontier
Data: `figure-data/fig_primary_endpoint.csv`.
Scatter: x = attacker FPR@cal5%, y = marked recall@cal5%, one point per method, labelled; secondary marker edge for photo FPR. Message: rescue top-right (best recall, worst attacker), complete union bottom-left safe point, gate dominated. Add nominal 5% vertical reference for photo FPR in caption, not as attacker target.

## Fig. 3 — Per-view marked recall by regime
Data: `figure-data/fig_per_view.csv` (marked_recall_cal_fpr05).
Grouped bars or lines over views ordered identity, jpeg70/50/30/10, resize50/25, crop70/50, blur2, noise15, rotate10, lowres32; methods static/confidence/gate/rescue/complete. Shade primary views. Message: saturation → partial destruction (rescue separation) → destruction collapse.

## Fig. 4 — Recovery decoupling
Data: `figure-data/fig_recovery.csv` (arm=ai_marked; also real_attacker_marked a_soft).
Dual series per view: exact_rate vs mean_a_soft (marked), plus attacker mean_a_soft. Message: soft signal survives exact failure; wrong payload still partially agrees (0.638–0.669 mild views).

## Fig. 5 — Bootstrap differences (forest plot)
Data: `figure-data/fig_bootstrap_differences.csv`.
Points + 95% CI for rescue−static, rescue−confidence, gate−static, gate−confidence; zero line; annotate 5-point practical margin reference. Exclude gate−UFD (scale) or inset. Message: rescue real but small; gate null.

## Fig. 6 — Per-generator marked recall
Data: `figure-data/fig_per_generator_primary.csv`.
Grouped bars by generator for UFD/static/gate/rescue. Message: rescue leads each generator; passive weakest on newest generators.

## Not plotted (no data — do not fabricate)
ROC curves (need per-source scores_by_method.csv — can be generated from preserved scores, label test-ROC descriptive), failure-case image panel (needs licence-cleared example images), runtime chart (not measured), calibration diagram (not computed). Each is a checklist item if the venue expects it.
