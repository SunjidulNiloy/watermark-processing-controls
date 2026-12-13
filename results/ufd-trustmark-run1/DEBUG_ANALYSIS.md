# UFD + TrustMark run1 — debug analysis

**Status: exploratory offline reanalysis.** All numbers below are recomputed from the
preserved run1 `scores_raw.csv` (18,000 rows; fit/tune/calibrate/test =
436+443 / 297+286 / 315+318 / 452+453 real+AI sources). Fitting used the fit split,
tuning the tune split, thresholds the calibrate-split real sources only — but the
test split was reused repeatedly for diagnosis, so **nothing here is a lockbox
result**. Run2 needs a fresh seed/lockbox. Full machine-readable numbers:
`corrected_offline_results.json` in this directory.

## Verdict in one paragraph

Run1 has three independent defects, none of them a sign flip. (1) The primary
"any-view max" aggregation is dominated by the lowres32 view, where UFD scores
real COCO images *higher* than AI images (AUC 0.345), dragging any-view UFD AUC to
0.370 even though identity-view AUC is 0.597. (2) Gate v2 and rescue mix score
scales: on real images (agreement ≈ 0.5) the gate returns the raw UFD logit
(any-view median +0.97, calibration threshold 5.190, inflated by lowres32), while
on marked images it returns the static-fusion logit (median 4.995, max 5.499) —
so most marked images cannot cross a threshold set by real lowres logits. Rescue
has the same disease: `zp + 16·p_rescue` adds ≈ +9.0 to real images too
(p_rescue median 0.562 on real), giving a calibration threshold of 14.184 that
marked images (median 12.992) mostly miss. (3) The watermark signal is binary,
not graded: TrustMark Q + BCH_5 either recovers the payload exactly
(identity/crop80: 100% of test marked; jpeg50: 87.2%) or returns nothing
(agreement forced to 0.5; lowres32: 0% exact). With a binary signal there is no
headroom for a reliability gate or rescue to beat static fusion / confidence
union / complete-message union — corrected versions merely tie them at the
ceiling. Separately, UFD itself is weak on this cohort (identity AUC 0.597;
Midjourney 0.501, SD3 0.562, DALL-E 3 0.566, SDXL 0.610, SD2.1 0.757) and the run
log shows an open_clip QuickGELU mismatch warning, so the detector pipeline also
needs fixing before any "strong detector" claim.

## 1. UFD: direction is right, lowres32 + any-view max is the killer

Per-view AUC (unmarked AI vs real), test split:

| View | AUC unmarked | AUC marked | Real median zp | AI-unmarked median zp | Real frac zp>0 | AI frac zp>0 |
|---|---:|---:|---:|---:|---:|---:|
| identity | 0.5968 | 0.6104 | −5.92 | −4.82 | 0.0465 | 0.0861 |
| jpeg50 | 0.5643 | 0.5722 | −4.55 | −3.79 | 0.0841 | 0.1192 |
| crop80 | 0.5697 | 0.5854 | −5.10 | −4.16 | 0.0642 | 0.0905 |
| lowres32 | 0.3451 | 0.3533 | +0.90 | −0.21 | 0.6748 | 0.4481 |

Identity AUC is > 0.5 in every split (fit 0.5755, tune 0.5907, calibrate 0.5415,
test 0.5968) and SD2.1 identity AUC is 0.7565, so the logit sign/labels are not
flipped; the detector is simply weak on modern generators vs COCO reals.
Downscaling to 32×32 and upscaling shifts real images strongly towards "fake"
(real median zp −5.92 → +0.90) but AI images much less (−4.82 → −0.21): blur/
upscale artefacts apparently look like the GAN-era artefacts the probe was trained
on, and COCO photos have more high-frequency content to lose than already-smooth
synthetic images. (Mechanism is inference; the shift itself is measured.)

Any-view max then selects lowres32 for 424/452 real test sources (93.8%) and
365/453 unmarked AI sources (80.6%), so the "any-view" score is effectively the
lowres score. Aggregation comparison (test, UFD only):

| Aggregation | AUC unmarked | AUC marked | Real median | AI-unmarked median |
|---|---:|---:|---:|---:|
| max over all 4 views (run1 primary) | 0.3699 | 0.3818 | +0.97 | −0.03 |
| mean over all 4 views | 0.5365 | 0.5508 | −3.65 | −3.15 |
| max over identity/jpeg50/crop80 | 0.5784 | 0.5894 | −3.92 | −2.91 |
| mean over identity/jpeg50/crop80 | 0.5846 | 0.5974 | −5.29 | −4.17 |
| identity only | 0.5968 | 0.6104 | −5.92 | −4.82 |
| min over all 4 views | 0.5822 | 0.5928 | −6.37 | −5.28 |

