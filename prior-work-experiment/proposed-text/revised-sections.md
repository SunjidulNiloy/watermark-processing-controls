# Proposed revised draft sections (separate; do not overwrite full-paper.docx)

## Title direction
Reliability-Gated Watermark Fusion for Marked AI Images: Matched Real Edits and Harm-Constrained Rescue

## Abstract skeleton (fill only verified lockbox numbers)
Passive detectors and watermark decoders fail differently under editing. We study whether watermark evidence can rescue marked AI images without harming unmarked images or photographs. A reliability gate admits decoder evidence only outside a dead zone around chance; a bounded positive-only rescue is fitted on paired marked/unmarked sources with an unmarked-harm penalty. Matched real edits separate edit effects from detector shortcuts. On [locked cohort], rescue changed marked recall from [x] to [y] at photographic source FPR [z], while unmarked recall was [u]. The gain over tuned confidence union was [g, CI], [below/above] the pre-stated practical margin. Photographic risk was [certified/not certified]. The method is a marked-image rescue and diagnostic protocol, not a general detector improvement.

## Introduction contributions
1. Dead-zone reliability gate with exact passive fallback.
2. Bounded positive-only rescue with unmarked-harm penalty.
3. Matched real-edit diagnostic with source-level controls.
4. Separated marked/unmarked/photo reporting at matched operating points.

## Related work rule
Label every comparator exact / official inference / faithful reimplementation / analogue / reviewed only. Never imply DeepFakeBuster, AdvMark, ConMark, ImageDetectBench or full WAVES were run unless they were.

## Method required fixes
Publish ψγ closed form or replace gate with implemented hard/logistic rule and rerun. Define threat model: editing, removal, regeneration, forgery/spoofing, adaptive attack; public payload recovery is not authentication.

## Experiments required table
Rows: passive, UFD, B-Free, static, hard gate, entropy, confidence union, complete-message union, full logistic, gate, rescue, UFD+rescue. Columns: AUC, TPR@1%/5% FPR, marked/unmarked recall, photo source FPR, coverage, runtime, CIs, status.

## Discussion/limitations
Weak-detector scope, unmarked failure, practical-margin verdict, photo-risk verdict, public payload, retrospective evaluation, generator/edit scope, licensing/reproducibility.

## Reproducibility
Repo SHA, configs, split IDs, per-source scores, environment, seeds, data licences/reacquisition, AI-use disclosure per venue, author contributions/ORCID to confirm.
