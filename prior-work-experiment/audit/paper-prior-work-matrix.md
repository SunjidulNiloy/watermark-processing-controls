# Prior-Work Audit and Comparison Protocol

**Paper audited:** “Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection”  
**Source file:** `files/paper-methodology/full-paper.docx`  
**Scope of this audit:** all 40 numbered references, every prior-work method named in the text, and the paper’s internal baselines. The paper itself was not edited.

> **Evidence rule.** Classifications below are based only on what `full-paper.docx` states was run, used, adopted, or reviewed. They are not based on external knowledge of whether code or weights exist. Where the protocol proposes “official inference” or “faithful reimplementation,” that category is provisional until code, weights, licence, version, and preprocessing are verified and frozen before any test data are scored. A method must never be described in the paper as “compared with” if only an analogue, a design idea, or a literature summary was used.

---

## 1. Executive finding

The manuscript’s direct prior-work comparison is much narrower than its literature review.

- The only published detector clearly reported as run on the study’s own images is **UniversalFakeDetect [3]**: AUC 0.919 and recall 0.632 on the same unmarked identity images where the study’s ResNet/CLIP probes reach AUC 0.628/0.646 (§§I, II.B.2, II.F.2, III, IV.2).
- **TrustMark [15]** and the classical **DWT–DCT family [14]** are not external comparators in the usual sense; they are components of the proposed system and are experimentally exercised as such.
- A **Stable Signature [17]** check was apparently run, but only as an unreported diagnostic that feeds no decision (§3.3). It therefore cannot support a comparative claim until its data, configuration, and numbers are reported.
- **DeepFakeBuster [5]** is represented only by an internal analogue, the tuned confidence union. That analogue weights watermark evidence against one passive detector; DeepFakeBuster weights several heterogeneous passive detectors against each other. The two are related, not equivalent.
- **AdvMark [6]** and **ConMark [32]** are discussed narratively, not run. ConMark is explicitly based only on the publisher’s summary (§II.D.3 and reference [32]).
- **WAVES [2]**, **Neyman–Pearson classification [7]**, **Learn then Test [21]**, selective-classification work [19], [33], and bootstrap inference [20] supply evaluation or decision principles. They are not beaten or outperformed; they are tools or framing.
- The remaining watermarking, detection, attack, dataset, and transparency references are reviewed only, used as data/component sources, or represented partially by an analogue.

Section IV.2 is broadly honest about this — “where a previous paper's own model was run … the comparison is direct; where not, this study is compared with the baseline its method replaces” — but a defensible revision should make that distinction row by row, method by method, rather than leaving the reader to infer it.

### 1.1 Primary-classification counts

Each reference is counted once by its **primary** role. Secondary roles are shown in the matrix and do not change the count.

| Primary classification | Count | References |
|---|---:|---|
| Already experimentally tested | 2 | [3], [17] |
| Used as component | 13 | [8]–[16], [22]–[25] |
| Evaluation principle | 6 | [2], [7], [20], [21], [33], [34] |
| Baseline analogue | 2 | [5], [19] |
| Reviewed only | 17 | [1], [4], [6], [18], [26]–[32], [35]–[40] |
| **Total** | **40** | **[1]–[40]** |

Two component references, [14] and [15], are also experimentally tested as parts of the system. They are counted as components because that is their primary role; the matrix marks the secondary “tested” role explicitly.

### 1.2 Classification definitions

| Code | Classification | Meaning in this audit |
|---|---|---|
| **T** | Already experimentally tested | The prior method/model itself was run on study images and a result is stated, or — for [17] only — a check is stated to exist but its numbers are not reported. |
| **C** | Used as component | The reference supplies a dataset, backbone, watermark, code, generator, sampler, or other building block inside the study pipeline. |
| **E** | Evaluation principle | The reference supplies a calibration, risk-control, abstention, benchmark, or uncertainty principle adopted by the study. |
| **R** | Reviewed only | Discussed in related work or framing, with no run, component use, adopted evaluation rule, or direct analogue sufficient to support a performance comparison. |
| **A** | Baseline analogue | An internal baseline imitates the prior idea in a different setting. It can support a claim about the analogue only, not about the named prior method. |

---

## 2. Complete 40-reference matrix

“Proposed comparison category” uses the five categories defined in §5.1: **Exact reproduction**, **Official inference**, **Faithful reimplementation**, **Analogue**, or **Infeasible** (for the stated common-set purpose). “Infeasible” does not mean the work is unimportant; it means it cannot fairly be entered as a same-images competitor without changing the task, modality, embedder access, or evidence base.