Per-generator identity AUC (test, unmarked vs real): SD2.1 0.7565 (n=84),
SDXL 0.6104 (92), DALL-E 3 0.5661 (94), SD3 0.5615 (95), Midjourney 0.5009 (88).
Lowres32 per-generator AUCs are all < 0.41 (SD3 0.2554). Watermarking itself
shifts zp up slightly (paired marked−unmarked mean +0.178 identity, +0.100
jpeg50, +0.205 crop80, +0.067 lowres32), which is why marked AUCs sit ~0.01
above unmarked — a small detector-visible watermark artefact, worth reporting,
not a detection result.

Pipeline deviations that may further depress UFD (fix and re-measure in run2;
do not assume they explain the weakness):

- Run log warning: `QuickGELU mismatch between final model config
  (quick_gelu=False) and pretrained tag 'openai' (quick_gelu=True)`. OpenAI CLIP
  ViT-L/14 uses QuickGELU; the run used plain GELU. Use the open_clip
  `ViT-L-14-quickgelu` config (or official `clip` package) so the backbone
  matches the weights the fc probe was trained on.
- Images were centre-cropped square and resized to 256×256 (bilinear) before
  open_clip preprocessing (resize 224 bicubic + centre crop). Official UFD
  evaluation feeds original images to CLIP preprocessing. The extra crop/resize
  is a documented deviation; run2 should score the detector on the original
  geometry (watermark arm geometry can stay 256×256, but then marked/unmarked
  detector inputs differ in geometry — better: apply views at native resolution
  and let each model do its own preprocessing).
- Feature normalisation was not checked against the official code path
  (`encode_image` unnormalised features into the fc probe). Verify against
  Yuheng-Li/UniversalFakeDetect `validate.py` at the pinned commit and add a
  unit check on a known real/fake pair with expected score ordering.

Even with those fixed, expect UFD to remain weak on Midjourney/SD3/DALL-E 3-class
generators: identity AUC ≈ 0.50–0.57 here is consistent with a ProGAN-trained
2023 probe on 2024+ generators. If the paper needs a "strong detector" arm, add a
modern detector (e.g. a GenImage-trained or DINOv2-feature probe, B-Free, or
similar with official weights) rather than relying on UFD alone; keep UFD as the
historical baseline. Do not tune the detector on this cohort and still call it
zero-shot.

## 2. Agreement is binary: static AUC 1.0 is a ceiling artefact

Test-split marked-arm agreement: identity mean 1.000, frac a=1 is 1.000;
crop80 identical; jpeg50 mean 0.937, frac a=1 is 0.872, frac a=0.5 is 0.126;
lowres32 mean 0.501, exact rate 0.000. Real and unmarked arms: mean ≈ 0.500,
frac a=0.5 ≈ 0.97, exact rate 0.000 in every view. Exact-recovery rates are
stable across splits (jpeg50: fit 0.894, tune 0.881, calibrate 0.877, test
0.872; identity/crop80 ≥ 0.998 everywhere; lowres32 0 everywhere).

Why: agreement is computed from the *decoded secret string* returned by
TrustMark's public API after BCH_5 error correction. Either correction succeeds
and the string is exact (a = 1), or decoding fails and the script substitutes
a = 0.5. There is almost no graded middle (jpeg50 marked has essentially two
values: 1.0 and 0.5). Static fusion therefore learns "a = 1 ⇒ AI" and separates
marked from real perfectly whenever any view recovers the payload — hence AUC
1.0000 and recall 1.0000, which say nothing about fusion quality. The only
regimes with any headroom are jpeg50 decode failures (12.8% of marked) and
lowres32 (100% failure, a = 0.5, no watermark information at all). In both, the
gate/rescue have no graded decoder signal to exploit — only the weak zp.

Consequence: with this signal, gate/rescue **cannot** beat static/confidence/
complete-message baselines; at best they tie. A Q1-grade claim needs a graded
reliability signal and attacks in the partial-recovery regime (see §4).

## 3. Gate/rescue scale mismatch (exact mechanism)

Any-view score distributions, test split (from `scores_by_method.csv`):

| Method | Real median / p95 | Marked median / p5–p95 | Cal. thr @5% | Marked recall @cal5% |
|---|---|---|---:|---:|
| ufd_only | 0.972 / 5.084 | 0.073 / −3.703–3.814 | 5.190 | 0.0199 |
| static_fusion | 0.464 / 0.691 | 4.995 / 4.756–5.276 | 0.726 | 1.0000 |
| confidence_union | 1.003 / 5.170 | 13.004 / 8.241–18.614 | 5.190 | 0.9978 |
| complete_message_union | 0.726 / 0.994 | 2.000 / 2.000–2.000 | 0.994 | 1.0000 |
| gate_v2 (original) | 0.976 / 5.084 | 4.995 / 4.756–5.282 | 5.190 | 0.1258 |
| rescue (original) | 9.970 / 14.078 | 12.992 / 8.370–18.538 | 14.184 | 0.3620 |