| Ref. | Prior work / method | Where used in paper | Primary → secondary class | What the paper actually did | Claim limit / what was not done | Proposed comparison category |
|---:|---|---|---|---|---|---|
| [1] | Wang et al. — CNN-generated-image fingerprints / cross-generator classifier | §II.B.1; §III motivation | **R** | Reviewed as early artefact detection; editing fragility motivates matched edits. | Wang’s detector was not run; the ResNet/CLIP probes are not Wang’s method. No performance comparison is supported. | **Official inference** if released weights/preprocessing verify; otherwise **Faithful reimplementation** by retraining under the published recipe on a declared training set. |
| [2] | An et al. — WAVES watermark-robustness benchmark | §II.C.2; §III; §IV.2 | **E** → R | Adopted two principles: TPR at low FPR and comparison at matched operating points rather than equal theoretical thresholds. | The WAVES benchmark/protocol was not run as a benchmark. JPEG/crop/low-resolution edits do not by themselves equal WAVES coverage, especially regeneration/adaptive attacks. | **Faithful reimplementation** of the protocol (or official code if verified) as a secondary external benchmark arm; not a detector competitor. |
| [3] | Ojha et al. — UniversalFakeDetect (frozen CLIP + linear probe) | §I; §II.B.2; §II.F.2; §III; §IV.2 | **T** → C (design) | Published model run on the same unmarked identity images: AUC 0.919, recall 0.632, vs study probes 0.628/0.646. Frozen-feature probe design also adopted for the study’s own weak probes. | Direct comparison is limited to unmarked identity images as reported. It does not yet show UFD under matched edits, marked images, rescue fusion, low-FPR calibration, or source-level any-view risk. The study probe must not be called UniversalFakeDetect. | **Official inference**, extended to every arm/view. **Exact reproduction** only if original weights, preprocessing, image manifest, and split are recovered and hashed. |
| [4] | Guo et al. — ImageDetectBench (passive vs watermark detection) | §II.C.1; §II.E.2 | **R** → E | Reviewed for caption pairing, separate passive/watermark tasks, runtime, and theoretical-vs-measured false-match distinction. | Benchmark was not run; its datasets/perturbations/runtime protocol were not reproduced. Caption pairing is not the paper’s matched-edit diagnostic. | **Faithful reimplementation** of protocol, or **Official inference**/official benchmark code if verified; secondary external arm. |
| [5] | Patil et al. — DeepFakeBuster confidence-calibrated adaptive ensemble | §II.D.2; §II.F.2; §III; §IV.2 | **A** → R | Represented by the tuned confidence union: bounded positive correction from watermark agreement × stability. Rescue beats that analogue by 0.0233 on frozen confirmation, below the 0.05 practical target. | DeepFakeBuster itself was not run. The analogue changes both inputs and weighting target (watermark-vs-passive, not passive-vs-passive), so “beats DeepFakeBuster” is not supported. | **Faithful reimplementation** of the heterogeneous passive ensemble; **Official inference** only if all member detectors, weights, and calibration verify. Keep tuned confidence union as a separate analogue row. |
| [6] | Wu et al. — AdvMark (train watermark to help fixed detector) | §II.D.3; §II.F.2; §III; §IV.2 | **R** | Reviewed as the opposite architectural route: retrain embedder/decoder so the mark does not harm the detector. | AdvMark was not run, retrained, or approximated by an internal baseline. No numerical comparison is supported. Because it changes the embedder, any future comparison is system-level, not decision-layer-only. | **Faithful reimplementation** (retraining) or **Official inference** if complete released system verifies; matched payload, image quality, detector, and calibration required. |
| [7] | Tong et al. — Neyman–Pearson classification / NP-ROC | §II.D.5; §3.1 | **E** | Adopted separation of score fitting from operating-point choice controlling photographic type-I error. | This is a statistical principle, not a competing detector. The paper should not imply a full NP guarantee unless the implemented calibration actually satisfies the stated assumptions and finite-sample rule. | **Faithful reimplementation** as a calibration procedure applied identically to every score; report as method of thresholding, not as a baseline system. |
| [8] | Lin et al. — Microsoft COCO | §3.2; confirmation/risk layers | **C** | Photograph source for training/validation/test, frozen confirmation, and independent photographic risk check. | COCO is data, not a method competitor. Collection/source bias and format differences remain possible shortcuts, as the paper notes. | Component/dataset reuse with source manifest and hashes; no competitor category. Replacement photographic collections are required for external validity. |
| [9] | Wang et al. — DiffusionDB | §3.2 | **C** | Stable Diffusion image source. | Labels record provenance, not a certified generator version. Not a detector/watermark comparator. | Component/dataset reuse with provenance manifest. |
| [10] | ehristoforu — DALL·E 3 images archive | §3.2 | **C** | Archive-labelled DALL·E 3 image source. | Archive/file-name selection is not random sampling and does not prove exact generator version. | Component/dataset reuse; treat generator label as archive label in all strata. |
| [11] | Sharma — Midjourney image release | §3.2 | **C** | Midjourney-labelled test-only source. | Test-only, archive-labelled; cannot support training-generalisation claims for Midjourney. | Component/dataset reuse; keep as held-out generator stratum. |
| [12] | He et al. — ResNet-18 | §3.3 | **C** → T (as probe backbone) | Frozen 512-d embedding extractor; logistic probe fitted on top. | ResNet-18 itself is not the prior detector being beaten. Results are for frozen ResNet features + study probe + study data. | **Official inference** as a component/backbone; version and preprocessing frozen. |
| [13] | Radford et al. — CLIP ViT-B/32 | §3.3 | **C** → T (as probe backbone) | Frozen OpenCLIP embedding extractor; logistic probe fitted on top. | The study CLIP probe is not UniversalFakeDetect and must not inherit its performance or name. | **Official inference** as a component/backbone; exact checkpoint/preprocessing frozen. |
| [14] | Al-Haj — combined DWT–DCT watermarking | §II.A.1; §3.3 | **C** → T | Classical contrasting mark implemented with Haar DWT, 8×8 LL blocks, coefficient pair (3,2)/(2,3), push ±12, 16-bit message repeated across blocks, median decoding, 13/16 match rule. | The paper’s parameterisation is an adaptation of the family. Unless every embedding parameter is shown to match Al-Haj, do not call it an exact reproduction of [14]. | **Faithful reimplementation** (family-level) already present; label **Analogue/adaptation** in comparison tables if parameter equivalence cannot be documented. |
| [15] | Bui et al. — TrustMark | §II.A.4; §3.3; rescue/confirmation | **C** → T | Primary post-hoc mark: official release v0.9.2, model Q, strength 1.0, 61-bit message (16 registered bits + 45 zeros), BCH_5, strict full-message/ECC/schema match. | TrustMark-alone detection, TrustMark + static fusion, and TrustMark + rescue are different systems and must be reported separately. A recovered public message does not prove issuer or synthetic origin. | **Official inference** as component and as watermark-only baseline; freeze version/model/strength/payload schema. |
| [16] | Bose & Ray-Chaudhuri — BCH codes | §3.3 | **C** | Error-correcting code inside TrustMark configuration. | Foundational coding reference, not a competing image method. | Component; exact code parameters documented. No competitor category. |
| [17] | Fernandez et al. — Stable Signature | §II.A.3; §3.3 | **T** (unreported diagnostic) → R | Separate check scored by bit agreement and exact-message recovery; feeds no decision; numbers not reported. | Because numbers, image provenance, embedder/decoder configuration, and operating point are absent, this is not yet a usable comparison. Decoder-only scoring of images not produced by a Stable-Signature generator is a null test, not a system evaluation. | **Official inference** for decoder/null arm; full system comparison only in a generation arm using a verified fine-tuned latent-diffusion generator. **Infeasible** as a post-hoc embedder on arbitrary common-set images. |
| [18] | Guillaro et al. — bias-free / self-conditioned detector training | §II.B.3; §II.E.2; §3.4 | **R** → A (partial) | Reviewed as closest matched-content training prior work. Paper uses matched marked/unmarked sources and matched edits, but not Guillaro self-conditioning to generate fake training images from real counterparts. | Matched-edit diagnostic and matched rescue fitting are not Guillaro training. No detector trained by their paradigm was evaluated. | **Faithful reimplementation** of training paradigm, or **Official inference** if released detector verifies. Compare both as passive detector and as frozen backbone for the same fusion/rescue. |
| [19] | Geifman & El-Yaniv — SelectiveNet | §II.D.4; §3.5 | **A** → E/R | Selective policy with abstention band is related in purpose; dead-zone gate itself falls back to passive score rather than abstaining. | SelectiveNet’s jointly trained reject option was not implemented. Coverage/risk numbers for the hand-set policy are not SelectiveNet results. | **Faithful reimplementation** if a learned reject head is trained; otherwise keep current policy labelled **Analogue**. Compare at matched coverage and matched selective risk. |
| [20] | Efron — bootstrap | §3.6 | **E** → C (inference tool) | Source-paired bootstrap, 2,000 resamples, all views of a source kept together. | Intervals are conditional on fitted models, gates, thresholds, and source assignments; they exclude model-selection/training uncertainty unless the full pipeline is re-run inside resamples. | **Faithful reimplementation** as inference procedure; extend as specified in §6. |
| [21] | Angelopoulos et al. — Learn then Test | §II.D.5; §3.1; §3.6 | **E** | Framing for simultaneous risk constraints and one-sided upper-limit follow-up check. | The paper’s grid search/bootstrap upper limits should not be presented as a formal Learn-then-Test guarantee unless the exact LTT procedure, calibration split, loss monotonicity, and multiplicity control are implemented and stated. | **Faithful reimplementation** as calibration/risk-control procedure, or downgrade wording to “inspired by.” |
| [22] | Zhu et al. — GenImage | §II.B.4; §3.6 | **C** → R | Reviewed as million-scale benchmark; BigGAN, ADM, and VQDM releases supply AI sources for frozen confirmation. | Using three GenImage generator releases in confirmation is not running the GenImage benchmark or its cross-generator protocol. | Component/dataset reuse for common set; **Faithful reimplementation** of GenImage protocol as secondary external arm. |
| [23] | Rombach et al. — latent diffusion models | §V | **C** | Architecture underlying VAE/denoiser reconstruction study; Realistic Vision V5.1 checkpoint supplies SD1.5-family VAE/denoiser. | Checkpoint-specific reconstruction is not an evaluation of the original LDM paper’s model as a detector/watermark. | Component; freeze checkpoint. No competitor category. |
| [24] | Song et al. — DDIM | §V | **C** | Deterministic sampler, 20 steps, strengths 0.25/0.50 in reconstruction study. | DDIM reconstruction is an attack/edit arm, not SDEdit [40] and not Zhao/UnMarker removal. | Component/attack-arm procedure; freeze steps, strength, guidance, seed, prompt. |
| [25] | Sauer et al. — adversarial diffusion distillation / SD-Turbo | §V | **C** | SD-Turbo images in caption-paired residual study. | Generator component only; residual result does not compare SD-Turbo with other generators as a detection method. | Component/generator stratum; freeze checkpoint and prompts/captions. |
| [26] | Zhu et al. — HiDDeN | §II.A.2 | **R** | Reviewed as first end-to-end learned encoder–decoder watermark. | Not embedded, decoded, fused, or attacked in the study. Robustness claims cannot be transferred to TrustMark/DWT–DCT. | **Official inference** if encoder/decoder weights verify; otherwise **Faithful reimplementation** by retraining with declared distortion layer. Post-hoc common-set arm is feasible. |
| [27] | Tancik et al. — StegaStamp | §II.A.2 | **R** | Reviewed for print-and-rephotograph robustness. | Not run digitally or physically. A digital-only comparison would omit its defining physical channel and must be labelled scope-limited. | **Official inference**/**Faithful reimplementation** for digital arm; physical print-photo arm separate. **Infeasible** to claim full StegaStamp comparison from digital edits alone. |
| [28] | Wen et al. — Tree-Ring watermarks | §II.A.3 | **R** | Reviewed as initial-noise diffusion watermark. | Not generated or decoded. It cannot be embedded post hoc into the common received images. | **Infeasible** on post-hoc common set; **Faithful reimplementation** only in a generation arm controlling diffusion initial noise, with matched prompts/seeds/quality. |
| [29] | Chandra et al. / NIST — synthetic-content transparency overview | §II.A.5 | **R** → E (framing) | Used for limits of watermark proof, issuer authentication, and cooperative-marking assumptions. | Guidance/framing reference, not an algorithm or benchmark. It cannot be outperformed. | **Infeasible** as competitor; retain as claim-boundary reference. |
| [30] | Wang et al. — DIRE diffusion-reconstruction detection | §II.B.1 | **R** | Reviewed as reconstruction-error passive detector. Section V VAE residual is related in spirit but is not DIRE. | DIRE score/model was not run. VAE residual gains must not be labelled DIRE results. | **Official inference** if reconstructor/code verify; otherwise **Faithful reimplementation**. Report compute/runtime because reconstruction is part of the method. |
| [31] | Bird & Lotfi — CIFAKE | §II.B.4 | **R** | Reviewed as paired real/synthetic small-scale testbed. | CIFAKE data/protocol were not used. Its domain and pairing structure differ from the 256×256 matched-edit design. | Secondary external dataset arm only; **Infeasible** as primary common set for the paper’s marked/unmarked/edit claims without a new marking/edit layer, after which it is no longer plain CIFAKE. |
| [32] | Wu et al. — ConMark conditional watermarking | §II.D.3; reference note | **R** | Reviewed from publisher summary only; full text not verified, as paper states. | No implementation detail, optimisation claim, or numerical comparison should rely on the summary. This is the weakest-evidence reference in the set. | **Infeasible** until full text and, if available, code/weights are verified; then **Official inference** or **Faithful reimplementation** as a system-level embedder comparison. |
| [33] | Geifman & El-Yaniv — selective classification for DNNs | §II.D.4 | **E** → A | Coverage–risk framing for abstention on an already trained network. | Current policy is a fixed score band plus message rule, not necessarily their selective-classification procedure. | **Faithful reimplementation** as a post-hoc reject rule on each frozen score; compare coverage–risk curves at matched coverage. |
| [34] | Angelopoulos et al. — Conformal Risk Control | §II.D.5 | **E** → R | Cited as risk-control machinery; paper describes source-maximum/order-statistic calibration as “of exactly this kind.” | CRC itself is not clearly implemented with its calibration set, loss, and guarantee. Wording must distinguish inspiration/analogy from CRC. | **Faithful reimplementation** as calibration procedure if guarantees are claimed; otherwise **Analogue** wording only. |
| [35] | Angelopoulos & Bates — conformal prediction introduction | §II.D.5 | **R** → E (background) | Background reference for conformal machinery. | Tutorial/background, not a competing method and not evidence that conformal guarantees were obtained. | **Infeasible** as competitor; cite only for background or implement a named conformal procedure under [21]/[34]. |
| [36] | Xie et al. — conformal watermark detection for AI text | §II.D.5 | **R** | Reviewed as conformal framework applied to text watermarking. | Different modality; no image method was run or transferred with validation. | **Infeasible** for image common set; **Analogue** principle only if a new image conformal rule is derived and tested. |
| [37] | Sander et al. — Watermark Anything | §II.D.6 | **R** | Reviewed for localised/multiple-message recovery and crop robustness. | Not embedded/decoded; regional reliability is not part of the proposed decoder features. | **Official inference** if embedder/decoder verify; otherwise **Faithful reimplementation**. Match payload, localisation scope, quality, and crop protocol; report global and regional recovery separately. |
| [38] | Zhao et al. — generative-AI watermark removal | §II.E.1 | **R** → A (partial) | Reviewed as regeneration removal. Section V diffusion reconstruction is a related regeneration stress, not the Zhao attack as specified/proved. | No Zhao attack result, removal rate, or quality-matched comparison is reported. | **Official inference**/**Faithful reimplementation** as an attack arm applied identically to every mark; quality-matched and strength-swept. |
| [39] | Kassis & Hengartner — UnMarker | §II.E.1 | **R** | Reviewed as universal defensive-watermark attack. | Not run. Ordinary edits and VAE/DDIM reconstruction do not substitute for UnMarker. | **Official inference** if attack code/access verify; otherwise **Faithful reimplementation** from full specification. Attack arm only. |
| [40] | Meng et al. — SDEdit | §II.E.1 | **R** → A (partial) | Reviewed as diffusion editing/regeneration mechanism. Section V uses DDIM reconstruction strengths, not a documented SDEdit guided-edit protocol. | Do not label Section V as SDEdit. Prompt/stroke guidance and noise-level semantics differ. | **Faithful reimplementation**/**Official inference** as regeneration attack/edit arm with declared noise strength, prompt, guidance, seed, and quality matching. |

---

## 3. Internal baselines and analogues (not numbered prior work)

These internal systems are essential, but they must not be renamed as the prior methods they resemble.

| Internal baseline / variant | What it is | Closest prior work | What comparison it supports | What it does not support |
|---|---|---|---|---|
| Passive-only ResNet probe | Frozen ResNet-18 [12] + study logistic regression | Design family of [3] | Value added by watermark/fusion over the study’s own weak detector | Performance of Wang [1], UFD [3], Guillaro [18], or DIRE [30] |
| Passive-only CLIP probe | Frozen CLIP ViT-B/32 [13] + study logistic regression | Design family of [3] | Same as above for CLIP features | UniversalFakeDetect performance |
| Published UFD model | Prior model run on unmarked identity images | [3] itself | Direct detector-strength gap on that arm | UFD + watermark fusion, edited/marked performance, calibrated low-FPR risk |
| Watermark-only strict match | DWT–DCT 13/16 or TrustMark full ECC/schema/message rule | [14], [15] | Message recovery and false-match behaviour | Synthetic-origin proof for a public message |
| Static fusion | Logistic combination of passive probability and agreement | Generic static fusion; no single reference | Whether gating/rescue improves over simple score combination | Superiority over DeepFakeBuster [5], AdvMark [6], or ConMark [32] |
| Hard gate | Fusion score only if agreement ≥13/16, else passive | Thresholded watermark use | Value of smooth reliability gate over a hard switch | Any named prior fusion method |
| Entropy-weighted fusion | Weight \(1-H_2(a)\) | Generic confidence weighting | Whether distance-from-chance gate beats entropy weighting | DeepFakeBuster’s calibrated ensemble weighting |
| Positive-only gated fusion | \(p+w(a)(F-p)_+\) | Harm-limiting fusion idea | No visual-yes reversal at a shared threshold, by construction | No harm after thresholds are recalibrated to fixed FPR |
| Ordinary full-feature fusion | Unconstrained logistic regression on 11 decoder features + passive logit | Generic learned fusion | Rescue’s gain over unconstrained use of the same features: 0.905 vs 0.807 marked recall | Superiority over external learned fusion systems |
| Tuned confidence union | Bounded correction from \((2a-1)_+\times\) stability, tuned bound | Analogue of [5] | Rescue’s gain over a strong simple confidence rule: 0.0233 | Superiority over DeepFakeBuster itself |
| Complete-message union | Positive if strict native message fully recovers, else passive score | Watermark-or-detector union | Value of partial/decoder-feature evidence beyond exact recovery | Watermark Anything [37], Stable Signature [17], or Tree-Ring [28] performance |
| Selective policy | Marked-AI message rule + abstention band around 0.5 | Analogue/framing from [19], [33] | Coverage–risk trade-off of the study policy | SelectiveNet performance or formal selective-risk guarantee |
| Matched-edit training/control | Same edits on real and synthetic sources; size/source-mass controls | Related to [18], [4], but distinct diagnostic use | Whether detector relies on degradation/edit traces | Guillaro bias-free training performance |
| VAE residual | Mean absolute VAE reconstruction error | Related in spirit to [30] | Whether residual features rescue marked images in Section V design | DIRE performance |
| VAE/DDIM reconstruction | Rebuild marked covers and measure agreement/recovery/quality | Related to [38], [40] | Survival under the study’s reconstruction arms | Zhao removal, UnMarker [39], or SDEdit [40] attack results |

**Naming rule for revision:** every table/figure row should carry one of these labels in the row name or a “comparison type” column: *published model run here*, *component*, *internal baseline*, *analogue of [x]*, *protocol adopted from [x]*, or *literature only*. A reader should never need the audit to discover which is which.

---

## 4. What a complete comparison must prove

The protocol below is organised around claims, not around running every cited paper for its own sake. Datasets, tutorials, guidance documents, and statistical principles are not forced into a leaderboard.

### 4.1 Primary claim family

Pre-register one primary endpoint and a small gated family of secondary endpoints before scoring the lockbox.

**Recommended primary endpoint**

> Difference in **marked-AI source-level recall** between the frozen rescue system and the strongest pre-declared comparator, at a threshold calibrated on separate photographic sources to a target **any-view source FPR** (primary target 1% if sample size permits; 5% retained as the paper’s legacy operating point), averaged with equal weight over pre-declared generator strata and primary edit views.

Why source-level any-view FPR: the paper’s photographic risk check already counts a source as an alarm if any view fires. Row-level FPR alone understates deployment risk when several views/edits of one photograph are scored.

**Required harm / safety endpoints**

1. **Unmarked-AI recall difference** vs passive-only and vs each comparator at the same calibrated operating point. Pre-declare a non-inferiority margin, e.g. no more than 0.01 or 0.02 absolute loss; do not choose the margin after seeing results.
2. **Photographic source FPR** on untouched lockbox photographs, with one-sided upper confidence limit compared with the target. Certification language only if the upper limit is below target.
3. **Opposite-message and attacker-marked photograph FPR.** A public-message system must measure what happens when a real photograph carries the queried message or a wrong message.
4. **Edited-real vs clean-real FPR gap**, per edit and pooled. Pooled passing must not hide per-edit failure, as the paper already warns.
5. **Coverage and selective risk** if abstention is claimed, at matched coverage across systems.

**Secondary endpoints**

- TPR at calibrated FPR targets 5%, 1%, and 0.1% (0.1% only with adequate real-source count; see §6.3).
- Descriptive test-ROC AUC and partial AUC, clearly labelled descriptive because thresholds read from the test ROC are not deployable operating points.
- Exact message recovery, ECC-valid rate, bit agreement, and false strict-match rate, reported separately from synthetic-image classification.
- Per-generator, per-photo-collection, per-edit, seen-vs-held-out edit, and worst-stratum results.
- Image quality (PSNR/SSIM and a perceptual metric if used), payload, resolution, runtime, memory, and number of model calls. DIRE/reconstruction and attack methods cannot be compared on accuracy alone.
- Calibration: Brier score / log loss / reliability diagram for probabilistic scores, with source-cluster uncertainty.

**Practical-significance rule**

Retain the paper’s pre-set 0.05 marked-recall margin as a practical target if it was genuinely registered before the frozen confirmation. Report three distinct verdicts: (i) interval excludes zero, (ii) point estimate reaches 0.05, (iii) lower confidence limit reaches 0.05. The current tuned-confidence-union result, 0.0233 [0.0125, 0.0342], satisfies only the first.

---

## 5. Comparison categories and labelling

### 5.1 Category definitions

| Category | Required conditions | Permitted wording | Forbidden wording |
|---|---|---|---|
| **Exact reproduction** | Original data manifest or bit-identical reconstruction, original split, code/weights, preprocessing, payload/key handling, thresholds, seeds, and metric code; hashes recorded; reproduced numbers match within pre-declared numerical tolerance. | “We reproduce [x] and obtain …” | Calling a re-run on new data a reproduction of the original result. |
| **Official inference** | Authors’ released model/code used as released, version pinned, only documented input adaptation; no retraining or threshold tuning on test. Calibration on the study calibration split is allowed if declared and applied to all systems. | “We run the released [x] model on our common set …” | “We reproduce [x]” if data/protocol differ; hiding preprocessing changes. |
| **Faithful reimplementation** | Independent implementation from full text/specification, all ambiguous choices logged, unit/sanity checks against published examples or distributions where possible, training data and compute declared. | “We reimplement [x] following …; differences are …” | Presenting reimplementation failure as proof the original method fails. |
| **Analogue** | Internal baseline inspired by the prior idea but differing in inputs, architecture, training, embedder access, or objective. | “A [x]-style analogue …” | “[x] achieves …” or “we outperform [x].” |
| **Infeasible** | Cannot be entered fairly on the common set because of modality, generator-internal embedding, missing full text/code, physical channel, licence/access, or because it is not a method. Reason stated. | “Not comparable on this set because …; compared in a separate arm / not compared.” | Silent omission while implying complete prior-work comparison. |

### 5.2 Category discipline

1. **Never pool categories into one ranking without a category column.** Official-inference rows and analogue rows may appear in one table only if the category is explicit per row.
2. **Downgrade on any material deviation.** Undocumented preprocessing, changed payload, retrained head, substituted backbone, or threshold tuned on test moves official inference to faithful reimplementation or analogue.
3. **System-level vs decision-layer comparisons are separate strata.**
   - Decision-layer stratum: same frozen passive detector, same frozen mark/decoder, only fusion rule changes. Static fusion, gate, rescue, confidence union, SelectiveNet-style reject head belong here.
   - Detector stratum: passive detector changes, watermark/fusion held fixed. Wang, UFD, Guillaro, DIRE, DeepFakeBuster belong here, each also tested with and without the same rescue.
   - Embedder/system stratum: mark changes. HiDDeN, StegaStamp, TrustMark, Watermark Anything, AdvMark, ConMark, Stable Signature, Tree-Ring belong here. Match payload, quality, resolution, and decoder access; state who controls embedding.
   - Attack stratum: Zhao, UnMarker, SDEdit, VAE/DDIM reconstruction applied to every mark.
   - Protocol stratum: WAVES, ImageDetectBench, GenImage, CIFAKE as external evaluation designs, not detectors.
4. **Embedder-access fairness.** A generator-internal mark (Stable Signature, Tree-Ring) must not be ranked against post-hoc marks on arbitrary received images as if both had the same deployment assumptions. Use a generation arm with matched prompts/seeds and report access assumptions beside every number.
5. **Attacker knowledge.** For every watermark row state whether payload/key is public, secret, per-source random, or fixed. The main study’s single fixed registered message is a special case; the frozen confirmation’s per-source hash-chosen payload is closer to deployment and should become primary, with fixed-message results as sensitivity analysis.

---

## 6. Common evaluation set

### 6.1 Preferred design: prospective frozen lockbox

The strongest defensible design is a new common set assembled after all systems, thresholds, and analysis code are frozen.

**Sources**

- Photographs from at least two collections not used for fitting/tuning, plus one collection represented in development for continuity. Record collection, licence, source ID, capture/provenance label where available, native resolution, and file hash.
- AI images from at least three generator families: one seen in development, one archive-labelled commercial family, and one fully held-out family/checkpoint. Record prompt/caption where available, generator label provenance, seed/settings if generated by the study, native resolution, and hash.
- No source, near-duplicate cluster, prompt-caption pair, or marked/unmarked twin may cross calibration/tuning/test boundaries.

**Arms derived from each source**

| Arm | Photograph source | AI source | Purpose |
|---|---|---|---|
| Clean / identity | Original photograph | Unmarked AI | Passive detection and photographic FPR |
| Marked | Attacker-marked photograph (queried message embedded in real photo) | Marked AI for each embedder in embedder stratum | Rescue benefit and public-message false-origin risk |
| Wrong-message | Opposite-message photograph | Wrong-message AI | Specificity of message query; gate must not reward distance-from-chance alone |
| Edited | Same edits as AI arms | Same edits on unmarked and marked AI | Matched-edit diagnostic; edit-induced FPR/recall change |
| Attacked | Attack applied to photograph and attacker-marked photograph | Attack applied to marked/unmarked AI | Removal/regeneration robustness at matched quality |
| Abstention | All above | All above | Coverage–risk under selective policy |

**Primary views** (continuity with paper): identity, JPEG 50, side crop-and-restore, low-resolution 32-and-restore.  
**Secondary views:** JPEG 70/19, blur, noise, resize round trips, HSV change, denoising, inpainting, spectral edit, combined distortions, social-media-style recompression/resize chain, and regeneration/removal attacks. Held-out edits must remain held out from fitting and tuning.

**Preparation fairness**

- Keep a native-resolution arm and the paper’s 256×256 arm. A method designed for arbitrary resolution (TrustMark, Watermark Anything) should not be judged only after a resize that another method requires; conversely, the headline common comparison must use identical received pixels for every system in the same stratum.
- Do not give AI images a different format history from photographs in the primary arm. The paper’s JPEG-95-then-PNG AI preparation vs original-format COCO photographs is a declared shortcut risk; the new set must either match format history or include format as a crossed factor.
- Embed marks before edits/attacks, never after, unless “mark applied after editing” is a separately labelled deployment scenario.

### 6.2 If the original data are unavailable

Use the highest available option and state exactly which claim it can and cannot support.

| Option | Construction | Supports | Does not support |
|---|---|---|---|
| **A. Prospective lockbox (preferred)** | New photographic/AI sources collected or generated after freeze; full manifest/hashes; per-source random payloads; matched arms/views. | Headline common-set comparison, photographic risk certification if N suffices, harm/non-inferiority claims. | Exact reproduction of the paper’s original numbers. |
| **B. Public-source reconstruction** | Rebuild from COCO/Open Images/GenImage/DiffusionDB and other licenced public releases using documented IDs, deduplication, and new source-level splits; regenerate marks/edits deterministically. | Close replication of design; comparison of systems on a transparent common set. | Exact reproduction if original IDs/selection/file-name rules cannot be recovered; claims about archive-labelled generators beyond label provenance. |
| **C. Benchmark-native external arms** | WAVES protocol, ImageDetectBench protocol, GenImage cross-generator split, CIFAKE as a small-domain check. | External validity and protocol comparability with prior literature. | Matched marked/unmarked harm claim unless marking, opposite-message, attacker-marked, and matched-edit arms are added — after which it is a modified benchmark and must be labelled as such. |
| **D. Fully study-generated synthetic cohort** | Generate AI images with declared checkpoints/prompts/seeds; pair with licenced photographs; embed all post-hoc marks; generation-arm marks generated natively. | Cleanest control of payload, prompts, seeds, quality, and embedder access. | Generalisation to commercial/archive generators or real photographic pipelines; must be paired with Option A or B for headline claims. |
| **E. Scores-only reanalysis** | Reuse saved per-image scores/features if raw images are lost, with source IDs and view labels intact. | Threshold, calibration, bootstrap, and metric reanalysis. | Any new detector/embedder/attack comparison; any check of preprocessing or leakage. Label as reanalysis, not a new experiment. |

If none of A–D is possible, the honest revision is to narrow claims to the systems actually run and present the rest as literature context. Lack of data does not convert an analogue into a prior-method comparison.

### 6.3 Sample-size floor for low-FPR claims

Low-FPR comparison is a real-source count problem. Views of one photograph are not independent photographs.

Approximate requirements for photographic sources:

| Target FPR | Real sources needed for zero observed alarms to give one-sided 95% upper limit below target* | Real sources for ≈50 expected false alarms | Real sources for ≈100 expected false alarms |
|---:|---:|---:|---:|
| 5% (0.05) | 59 | 1,000 | 2,000 |
| 1% (0.01) | 299 | 5,000 | 10,000 |
| 0.1% (0.001) | 2,995 | 50,000 | 100,000 |
| 0.01% (0.0001) | 29,956 | 500,000 | 1,000,000 |

\* Zero-event bound only; it does not give a precise FPR estimate or a powered TPR difference. Calibration sources are additional to lockbox test sources.

Practical consequences:

- A 200-photograph confirmation can discuss 5% FPR only coarsely and cannot certify 1% or 0.1% operation.
- Headline 1% FPR comparison should aim for **at least 5,000 lockbox photographic sources** and a separate calibration set large enough to choose thresholds stably; 0.1% should be exploratory unless roughly 50,000 photographic sources are available.
- AI-source counts must be powered per stratum, not only pooled. A pooled marked-recall gain driven by one generator/edit must not be reported as uniform.
- Power the primary paired difference from discordant-pair rates in development data, then inflate for source clustering and strata. Do not power from row counts (e.g. 26,880 test rows from 1,680 sources).

---

## 7. Source-level splitting and leakage control

1. **Unit of splitting is the source cluster**, not the row, view, edit, marked twin, or prompt. All derivatives of one original — clean, marked, wrong-message, edited, attacked, embeddings, decoder features — inherit one role: fit, tune, calibrate, or lockbox test.
2. **Near-duplicate clustering before splitting.** Exact hash, perceptual/average hash, embedding nearest-neighbour check, same prompt/caption, same underlying photograph used to generate a fake, and same scene/burst where metadata exist. The paper’s 8×8 average-hash distance ≤2 rule is a minimum, not proof of independence.
3. **Four disjoint roles.**
   - *Fit:* train probes, fusion, rescue, reject heads, reimplemented detectors/embedders.
   - *Tune:* model/hyperparameter/bound selection, gate \((\delta,\gamma)\), attack-strength selection.
   - *Calibrate:* photographic sources only for operating-point thresholds; no AI test labels, no threshold shopping across targets after seeing test TPR.
   - *Lockbox test:* scored once per frozen system; any rerun after a bug fix is logged with reason and both outputs retained.
4. **Generator/collection holdout.** Report leave-one-generator-family-out and leave-one-photo-collection-out analyses. Midjourney-style test-only strata must remain test-only.
5. **Contamination audit.** For official detectors (UFD, Wang, Guillaro, DIRE, DeepFakeBuster members) and backbones (CLIP/ResNet), check overlap between common-set sources and known training corpora where manifests exist. Where overlap cannot be ruled out, label the row “possible training contamination — upper-bound performance.”
6. **Payload/key separation.** Per-source random payloads for primary marked arm; calibration payloads distinct from test payloads; opposite-message arm uses bit-flipped payload; attacker-marked arm uses the queried payload on photographs. Fixed-message arm retained only as sensitivity analysis.
7. **Edit/attack separation.** Primary held-out edits and at least one held-out attack family must not be used in fitting, tuning, calibration, or analogue design. Attack parameters are tuned on tune sources for quality matching, then frozen.
8. **Manifest freeze.** Before lockbox scoring, freeze: source IDs, hashes, split assignment, arm/view generation code and seeds, payload derivation (without publishing secret keys), system versions/weights hashes, preprocessing, calibration rule, primary endpoint, and analysis script. Hash the manifest and analysis plan.

---

## 8. Matched operating points

Raw scores, bit agreement, p-values, and theoretical false-match rates are not comparable across decoders/detectors. WAVES’ matched-operating-point principle [2] is mandatory.

1. **Calibrate every system separately** on the same calibration photographic sources to the same target FPR. A system with discrete scores (13/16 rule, strict message match) reports the achievable FPR bracket around the target; do not interpolate a deployable threshold that does not exist. Randomised thresholds may be shown only as a clearly labelled theoretical ROC aid.
2. **Primary FPR definition:** any-view source FPR over primary views. Also report row-level FPR and per-view FPR. A system must not win by being calibrated on rows while another is calibrated on sources.
3. **Targets:** 5% for continuity with the paper, 1% as recommended headline if powered, 0.1% exploratory unless powered. Thresholds for all targets are chosen from calibration data before lockbox scoring.
4. **No test-ROC thresholding for headline claims.** TPR5 read from the test ROC is descriptive ranking information. Headline TPR uses the frozen calibration threshold and reports achieved lockbox FPR beside it.
5. **Matched coverage for selective systems.** Compare selective risk at fixed coverage levels (e.g. 0.70, 0.85, 0.95, 1.00) and coverage at fixed selective-risk/FPR limits. A system that abstains more must not be compared on accuracy alone.
6. **Matched quality/payload for embedders.** Same payload bits or declared payload tiers, same resolution arm, image-quality distribution matched or reported as a covariate/frontier. A stronger mark that visibly degrades images is not a free win.
7. **Matched attack strength/quality.** Removal/regeneration attacks are swept over strength and compared at matched output quality (PSNR/SSIM/perceptual) as well as at each attack’s default setting.
8. **Matched compute disclosure.** Runtime per image, model calls, and reconstruction steps reported for every row; accuracy–compute frontier shown if DIRE/reconstruction/ensemble methods are included.

---

## 9. Metrics and reporting table

### 9.1 Minimum per-system row

Every system row in the headline table must contain:

- System name and comparison category (exact / official / faithful / analogue / component).
- Stratum: decision-layer, detector, embedder/system, attack, or protocol.
- Passive detector, mark/decoder, payload regime, and embedder-access assumption.
- Calibration target and achieved lockbox photographic source FPR with interval.
- Marked-AI recall, unmarked-AI recall, wrong-message AI positive rate.
- Photograph FPR: clean, edited pooled, worst edit, opposite-message, attacker-marked.
- Paired differences vs passive-only and vs strongest comparator, with source-cluster intervals.
- Coverage/selective risk if abstention is used; otherwise coverage = 1 stated explicitly.
- Exact message recovery and strict false-match rate, separate from classification.
- AUC / partial AUC as secondary descriptive metrics.
- Runtime and quality/payload where applicable.

### 9.2 Required breakdowns

Report the primary endpoint and harm endpoints by:

- generator family/checkpoint and seen-vs-held-out status;
- photographic collection;
- edit/view, including identity separately;
- marked vs unmarked vs wrong-message;
- attack family/strength;
- resolution arm if native and 256×256 are both run.

Worst-stratum results must appear in the main text or a main table, not only in supplementary material, when a pooled claim is made.

### 9.3 Metric definitions to freeze

- **Recall/TPR:** positives among AI sources/views as defined; state source-level aggregation rule before scoring. If any-view aggregation is used for photographs, define the corresponding AI source rule symmetrically or justify asymmetry.
- **FPR:** photographic sources/views flagged positive; abstentions count as non-positive for FPR but reduce coverage and must be reported.
- **Harm:** unmarked recall loss and photographic FPR increase relative to passive-only at matched calibration, not at a shared raw threshold alone.
- **Rescue gain:** marked recall gain over passive-only, static fusion, full-feature fusion, confidence union, and strongest external comparator — each as a separate paired difference.
- **Message recovery:** exact native-message recovery under each system’s strict rule; bit agreement is secondary and never a substitute for exact recovery.
- **Selective risk:** errors among decided inputs, with coverage and per-class coverage.

---

## 10. Uncertainty, multiplicity, and decision rules

1. **Paired source-cluster bootstrap.** Resample source clusters stratified by class/collection/generator; keep every arm/view of a resampled source together; compute every system on the same resample; report paired differences. Minimum 2,000 resamples for continuity, 10,000 for headline intervals if compute permits. State percentile vs BCa and seed.
2. **Two uncertainty scopes, labelled.**
   - *Conditional:* thresholds/models frozen; bootstrap over lockbox sources only. This matches the paper’s current intervals.
   - *Full-pipeline:* re-fit/re-tune/re-calibrate inside resamples or across repeated source-level splits/seeds. Required before claiming the learning procedure, rather than the one frozen artefact, is superior.
3. **Proportion intervals.** Wilson or Clopper–Pearson for FPR/recall; one-sided upper limit for photographic risk certification. Normal approximations are not acceptable at 1%/0.1% FPR with small counts.
4. **Threshold uncertainty.** Bootstrap calibration sources to show threshold variability and achieved-FPR variability. A point threshold calibrated to exactly 1% on finite photographs is not a 1% guarantee.
5. **Seed/training variance.** Any retrained system (faithful reimplementations, rescue, probes, SelectiveNet-style head, AdvMark/ConMark/Guillaro training) is run with multiple seeds or repeated splits; report between-seed variance separately from source-sampling variance.
6. **Multiplicity.** One primary endpoint; harm endpoints gate-kept; secondary families Holm-controlled or labelled exploratory. Per-edit/per-generator wins without multiplicity control are hypothesis-generating only.
7. **Decision rules stated in advance.**
   - *Superiority:* paired interval for primary difference excludes zero in the favourable direction.
   - *Practical superiority:* point estimate and, for strong wording, lower limit reach the pre-set margin (0.05 if retained).
   - *Non-inferior harm:* upper limit for unmarked-recall loss / FPR increase is within the pre-set margin.
   - *Risk certification:* one-sided upper limit for lockbox photographic source FPR is below target. Point estimate below target is insufficient — the paper’s COCO 0.0200 with upper limit 0.0504 against 0.05 is the canonical example.
   - *Infeasible/underpowered:* if achievable FPR brackets or source counts cannot resolve the target, say so; do not substitute AUC or accuracy.

---

## 11. Minimum complete comparison set

Running all 40 references as competitors is neither possible nor desirable. The minimum defensible set below covers every claim the paper makes, with each remaining reference explicitly placed.

### 11.1 Must run on the common set

| Stratum | Systems | Why |
|---|---|---|
| Decision layer (same detector + same mark) | Passive-only; watermark-only strict; static fusion; hard gate; entropy gate; reliability gate; positive-only gate; full-feature fusion; tuned confidence union; complete-message union; rescue; selective policy at matched coverage | Isolates the paper’s actual contribution. |
| Detector | Published UFD [3] extended to all arms/views; UFD + same rescue; study CLIP probe + rescue; study ResNet probe + rescue | Tests whether rescue survives on a strong detector or only repairs a weak one. This is the single most important missing experiment. |
| Detector (at least one more external family) | Guillaro [18] official/faithful **or** DIRE [30] official/faithful **or** Wang [1] official/faithful; plus that detector + rescue | Prevents “stronger detector” claim resting on UFD alone; choice justified by verification status, not by favourable result. |
| Fusion prior art | DeepFakeBuster [5] faithful/official as passive ensemble, and DeepFakeBuster score + watermark rescue | Replaces analogue-only comparison for the closest confidence-fusion prior work. |
| Embedder/system | TrustMark [15] official; DWT–DCT adaptation [14]; at least one learned post-hoc alternative: HiDDeN [26] or Watermark Anything [37] official/faithful; each with passive-only, static fusion, and rescue | Tests whether rescue is mark-specific or general across decoder evidence. |
| Harm/conflict prior art | AdvMark [6] faithful/official system arm, quality/payload matched | Directly addresses the “watermarks harm detectors” conflict the paper claims to solve from the decision side. ConMark [32] added only after full-text verification. |
| Attacks | Zhao [38], UnMarker [39], SDEdit [40] official/faithful arms plus VAE/DDIM reconstruction, applied to every mark | Robustness claim cannot rest on accidental edits alone. |
| Calibration/selective procedures | Neyman–Pearson thresholding [7]; Learn then Test [21] and/or CRC [34] implemented faithfully if guarantee language is used; selective-classification reject rule [33]; SelectiveNet-style learned reject [19] if abstention is a headline claim | Separates statistical guarantee from heuristic policy. |
| External protocols | WAVES [2] protocol arm; ImageDetectBench [4] protocol arm; GenImage [22] cross-generator arm | External validity; labelled modified if matched arms are added. |

### 11.2 Separate-arm or non-competitor placement

| References | Placement |
|---|---|
| Stable Signature [17], Tree-Ring [28] | Generation arm only, matched prompts/seeds/quality, embedder-access assumption stated. Decoder-only null results may be reported but not ranked as system performance. |
| StegaStamp [27] | Digital arm scope-limited; physical print-photo arm required for full comparison. |
| ConMark [32] | Infeasible until full text verified; then system arm with AdvMark. |
| CIFAKE [31] | Secondary small-domain external check only. |
| COCO [8], DiffusionDB [9], DALL·E archive [10], Midjourney release [11], GenImage data [22] | Data sources with provenance/contamination audit, not competitors. |
| ResNet [12], CLIP [13], BCH [16], LDM [23], DDIM [24], SD-Turbo [25] | Components with frozen versions/checkpoints. |
| NIST overview [29], conformal introduction [35], text-conformal [36] | Framing/background/principle only; no leaderboard row. |
| Bootstrap [20] | Inference procedure for all rows. |

### 11.3 Stopping / downgrade rules

- If UFD + rescue cannot be run, every claim must be narrowed to “on the study’s weak probes,” in title/abstract-level wording as well as results.
- If DeepFakeBuster and AdvMark cannot be run faithfully/officially, remove any wording implying superiority over prior fusion; claim only superiority over internal baselines/analogues.
- If attacker-marked and opposite-message photograph arms cannot be run, remove deployment-safety wording for public-message verification.
- If photographic lockbox N cannot resolve the target FPR, report the achievable bound and do not certify risk.
- If ConMark full text remains unavailable, keep the explicit summary-only caveat and make no detailed ConMark claim.

---

## 12. Audit trail to publish or archive

For reproducibility, archive (and summarise in the paper):

1. Reference-by-reference comparison-category table (§2 of this audit, updated after code/weights verification).
2. Common-set manifest: source IDs, hashes, collection/generator provenance, split, arm/view derivation, payload regime.
3. System cards: version, weights hash, preprocessing, training data, calibration data, threshold, runtime, licence/access constraints.
4. Deviation log for every faithful reimplementation and every official-inference input adaptation.
5. Frozen analysis plan with primary endpoint, margins, FPR targets, bootstrap design, and multiplicity rule, hashed before lockbox scoring.
6. Per-source/per-view score file for every system, so thresholds and intervals can be recomputed without rerunning models.
7. Negative and infeasible results with reasons. Silent omission of a cited method that was attempted and failed is a reporting bias.

---

## 13. Bottom line for revision

The paper already contains the honest core: a bounded, positive-only rescue improves marked-image recall over internal fusion baselines on frozen sources, does not repair unmarked recall, does not beat the tuned confidence analogue by the pre-set five-point margin, and does not certify photographic risk. What it does not yet contain is a complete prior-work comparison.

A defensible revision therefore has two acceptable paths:

1. **Run the minimum complete set in §11.1** on a common, source-split, calibration-separated lockbox at matched operating points, with category-labelled rows and paired source-cluster uncertainty; or
2. **Narrow the claims** to the internal baselines, analogues, components, and the one direct UFD detector comparison actually performed, and present all other prior work explicitly as reviewed context, adopted principle, or infeasible/separate-arm comparison.

Anything between those paths — literature-review breadth presented as experimental breadth — is the specific weakness this audit is meant to prevent.