- Gate: real a ≈ 0.5 ⇒ w ≈ 0 ⇒ score = raw zp, whose any-view max is the
  lowres-inflated logit (threshold 5.190). Marked a = 1 ⇒ w = 1 ⇒ score =
  static logit, which the L2-regularised, under-trained (300 epochs) logistic
  caps near 5 (median 4.995, max 5.499). Two different scales share one
  threshold; 87.4% of marked images fall below it despite AUC 0.9455. The tune
  split already showed this (tune TPR@5% = 0.1503) and the script proceeded
  anyway — run2 must hard-fail on such sanity checks.
- Rescue: p_rescue median is 0.562 on real/unmarked and 0.997 on marked
  identity, so `zp + 16·p_rescue` adds ≈ +9.0 to negatives and ≈ +16.0 to
  positives; the calibration threshold (14.184) sits above the marked median
  (12.992). Tune TPR@5% was 0.3357 — again visible before test.
- Confidence union works only because its correction is exactly 0 on real
  (a = 0.5) and +16 on marked: it is a binary exact-payload detector in
  disguise, same as complete-message union.

### Corrected offline variants (exploratory; thresholds from calibrate real)

Definitions: p_passive = Platt(zp) fit on fit split; F = run1 static fusion;
gate_prob = (1−w)·p_passive + w·F; gate_logit_cal = (1−w)·logit(p_passive) +
w·logit(F); rescue_centered = logit(p_passive) + B·(p_rescue − p0),
p0 = 0.5628 (mean p_rescue on fit real); rescue_noisyor = 1−(1−p_passive)
(1−p_rescue); rescue_max_prob = max(p_passive, p_rescue). δ/γ and B tuned on
the tune split per aggregation (all chose δ=0.3, γ=4 and B=16 except where
noted in JSON). Marked recall @cal5% / marked AUC / unmarked AUC / test photo
FPR@cal5%:

| Aggregation | Method | Marked AUC | Marked R@5% | Unmarked AUC | Photo FPR |
|---|---|---:|---:|---:|---:|
| identity | ufd_only | 0.6104 | 0.0640 | 0.5968 | 0.0332 |
| identity | static / gate_prob / gate_logit_cal / rescue_centered / noisyor / max_prob | 1.0000 | 1.0000 | 0.589–0.597 | 0.020–0.033 |
| identity | gate_v2 original | 0.9956 | 1.0000 | 0.5974 | 0.0332 |
| identity | rescue original B16 | 0.9633 | 0.7130 | 0.5978 | 0.0332 |
| jpeg50 | static | 0.9437 | 0.8786 | 0.5579 | 0.0487 |
| jpeg50 | gate_prob / gate_logit_cal | 0.9443 | 0.8786 | 0.5643 | 0.0553 |
| jpeg50 | rescue_centered / noisyor / max_prob | 0.9430–0.9434 | 0.8786 | 0.557–0.560 | 0.044–0.058 |
| jpeg50 | rescue original | 0.9055 | 0.6490 | 0.5637 | 0.0509 |
| lowres32 | all methods | 0.353–0.369 | 0.011–0.038 | 0.345–0.352 | 0.044–0.055 |
| max_no_lowres | static / corrected gate / corrected rescue | 1.0000 | 1.0000 | 0.566–0.578 | 0.040–0.051 |
| max_no_lowres | gate_v2 original | 0.9915 | 1.0000 | 0.5770 | 0.0465 |
| max_no_lowres | rescue original | 0.9580 | 0.7483 | 0.5776 | 0.0420 |
| max_all (run1 agg.) | gate_prob / gate_logit_cal / rescue_centered / noisyor / max_prob | 1.0000 | 1.0000 | 0.370–0.377 | 0.042–0.051 |
| max_all (run1 agg.) | gate_v2 original | 0.9455 | 0.1258 | 0.3708 | 0.0420 |
| max_all (run1 agg.) | rescue original | 0.7809 | 0.3620 | 0.3720 | 0.0420 |
| mean_hard (jpeg50+lowres32) | static | 0.9371 | 0.8764 | 0.4639 | 0.0442 |
| mean_hard | gate_prob | 0.9373 | 0.8786 | 0.4624 | 0.0442 |
| mean_hard | rescue_centered (B=1) / noisyor / max_prob | 0.9360–0.9365 | 0.8764 | 0.461–0.462 | 0.044–0.049 |
| mean_hard | gate_v2 original / rescue original | 0.8785 / 0.7904 | 0.4238 / 0.3311 | 0.458 / 0.461 | 0.0398 / 0.0420 |

Reading: probability-space gating and centred/bounded rescue fully repair the
scale mismatch (marked recall 0.1258 → 1.0000 and 0.3620 → 1.0000 under the
run1 aggregation; jpeg50 0.8786 = the exact-recovery ceiling 0.872 + zp
rescues). But they only **tie** static fusion and the binary unions everywhere,
because the signal is binary. Unmarked AUC is unchanged by fusion (≈ UFD AUC
for that aggregation), as expected. Note p_passive is poorly calibrated in
absolute terms (median ≈ 0.66 for every arm/view, because Platt was fit on the
2:1 AI:real fit mixture across all views including lowres); it works here only
as a monotone rescaling. Run2 should calibrate zp per view on real-vs-unmarked
fit data, or z-score zp by fit-real view statistics.

## 4. What must change for run2

Protocol / aggregation:

1. **Per-view primary evaluation.** Report each attack/view separately at
   matched FPR; drop any-view max as the primary endpoint (it silently becomes
   "worst view for real images"). If a multi-view score is needed, pre-register
   mean of per-view calibrated probabilities, never max of raw logits.
2. **Fresh lockbox**: new seed and, ideally, new sources (different Defactify
   shard/split or GenImage) since run1 test was used for diagnosis. Pre-register
   methods, aggregations, thresholds and the primary comparison before scoring.
3. **Sanity gates in-script**: abort if tune TPR@5% for a proposed method is
   below the static baseline, if identity UFD AUC < 0.55, or if calibration
   threshold exceeds the marked median score. Run1's log contained all three
   warnings and continued.
4. Larger calibrate/test real counts for 1% FPR (315/452 gives ±~0.9pp Wilson
   width at 5% and very coarse 1% thresholds); photographic-safety claims need
   the ~1,000-source lockbox already scoped in the Q1 plan.

Detector:

5. Fix QuickGELU (`ViT-L-14-quickgelu`), match official UFD preprocessing and
   feature handling, verify with a known-ordering unit check.
6. Add a modern strong detector arm with official weights; keep UFD as
   historical baseline. Report per-generator AUCs; do not pool away
   Midjourney/SD3-class failure.

Watermark signal / attacks (the core redesign):

7. **Extract graded decoder signal**: raw 100-bit soft outputs / per-bit
   log-likelihoods from TrustMark decoder internals (before BCH), giving soft
   agreement and a reliability statistic (e.g. mean |bit logit|, margin to BCH
   correction radius). The public-API secret string cannot support a
   reliability gate.
8. **Partial-recovery attack suite**: sweep strengths so exact recovery sits
   roughly in 20–80% per attack — e.g. JPEG quality 90/70/50/30/10, resize
   factors 0.75/0.5/0.25 (not only 32×32), crop 90/70/50% with and without
   resize-back, Gaussian blur σ sweep, noise, brightness/contrast, rotation,
   TrustMark-RM removal, and a regeneration/diffusion-purification attack
   (WAVES-style). Identity/crop80 (100% recovery) and lowres32 (0%) are
   ceiling/floor controls only.
9. Consider a weaker watermark operating point (TrustMark B/C variant or
   reduced embedding strength if exposed) so graded degradation exists at
   realistic edit strengths; report PSNR/SSIM so the operating point is honest.
10. Include attacker-marked real images (watermark on real photos) and
    wrong-payload marks: a binary exact-payload rule flags those as AI, which
    is exactly where a reliability-gated fusion should win on photo FPR if the
    method has real value. Without this arm the paper's safety claim is untested.

Fusion definitions:

11. Gate and rescue in probability space only (gate_prob / rescue_centered /
    noisy-or above), with per-view calibrated p_passive. Never add a bounded
    probability to an unbounded logit, and never interpolate between raw zp
    and a regularised fusion logit.
12. Fit static/rescue with proper convergence (more epochs / closed-form IRLS,
    report coefficients); cap logit outputs explicitly if used.

## Bottom line for the paper

Run1 validly establishes: (a) UFD is weak on this modern-generator cohort
(identity AUC 0.597, per-generator 0.50–0.76) once the lowres/any-view artefact
is removed; (b) TrustMark Q BCH_5 exact recovery is 100% identity/crop80,
87.2% jpeg50, 0% lowres32 on test; (c) binary exact-payload rules saturate
marked detection under mild edits. It does **not** establish any gate/rescue
advantage — corrected fusions tie static fusion at the binary ceiling, and the
original gate/rescue numbers (recall 0.1258 / 0.3620) are scale-mismatch
artefacts that must not be reported as method performance. The Q1 claim, if it
exists, lives in the partial-recovery regime with soft decoder reliability and
attacker-marked controls; run2 must be designed there, on a fresh lockbox.
