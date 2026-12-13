# Soft-Decoder Rescue for Marked AI Images: A Small Real Gain, a Gate That Does Not Help, and the Attacker-Marking Trade-Off

**Shakira Tabassum, Md Sunjidul Islam, and H.N. Ashiqur Ruhullah**

*Affiliations, corresponding author, and ORCIDs: to be confirmed by all authors before submission (see submission checklist). Author order as in the prior draft; to be re-confirmed.*

---

## Abstract

Passive AI-image detectors and watermark decoders fail in different ways under editing, which makes combining them attractive — and easy to combine badly. We study whether *soft* watermark-decoder evidence, taken before error correction, can rescue marked AI images without overstating what a watermark proves. Using a frozen UniversalFakeDetect probe on CLIP ViT-L/14 features and a frozen TrustMark Q (BCH_5) watermark, we extract the decoder's 100 pre-BCH bit logits and summarise them as a graded soft-agreement score. On a fresh, caption-group-disjoint lockbox (4,000 sources: 2,400 real MS-COCO images and 320 AI images from each of five generators; 104,000 scored source/arm/view rows; 13 edit views), we compare seven probability-space decision rules at per-view thresholds calibrated to a nominal 5% photographic false-positive rate (FPR): the passive detector alone, static fusion, a tuned confidence union, exact-payload and presence unions, a reliability gate, and a centred soft-decoder rescue. On the pre-registered primary endpoint (mean marked recall over six edit views), rescue reaches 0.713, against 0.695 for static fusion and 0.696 for the confidence union — a gain of +1.7 percentage points over static fusion (paired source bootstrap 95% CI [1.1, 2.5] points) and +1.6 points over the confidence union ([0.9, 2.5]). The gain is real but small, below a 5-point practical margin, and concentrated where the watermark is partially destroyed. The reliability gate shows no advantage (+0.1 points, CI includes zero). Unmarked AI images are not helped (AUC 0.505–0.542 across rules; 0.505 for rescue), because there is no mark to rescue and the passive detector is weak on modern generators. Most importantly, agreement- and presence-based fusion flag 50–72% of *attacker-marked real photographs* (real images carrying a wrong-payload watermark) as AI; only exact-payload checking keeps attacker FPR at the photographic level (0.065), at substantially lower marked recall (0.526). Watermark agreement is therefore evidence about a mark, not evidence of AI origin. A secondary analysis on the same sources (not a fresh lockbox) with the official B-Free detector reproduces the trade-off on a stronger passive base: B-Free alone reaches marked/unmarked AUC 0.807/0.802 at identity, rescue fusion reaches marked recall 1.000 at identity and jpeg30 but flags 1.000/0.995 of attacker-marked photographs, and at crop50 adds only 0.472 vs 0.445 marked recall (attacker FPR 0.080). VAE regeneration leaves soft agreement informative (marked mean $a_{\text{soft}}$ 0.706, exact recovery 0.131, test AUC 0.960), whereas white-box PGD (eps 8/255, 20 steps) destroys exact recovery (0.000) and drives marked $a_{\text{soft}}$ to 0.065. We report a diagnostic run that failed for three instructive reasons, labelled analogue experiments for prior-work context, and all negative results. Code, manifests, and per-source scores are preserved for reproduction.

**Keywords:** AI-generated image detection; image watermarking; TrustMark; UniversalFakeDetect; soft decoding; score fusion; attacker marking; false-positive control

---

## 1. Introduction

There are two different ways to ask whether an image was made by a computer. A *passive detector* judges the pixels: it searches for statistical traces left by a generator. A *watermark decoder* looks for a message that was deliberately embedded when the image was created. The two fail differently. Passive detectors generalise poorly to new generators and are confused by ordinary editing — compression, resizing, cropping, blur, noise, rotation. Watermarks survive some of those edits and are destroyed by others, and they say nothing at all about images that were never marked.

Combining the two therefore seems natural, and the combination is increasingly studied, including head-to-head passive-versus-watermark benchmarks [4] and watermark-robustness benchmarks such as WAVES [2]. But combination is also where claims quietly inflate. A watermark signal can push a detector to change its mind on photographs; a threshold tuned to keep photographic false alarms low can be unreachable for the very marked images the fusion was meant to rescue; and — the failure this paper puts at its centre — *anyone can watermark a real photograph*. A rule that treats "a watermark-like signal is present" as evidence of AI origin will flag attacker-marked photographs at rates no deployment can accept.

This paper asks a narrow question and answers it at the strength the evidence supports:

> When a watermark is partially damaged by editing, does graded *soft* decoder evidence — the decoder's bit-level confidence before error correction — rescue marked AI images better than simple fusion rules, and what does that rescue cost on photographs, unmarked images, and attacker-marked photographs?

Our answer has three parts. First, yes, a little: a centred rescue rule built on soft decoder features beats static fusion and a tuned confidence union by about 1.7 percentage points of marked recall on a fresh lockbox, with a bootstrap interval excluding zero. Second, a reliability gate of the kind we and others have proposed does not help once fusion is done correctly in probability space; it ties the simple baselines. Third, the safety picture dominates the gain: every agreement- or presence-based rule we tested, including rescue, flags half or more of attacker-marked real photographs, while exact-payload checking — the only attacker-safe rule — gives up roughly 19 points of marked recall relative to rescue. A system designer must choose which error they are buying; there is no free rescue.

We are explicit about scope. This is not a general AI-image detector and does not claim to be one. The passive detector we fuse with is weak on the modern generators in our cohort (primary-endpoint unmarked AUC 0.537), unmarked recall stays low for every rule, and photographic FPR on the test split (0.058–0.067) exceeds its nominal 5% calibration target, so we do not claim certified photographic safety. The contribution is a controlled measurement of what soft decoder evidence adds, where it adds it, and what it costs — with the failure modes measured rather than assumed away.

### Contributions

1. **Soft-decoder rescue, measured on a fresh lockbox.** We extract TrustMark's pre-BCH bit logits (validated against the public decoder), build a graded soft-agreement score and decoder-feature rescue model, and show a small, statistically supported marked-recall gain (+1.7 points over static fusion, 95% CI [1.1, 2.5]) concentrated in the partial-destruction regime (e.g. crop50 recall 0.183 vs 0.089 for static fusion; non-primary crop70 0.940 vs 0.479).
2. **A negative result for reliability gating.** A probability-space reliability gate with a dead zone around chance ties static fusion and the confidence union (+0.1 points, CI includes zero). We show why: once score scales are fixed, the gate has no remaining failure to correct on this signal.
3. **An attacker-marking evaluation.** With a wrong-payload watermark embedded in real photographs, agreement/presence fusion flags 50–72% of them as AI; the gate does not solve this (attacker FPR 0.681 vs 0.498 for the presence union). Only exact-payload checking is attacker-safe (0.065), at marked recall 0.526. This separates *mark evidence* from *origin evidence* experimentally.
4. **A diagnostic account of how fusion evaluations go wrong.** A first run failed through any-view-max aggregation dominated by a distribution-shifting view, score-scale mismatch between fused quantities, and a binary (exact-or-nothing) watermark signal with no graded middle. We report the diagnosis and the protocol fixes (per-view endpoints, probability-space fusion, soft signal, partial-recovery attacks, sanity gates) because each failure is one a reviewer should check for in any fusion claim, including ours.
5. **Separated reporting.** Marked, unmarked, photographic, and attacker-marked arms are reported separately at matched operating points, per view and per generator, with paired source-bootstrap intervals — never pooled into a single accuracy that hides who pays for the gain.

The rest of the paper is organised as follows. Section 2 reviews watermarking, passive detection, benchmarks, and fusion, labelling every comparator as exact, official-inference, analogue, or reviewed-only. Section 3 states the threat model. Section 4 defines the method exactly. Section 5 describes the cohort, arms, views, splits, and protocol, including the diagnostic run and analogue experiments. Section 6 reports results: the primary endpoint, per-view and per-generator breakdowns, recovery, attacker analysis, and ablations. Section 7 discusses deployment guidance and limitations. Section 8 concludes. Reproducibility and availability statements close the paper.

---

## 2. Related Work

We organise prior work by approach family and end each family with the limitation our study addresses. Throughout, we label the status of each comparator in *our* experiments: **exact** (official model/weights run as published), **analogue** (a labelled reimplementation of the idea on our cohort, not the original system), or **reviewed only** (discussed, not run). No analogue result is presented as the original system's performance.

### 2.1 Image watermarking

Classical signal-processing watermarks embed a message in transform coefficients; combined DWT-DCT schemes are a standard example [14]. Learned encoder–decoder watermarks — HiDDeN [26], StegaStamp [27], and their successors — train embedding and extraction jointly for robustness to a chosen distortion set. A second family builds the mark into the generative model itself: Stable Signature roots a watermark in a latent diffusion model's decoder [17], and Tree-Ring watermarks embed a pattern in the initial noise of a diffusion sampler [28]. A third family is post-hoc and model-agnostic: TrustMark [15] embeds a short payload (with BCH error correction [16]) into arbitrary-resolution images after generation, and also provides a removal model. Watermark Anything [37] localises messages to image regions.

What a watermark can prove is narrower than what it is often asked to prove. Successful decoding shows that a particular payload was embedded by someone with access to the embedder; it does not by itself show who embedded it, when, or whether the underlying image is synthetic. NIST's overview of synthetic-content transparency approaches makes the same separation [29]. Our attacker-marked arm (§3, §6.5) is an experimental demonstration of this point: the embedder is public, so marks can be placed on photographs.

*Limitation addressed:* most watermark evaluations report bit accuracy or exact-recovery rate under distortions. They do not measure what a *detector* should do with partial decoder evidence, nor the false-alarm cost when marks appear on real images. We measure both.

### 2.2 Passive AI-generated image detection

Early detectors exploited generator artefacts: Wang et al. showed CNN-generated images were "surprisingly easy to spot" with a detector trained on one generator family [1]. Frozen-feature detectors improved generalisation: UniversalFakeDetect (UFD) trains a linear probe on frozen CLIP features [13] and generalises across generative models far better than its predecessors [3]. DIRE uses diffusion-reconstruction error as the detection signal [30]. Bias-aware training, exemplified by the bias-free training paradigm of Guillaro et al. (B-Free) [18], attacks the shortcuts — format, compression, and dataset artefacts — that detectors otherwise learn. GenImage [22] and CIFAKE [31] provide large public benchmarks; CIFAKE pairs real CIFAR-10 images with Stable Diffusion counterparts at 32×32.

Two facts from this literature frame our study. First, passive detection remains an arms race: a probe trained on ProGAN-era artefacts can be near chance on current generators, which is exactly what we measure for UFD on Midjourney/SD3/DALL·E 3-class images (§6). Second, format and processing shortcuts are real: if real and synthetic images differ systematically in compression or resizing history, a detector can learn the pipeline instead of the generator. Our matched-edit design (the same edit applied to every arm) and per-view reporting are controls for this, and our diagnostic run (§5.4) shows a processing view (downscale–upscale) shifting real photographs *toward* "fake" more than synthetic images.

*Limitation addressed:* passive-detector papers rarely report what happens when watermark evidence is added, and fusion papers rarely use a published detector with official weights. We fuse on top of the official UFD probe (exact) and report its weakness plainly rather than hiding it inside a pooled accuracy; a secondary arm (§5.6, §6.7) repeats the rescue fusion on official B-Free inference [18] — exact model inference, not retraining of the bias-free paradigm — to test whether the conclusions survive a stronger passive base.

### 2.3 Benchmarks: passive versus watermark, and watermark robustness

ImageDetectBench compares passive detectors and watermarking head to head [4]. WAVES benchmarks watermark robustness under distortion, regeneration, and adversarial attacks, and argues for evaluation at matched operating points and low false-positive rates [2]. Both benchmarks shaped our protocol: per-view evaluation, thresholds calibrated on photographs only, and reporting at nominal 5% and 1% FPR. Removal attacks are a further axis: Zhao et al. show invisible watermarks are provably removable with generative models [38], and UnMarker attacks defensive watermarking universally [39]; SDEdit-style regeneration [40] is a standard purification route.

*Limitation addressed:* benchmarks establish that marks degrade and can be removed; they do not settle the decision-rule question — given a degraded decoder reading and a passive score, what should the combined system output, and at what photographic and attacker-marking cost? That is the question we measure. We do not run the full WAVES attack suite or ImageDetectBench; our primary attack sweep is distortion-based (§5.2), supplemented in a secondary analysis by a WAVES-style VAE-regeneration subset and a white-box PGD adaptive attack (§5.6, §6.7). Diffusion regeneration, dedicated removal, and the full benchmark suites remain gaps (§7.3).

### 2.4 Fusion of detector and watermark evidence

Score fusion is classical: static logistic combination of calibrated scores is the baseline any adaptive rule must beat. Confidence-adaptive fusion weights evidence by estimated reliability; DeepFakeBuster is a recent confidence-calibrated adaptive ensemble for deepfake image detection [5] (reviewed only here; no official code/weights were available to us, so we run a labelled analogue on CIFAKE, §5.5). A different direction makes watermark and detector cooperate during training: Wu et al. ask whether watermarks are "bugs" for deepfake detectors and propose retraining-aware proactive forensics [6], and conditional watermarking aims for versatile, harmless proactive forensics [32] (publisher summary only; full text not verified by us). Selective prediction and abstention [19, 33] and risk-controlled calibration [21, 34, 35] offer a third family: refuse to decide, or calibrate thresholds with finite-sample guarantees, instead of forcing a binary answer. Neyman–Pearson classification [7] formalises the operating-point view we adopt: control one error rate, maximise the other.

*Limitation addressed:* fusion claims are usually evaluated where the watermark signal is either intact or absent, against static baselines, without an attacker-marking arm. We evaluate in the partial-recovery regime with a graded soft signal, against the strongest simple alternatives (static fusion and a tuned confidence union), and with attacker marking measured. Under those conditions the adaptive gate's advantage disappears and rescue's advantage is small — a result we report rather than tune away.

### 2.5 The gap

No prior study we are aware of jointly (i) extracts pre-error-correction soft decoder evidence from a post-hoc watermark, (ii) fuses it with a published passive detector in probability space under per-view photographic-FPR calibration, (iii) evaluates on a fresh source-disjoint lockbox across an edit sweep spanning saturation, partial recovery, and destruction, and (iv) measures the attacker-marking cost of each fusion rule. This paper fills that gap with a deliberately narrow claim.

---

## 3. Threat Model

We state the threat model explicitly because several of our results are meaningless without it.

**Assets and decision.** A platform or investigator receives an image and must decide whether to treat it as AI-generated. False positives accuse photographers and erode trust in real evidence; false negatives let synthetic media pass. We optimise neither error in isolation: thresholds are calibrated to a nominal photographic FPR and marked recall is read at that operating point.

**Actors.**

- *Generator:* produces AI images, with or without embedding the expected-payload watermark. In our cohort the mark is embedded post-hoc by us, simulating a cooperating generator or platform.
- *Editor (benign or evasive):* applies ordinary transformations — JPEG recompression, resizing, cropping, blur, noise, rotation, downscaling — that may damage the mark incidentally or deliberately.
- *Attacker-marker:* embeds a watermark (here, a wrong payload) into real photographs, hoping a fusion rule will flag them as AI, whether to discredit the system, frame a photographer, or flood moderators with false positives. The embedder and payload format are public; no secret key protects the mark in our setting.
- *Remover/regenerator:* attempts to strip the mark, including by generative regeneration [38, 39, 40]. We evaluate two removal routes in the secondary analysis — VAE round-trip regeneration and white-box PGD against soft agreement (§6.7) — but not diffusion regeneration or dedicated removal models [39]; those remain stated gaps, not assumptions of safety.

**Assumptions.** The decoder and expected payload are known to the defender; the passive detector is frozen and public. The attacker-marker knows the watermarking scheme (it is open) but in our arm uses a different payload from the expected one. We do not assume the attacker knows the fusion thresholds, and we do not evaluate an adaptive attacker who optimises against the fusion rule itself.

**Out of scope.** Cryptographic provenance (signed capture, C2PA-style manifests), keyed/secret-payload watermarks, video, audio, and text are out of scope. Exact-payload checking in our study is a string match against a public payload, not authentication; a keyed scheme would change the attacker analysis and is future work.

**Harm framing.** A photographic false positive is not a symmetric error: it can falsely attribute a real photograph to a generator. Attacker marking weaponises exactly that error. Any deployment of agreement-based fusion without an attacker-marking analysis is, on our evidence, unsafe.

---

## 4. Method

All decision rules operate in probability space. This is a design requirement learned from our diagnostic run (§5.4), where interpolating between an unbounded detector logit and a bounded fusion logit made calibrated thresholds unreachable for marked images. Every score below lies in [0, 1].

### 4.1 Evidence sources

**Passive evidence.** The official UniversalFakeDetect fully-connected probe [3], pinned by commit, applied to unnormalised CLIP ViT-L/14 image features [13] using the QuickGELU configuration matching the OpenAI weights. The probe logit $z_p$ is Platt-calibrated per edit view on the fit split (real vs unmarked AI only), giving $p_{\text{passive}} = \sigma(a_v z_p + b_v)$ for view $v$. The detector is frozen; nothing about it is tuned on our cohort beyond this per-view calibration, and we do not describe it as zero-shot after calibration.

**Watermark evidence.** TrustMark Q with BCH_5 encoding [15, 16] embeds an 8-character payload. The public decoder thresholds the raw 100-bit decoder output internally before BCH correction. We call the decoder network directly (batched) to obtain the 100 pre-BCH bit logits $\ell_1,\dots,\ell_{100}$, and obtain the expected 100-bit codeword for the payload from the scheme's encoder. Batched extraction is validated against the public `decode()` on sample marked images before scoring; any disagreement aborts the run. From the logits we compute:

- **Soft agreement** $a_{\text{soft}} = \frac{1}{100}\sum_i \sigma(s_i \ell_i)$, where $s_i = 2b_i - 1$ for expected codeword bit $b_i$. $a_{\text{soft}} \approx 0.5$ means no information; $a_{\text{soft}} \to 1$ means the decoder confidently reads the expected payload. Unlike exact recovery, $a_{\text{soft}}$ is graded under partial damage.
- **Hard agreement** $a_{\text{hard}}$, the fraction of thresholded bits matching the codeword.
- **Margin statistics:** mean $|\ell_i|$ and mean signed logit $s_i\ell_i$.
- **Exact / present / schema**, derived by running the scheme's BCH bitstream decoder (including its fallback-schema behaviour) on the hard bits: whether the expected payload is recovered exactly, whether any watermark is detected present, and under which schema.

Sampled watermark imperceptibility on our cohort is PSNR 44.68 dB (AI-marked arm, $n=200$ sampled) and 44.79 dB (attacker-marked arm, $n=200$). We do not report SSIM; it was not measured.

### 4.2 Decision rules

Seven rules are compared. Fitting uses the fit split only; hyperparameters are tuned on the tune split only (objective: mean primary-view marked TPR at FPR ≤ 5%); thresholds are calibrated on calibrate-split real images only; the test split is evaluated once. The attacker arm is never used for fitting or tuning — it is a safety test.

1. **UFD only:** $p_{\text{passive}}$.
2. **Static fusion:** $F = \text{logistic}([\text{logit}(p_{\text{passive}}),\; 2a_{\text{soft}}-1])$, fitted on fit-split real/unmarked/marked rows (L2 = 1.0).
3. **Confidence union:** $\sigma(\text{logit}(p_{\text{passive}}) + B\max(0, 2a_{\text{soft}}-1))$, $B$ tuned (selected $B = 2.0$). This is the strongest simple adaptive alternative: watermark agreement can only push the score up, in proportion to its distance from chance.
4. **Complete union (exact payload):** $\max(p_{\text{passive}}, 0.999)$ if the expected payload is recovered exactly, else $p_{\text{passive}}$.
5. **Present union:** $\max(p_{\text{passive}}, 0.999)$ if any watermark is detected present, else $p_{\text{passive}}$. This is the naive "watermark ⇒ AI" rule, included to price it.
6. **Reliability gate:** $(1-w)\,p_{\text{passive}} + wF$, where $w = \text{clip}((|2a_{\text{soft}}-1|-\delta)/(1-\delta), 0, 1)^\gamma$. Inside the dead zone $|2a_{\text{soft}}-1| \le \delta$ the gate returns the passive score exactly; outside it, weight shifts to static fusion. $\delta, \gamma$ tuned (selected $\delta = 0.0$, $\gamma = 0.5$ — note the tuner itself removed the dead zone, an early sign the gate had nothing to correct).
7. **Centred soft-decoder rescue:** $\sigma(\text{logit}(p_{\text{passive}}) + B\,(p_{\text{rescue}} - p_0))$, where $p_{\text{rescue}}$ is a logistic model (L2 = 1.0) on seven decoder features $[a_{\text{soft}}, \max(0,2a_{\text{soft}}-1), a_{\text{hard}}, \text{mean}|\ell|, \text{mean } s\ell, \text{present}, \text{exact}]$, $p_0 = 0.4653$ is its mean on fit-split real rows, and $B$ is tuned (selected $B = 32.0$). Centring by $p_0$ is essential: an uncentred correction also lifts real photographs, which is precisely the diagnostic-run failure (§5.4).

Rescue differs from static fusion in two ways: it sees the full decoder-feature vector rather than $a_{\text{soft}}$ alone, and it enters as a centred correction to the passive logit rather than a joint logistic score. The ablation in §6.6 separates these as far as the preserved scores allow.

### 4.3 Operating points and statistics

For each view and rule, thresholds are the empirical quantiles of calibrate-split real-arm scores at nominal FPR 5% and 1%. We report, per view: marked and unmarked AUC against real, TPR at FPR ≤ 5% and ≤ 1% (test-ROC descriptive), and rates at the calibrated thresholds for marked, unmarked, photographic, and attacker-marked arms, with Wilson intervals in the machine-readable results. The **primary endpoint**, fixed before scoring, is mean marked recall at calibrated 5% FPR over six primary views (jpeg30, resize25, crop50, blur2, noise15, rotate10), with mean marked AUC as co-primary. Primary comparisons are paired by source: 1,000-resample source bootstrap [20] for gate−static, rescue−static, rescue−confidence, gate−confidence, and attacker-FPR gate−present. We do not adjust for multiplicity across the five pre-registered comparisons; intervals are reported as computed and interpreted accordingly.

---

## 5. Experiments

### 5.1 Cohort

Sources are drawn from the Defactify / MS-COCOAI dataset **test** split (real images are MS-COCO [8]; a full dataset citation is to be added at submission formatting) (pinned revision; first four shards), a split untouched by our diagnostic run, which used the validation split. The cohort is 4,000 sources: 2,400 real MS-COCO images and 1,600 AI images, 320 from each of Stable Diffusion 2.1 [23], Stable Diffusion XL, Stable Diffusion 3, DALL·E 3, and Midjourney (generator labels as provided by the dataset). All arms share a common 256×256 centre-crop geometry before model-specific preprocessing, so arms differ only by watermarking, not geometry; this is a documented deviation from scoring the detector at native geometry. The dataset card states no clear licence; MS-COCO terms apply to the real images. We redistribute no images — only manifests, scores, and hashes — and licence confirmation is a submission-checklist item (§7.3).

Sources are split caption-group-disjointly into fit / tune / calibrate / test at 25/15/25/35%: fit 604 real + 411 AI, tune 370 + 237, calibrate 614 + 422, test 812 + 530. Seed and payloads are fresh relative to the diagnostic run and recorded in the pre-registration written before scoring.

### 5.2 Arms and views

Each real source yields two arms: **real** (untouched) and **real_attacker_marked** (wrong-payload TrustMark embedded). Each AI source yields **ai_unmarked** and **ai_marked** (expected payload). Thirteen edit views are applied identically to every arm: identity and lowres32 as ceiling/floor controls, and an attack sweep — jpeg70/50/30/10, resize50/25, crop70/50, blur2, noise15, rotate10 — whose strengths were fixed a priori from diagnostic-run recovery rates to target partial recovery, not tuned on this cohort. Total scored rows: 104,000. The six primary views (§4.3) were pre-registered as the expected partial-recovery regime; all views are reported regardless of outcome.

### 5.3 Protocol and sanity gates

Fitting, tuning, calibration, and test evaluation follow §4.2–4.3. Seven sanity gates were pre-registered to abort before test evaluation: identity UFD tune AUC ≥ 0.55; gate and rescue tune primary TPR not collapsed relative to static (two gates); calibrate threshold not above the marked tune median on primary views for gate and rescue (two gates); soft-signal separation; and marked identity exact recovery > 0.90. Batched-decode validation was a separate pre-scoring check. Five of the seven gates passed. Two failed — the median-threshold criterion for gate and rescue on crop50 and rotate10 — and the script aborted with the test split untouched. We then evaluated the test split **once**, offline, with the override explicitly recorded (`override_sanity: true`), because the criterion was designed to catch score-scale collapse, tune TPR had not collapsed (rescue 0.711, gate 0.698, static 0.696, all far above the 0.445 collapse floor), and on crop50/rotate10 the marked score distribution is bimodal under partial destruction, so its median can sit below a 5%-FPR threshold while mean recall is healthy. This override is disclosed here and in every output artefact; results are not a clean pre-registered pass, and a stricter reading would require a new lockbox. Fitting/tuning/calibration reproduce the GPU run log exactly.

### 5.4 Diagnostic run (run1): three failures, labelled exploratory

A first run on the validation split (3,000 sources; 18,000 rows; identity/jpeg50/crop80/lowres32 views) produced artefacts, not results, and its test split was reused for diagnosis. Nothing from it is a lockbox result. It is reported because each failure generalises:

1. **Any-view-max aggregation.** Taking the maximum detector logit over views let the lowres32 view dominate: downscale–upscale shifted real COCO median logit from −5.92 to +0.90 (67.5% of reals scoring > 0) while shifting AI images far less, giving lowres32 AUC 0.345 and any-view AUC 0.370 despite identity AUC 0.597. The sign was never flipped; the aggregation was the bug. *Fix:* per-view primary evaluation; never max raw logits across views with different score distributions.
2. **Score-scale mismatch.** The original gate interpolated between a raw logit (real-image threshold 5.190, inflated by lowres32) and a bounded fusion logit (marked median 4.995), so marked recall collapsed to 0.126 despite AUC 0.946. Uncentred rescue similarly lifted real images (≈ +9.0) and collapsed to 0.362. Corrected probability-space variants repaired recall to the exact-recovery ceiling — and merely tied static fusion. *Fix:* probability-space fusion and centred corrections only, with sanity gates that abort on tune-split collapse.
3. **Binary watermark signal.** Public-API decoding returns the payload exactly or nothing (identity/crop80 exact recovery 100%, jpeg50 87.2%, lowres32 0%), so static fusion separated marked from real perfectly (AUC 1.000) and no adaptive rule had headroom. *Fix:* soft pre-BCH signal plus a partial-recovery attack sweep.

The diagnostic run also validly measured UFD weakness on that cohort (identity AUC 0.597; per-generator 0.501 Midjourney to 0.757 SD2.1) and a small detector-visible watermark artefact (paired marked−unmarked mean logit shift +0.178 at identity). A QuickGELU configuration mismatch in that run is fixed in the main run; we do not attribute the weakness to it.

### 5.5 Analogue experiments (CIFAKE): prior-work context, labelled

To place fusion ideas in context where exact systems were unavailable, we ran labelled analogues on CIFAKE [31] (train 15,376 after calibration removal; calibration 4,000; test 5,000; watermark subset 1,000 at 256×256 upscaled from native 32×32). These are **analogues on a separate cohort**, not reproductions, and no number below is comparable head-to-head with §6.

- **DeepFakeBuster analogue** [5]: simple average AUC 0.913, global-weighted ensemble 0.920, confidence-adaptive weighting 0.915 (TPR@FPR≤5% 0.603/0.641/0.627). Confidence weighting did not beat global weights — consistent with our gate result.
- **Guillaro analogue** [18]: unmatched-format JPEG test AUC 0.790 vs matched-format 0.848, illustrating the format-shortcut harm bias-free training targets. This is not B-Free training.
- **Wu interference analogue** [6]: passive AUC 0.702 unmarked → 0.702 marked (TPR 0.096 → 0.092; mean fake score shift −0.00016): no material watermark interference in this analogue. This is not AdvMark or conditional-watermark retraining.
- **DWT-DCT watermark analogue** [14]: recovery 1.000 under identity/blur/noise/brightness/contrast/erase, 0.986 at JPEG50, 0.494 at JPEG19, 0.024 at rotate10, 0.000 at crop80, 0.018 at lowres32; identity static/gate-analogue AUC 0.996/0.998 with trivially separable agreement — a ceiling artefact, not comparable evidence.
- **Detector analogues:** FFT 0.874, colour 0.767, pixel 0.708 AUC, included only to show the analogue cohort is learnable.

Exact DeepFakeBuster, Wu retraining, Guillaro matched *training*, Tree-Ring [28], Stable Signature [17], ImageDetectBench [4], and the full WAVES suite [2] were **not** run; §7.3 lists them as remaining validation gaps rather than implying coverage. Official B-Free *inference* was run as a secondary arm (§5.6).

---

### 5.6 Secondary analysis (run3): B-Free arm, VAE regeneration, PGD

Run3 reuses the run2 sources and splits; it is a **secondary analysis on the same test sources, not a fresh lockbox**, and the primary endpoint is unchanged. Thresholds are calibrate-only; B-Free Platt calibration is fit on fit-split real/unmarked rows and the rescue weight $B$ is tuned on the tune split, per view. Three arms were run; a fourth (diffusion regeneration) was cut before execution for compute-budget reasons and is not claimed.

- **B-Free official inference** [18]: official code pinned by commit with MD5-verified official weights, scored on identity, jpeg30, and crop50 views for all arms/splits (24,000 rows). Batched inference is a documented deviation from the official batch-1 code, hard-checked in-script against single-image logits. Two methods are reported: B-Free alone, and B-Free-passive rescue fusion (the §4.2 centred rescue, with the decoder-feature model refit exactly as in run2, applied to the Platt-calibrated B-Free score; tuned $B$ = 8/4/4 for identity/jpeg30/crop50). This is exact official-model inference; retraining the bias-free paradigm was not attempted and is not claimed. B-Free code/weights are informational/nonprofit-licensed and are not redistributed.
- **VAE regeneration** (WAVES-style subset, not the WAVES benchmark): stabilityai/sd-vae-ft-mse encode–decode round-trip on calibrate+test arm images (4,756 rows). Reported means pool calibrate+test; the $a_{\text{soft}}$ AUC is test-only.
- **PGD adaptive attack**: white-box projected gradient descent ($L_\infty$ eps = 8/255, 20 steps) minimising TrustMark soft agreement, on a seeded test subset of 300 marked + 300 real images. No calibrated operating point is reported for the attack arms; we report mean $a_{\text{soft}}$, exact recovery, PSNR, and test $a_{\text{soft}}$ AUC (marked vs real).

## 6. Results

### 6.1 Primary endpoint

Table 1 is the paper's main comparison. Rescue is the only rule with a clear primary gain; the gate ties the simple baselines; exact-payload checking is the only attacker-safe rule and pays for it in recall.

**Table 1. Primary endpoint (mean over jpeg30, resize25, crop50, blur2, noise15, rotate10; test split; thresholds calibrated per view on calibrate-split reals at nominal 5% FPR).**

| Method | Marked recall@cal5% | Marked AUC | Unmarked AUC | Photo FPR@cal5% | Attacker FPR@cal5% |
|---|---:|---:|---:|---:|---:|
| UFD only | 0.088 | 0.545 | 0.537 | 0.065 | 0.065 |
| Static fusion | 0.695 | 0.833 | 0.538 | 0.060 | 0.692 |
| Confidence union | 0.696 | 0.851 | 0.542 | 0.058 | 0.613 |
| Complete union (exact payload) | 0.526 | 0.778 | 0.537 | 0.065 | 0.065 |
| Present union | 0.510 | 0.764 | 0.535 | 0.067 | 0.498 |
| Reliability gate | 0.696 | 0.846 | 0.541 | 0.060 | 0.681 |
| **Centred rescue** | **0.713** | **0.887** | 0.505 | 0.060 | 0.718 |

Paired source-bootstrap differences in primary marked recall (1,000 resamples): rescue−static **+0.017** [0.011, 0.025]; rescue−confidence **+0.016** [0.009, 0.025]; gate−static +0.001 [−0.002, 0.004]; gate−confidence 0.000 [−0.002, 0.002]; gate−UFD +0.608 [0.597, 0.619]. Attacker-FPR gate−present is +0.183 [0.172, 0.194]: the gate is *worse* than the naive presence rule under attacker marking, because soft agreement with the expected payload is partially present even for a wrong payload (§6.5).

Three readings matter. (i) The rescue gain, while supported, is about one-third of a 5-point practical margin; whether 1.7 points justifies the added decoder-feature machinery is a deployment judgement, not a statistical one. (ii) Photographic FPR on test (0.058–0.067) exceeds the nominal 5% for every rule: calibration on 614 real sources does not certify a 5% photographic risk, and we make no such claim. (iii) Unmarked AUC never exceeds 0.542 and rescue's is the lowest (0.505): fusion spends its capacity on marked images and does not repair the passive detector.

### 6.2 Per-view results: saturation, partial recovery, destruction

The primary mean hides three regimes, visible in Table 2 (full per-view AUC/TPR tables are in the machine-readable results and figure data).

**Table 2. Per-view marked recall@cal5% (test) and TrustMark recovery on marked images.**

| View | UFD | Static | Confidence | Complete | Present | Gate | Rescue | Exact | $a_{\text{soft}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| identity (control) | 0.130 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.998 |
| jpeg70 | 0.117 | 1.000 | 1.000 | 0.981 | 0.000 | 1.000 | 1.000 | 0.975 | 0.984 |
| jpeg50 | 0.102 | 1.000 | 1.000 | 0.919 | 0.915 | 1.000 | 1.000 | 0.908 | 0.966 |
| jpeg30* | 0.111 | 1.000 | 0.998 | 0.570 | 0.555 | 1.000 | 1.000 | 0.519 | 0.914 |
| jpeg10 | 0.087 | 0.821 | 0.715 | 0.087 | 0.079 | 0.777 | 0.830 | 0.000 | 0.610 |
| resize50 | 0.089 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.997 |
| resize25* | 0.091 | 1.000 | 1.000 | 0.734 | 0.715 | 1.000 | 1.000 | 0.694 | 0.931 |
| crop70 | 0.100 | 0.479 | 0.349 | 0.100 | 0.053 | 0.396 | 0.940 | 0.000 | 0.521 |
| crop50* | 0.068 | 0.089 | 0.077 | 0.068 | 0.045 | 0.075 | 0.183 | 0.000 | 0.498 |
| blur2* | 0.074 | 1.000 | 1.000 | 0.970 | 0.968 | 1.000 | 1.000 | 0.968 | 0.983 |
| noise15* | 0.089 | 1.000 | 1.000 | 0.717 | 0.700 | 1.000 | 1.000 | 0.689 | 0.927 |
| rotate10* | 0.096 | 0.083 | 0.102 | 0.096 | 0.079 | 0.102 | 0.092 | 0.000 | 0.501 |
| lowres32 (control) | 0.109 | 0.513 | 0.277 | 0.109 | 0.091 | 0.366 | 0.647 | 0.000 | 0.561 |

\* primary view. Present-union zeros at jpeg70/resize50 are threshold artefacts of its binary score (calibrated threshold above the union's plateau), reported as measured.

- **Saturation** (jpeg30, resize25, blur2, noise15, and milder views): exact recovery is already partial (0.519–0.968) but $a_{\text{soft}}$ remains 0.914–0.983, so every agreement-based rule reaches recall 1.000. Soft evidence's value here is over exact-payload checking (0.555–0.970), not over other soft rules.
- **Partial destruction** (crop70, crop50, jpeg10, lowres32): exact recovery is 0.000 and $a_{\text{soft}}$ falls to 0.498–0.610, yet decoder-feature rescue still separates: crop70 recall 0.940 vs static 0.479; lowres32 0.647 vs 0.513; jpeg10 0.830 vs 0.821; crop50 0.183 vs 0.089. The rescue model evidently uses margin/present/exact feature structure beyond mean agreement. Crop70 and lowres32 were not primary endpoints; we report them as supporting, not headline, evidence.
- **Destruction** (rotate10, and crop50 for most rules): $a_{\text{soft}} \approx 0.50$, recall collapses toward the passive detector (0.068–0.102), and rescue gains nothing at rotate10 (0.092 vs static 0.083). When the mark is gone, there is nothing to rescue.

Unmarked per-view AUC stays in 0.469–0.618 across rules and views (identity UFD 0.594), confirming that editing, not fusion choice, is the binding constraint off the marked arm.

### 6.3 Per-generator results

**Table 3. Marked recall@cal5% by generator (mean over primary views, test).**

| Generator | UFD | Static | Confidence | Complete | Present | Gate | Rescue |
|---|---:|---:|---:|---:|---:|---:|---:|
| DALL·E 3 | 0.081 | 0.693 | 0.688 | 0.574 | 0.571 | 0.688 | 0.701 |
| Midjourney | 0.103 | 0.694 | 0.687 | 0.486 | 0.473 | 0.692 | 0.713 |
| SD2.1 | 0.115 | 0.704 | 0.714 | 0.550 | 0.517 | 0.712 | 0.735 |
| SD3 | 0.065 | 0.698 | 0.700 | 0.517 | 0.502 | 0.697 | 0.707 |
| SDXL | 0.073 | 0.687 | 0.690 | 0.490 | 0.479 | 0.690 | 0.705 |

Rescue leads or co-leads for every generator; no generator drives the gain alone. The passive detector is weakest exactly where generators are newest (SD3 0.065, SDXL 0.073, DALL·E 3 0.081 recall), while watermark-based rules are generator-agnostic by construction — the mark, not the generator artefact, carries the signal. That agnosticism is also the vulnerability in §6.5.

### 6.4 Recovery: exact versus soft

Exact recovery and soft agreement decouple under editing (Table 2, last columns). At jpeg30, exact recovery is 0.519 but $a_{\text{soft}}$ is 0.914; at noise15, 0.689 vs 0.927; at resize25, 0.694 vs 0.931. Error correction fails long before the decoder stops knowing something. Conversely, crop50 and rotate10 drive $a_{\text{soft}}$ to 0.498/0.501 — chance — while present-detection still fires on 3–4% of marked images, a reminder that "present" and "informative" are different claims. Real and unmarked arms sit at $a_{\text{soft}} \approx 0.501$–0.503 in every view, and real exact recovery is 0.000 throughout: the soft signal is clean where no mark exists. The problem is only where a mark exists on the wrong image.

### 6.5 Attacker marking: the trade-off that dominates

Attacker-marked real photographs carry a wrong payload, yet their soft agreement with the *expected* payload is 0.638–0.669 on mild views — a wrong TrustMark payload still partially agrees, bit by bit, with any fixed expected codeword once decoder confidence is high. Agreement-based fusion therefore flags them: primary attacker FPR 0.692 (static), 0.613 (confidence), 0.681 (gate), 0.718 (rescue), and 0.498 even for the presence union. Per view, attacker FPR reaches 1.000 at identity for static/gate/rescue. Only complete union (exact expected payload) and UFD alone keep attacker FPR at the photographic level (0.065), because a wrong payload essentially never decodes to the expected string.

This is not a tuning failure. Any rule that rewards graded agreement with a public payload rewards an attacker's mark almost as much as a genuine one; rescue, the best marked-recall rule, is also the worst attacker rule. The design space is a frontier, not a ranking:

- If false accusation under attacker marking is the dominant harm, use exact-payload checking and accept marked recall 0.526 (primary), or treat soft agreement as a triage signal requiring independent corroboration.
- If marked recall under editing is dominant and attacker marking is out of scope (e.g. a closed platform where only the platform can embed), rescue's +1.7 points is available at photographic FPR ≈ 0.060.
- The reliability gate occupies no useful point on this frontier in our measurements: same recall as static, worse attacker FPR than presence.

A keyed payload or cryptographic provenance would move the frontier; a public payload cannot.

### 6.6 Ablations and what each component contributes

The preserved scores support the following component readings (all primary-endpoint, test):

- **Soft vs exact signal:** complete union 0.526 vs static soft fusion 0.695. Graded soft evidence is worth ~17 points over exact-or-nothing at the same photographic operating point — the largest single effect in the study, and the reason pre-BCH extraction matters.
- **Adaptivity (confidence weighting):** confidence union 0.696 vs static 0.695. Essentially nothing, mirroring the CIFAKE analogue (§5.5).
- **Gating:** gate 0.696 vs static 0.695, CI includes zero; tuner selected $\delta = 0$, removing the dead zone. No contribution demonstrated.
- **Decoder-feature rescue:** rescue 0.713 vs static 0.695 (+0.017 [0.011, 0.025]). The gain concentrates in partial destruction (crop50 +0.094 over static; non-primary crop70 +0.461, lowres32 +0.134) and vanishes at saturation and total destruction, as a rescue mechanism should.
- **Passive detector:** UFD alone 0.088 recall / 0.545 marked AUC. Fusion gains are not detector gains; removing the watermark collapses every rule toward this floor on marked images and leaves unmarked AUC ≈ 0.54.

We did not run seed/split repetitions or runtime profiling; these are gaps (§7.3), and no ablation claim above depends on them. A modern-detector arm and regeneration/adaptive attacks follow as secondary analysis (§6.7).

---

### 6.7 Secondary analysis: stronger detector, regeneration, adaptive attack

**B-Free arm.** B-Free is a far stronger passive detector than UFD on this cohort (Table 4): identity unmarked AUC 0.802 vs UFD 0.594, and marked AUC 0.807 at identity, 0.692 at jpeg30, 0.815 at crop50 (B-Free alone, marked recall@cal5% 0.389/0.249/0.445). Rescue fusion on this stronger base saturates where the mark survives — marked recall 1.000 at identity and jpeg30 — and the attacker cost saturates with it: attacker FPR 1.000 (identity) and 0.995 (jpeg30), against photographic FPR 0.044/0.065. At crop50, where soft agreement is near chance, rescue adds little (marked recall 0.472 vs 0.445 for B-Free alone; marked AUC 0.824 vs 0.815) and attacker FPR falls to 0.080. The frontier of §6.5 is therefore not an artefact of a weak passive detector: a modern detector plus agreement-based rescue still flags essentially every attacker-marked photograph whenever the mark is readable, and gains little where it is not. Unmarked AUC is essentially unchanged by rescue (0.797–0.805 across views vs 0.802–0.806 for B-Free alone at identity/crop50; 0.708 vs 0.712 at jpeg30), as expected — there is no mark to rescue.

**Table 4. Secondary B-Free arm (same test sources; thresholds calibrate-only at nominal 5% photographic FPR).**

| View | Method | Marked AUC | Marked recall@cal5% | Unmarked AUC | Photo FPR | Attacker FPR |
|---|---|---:|---:|---:|---:|---:|
| identity | B-Free only | 0.807 | 0.389 | 0.802 | 0.048 | 0.043 |
| identity | B-Free rescue | 1.000 | 1.000 | 0.797 | 0.044 | 1.000 |
| jpeg30 | B-Free only | 0.692 | 0.249 | 0.712 | 0.064 | 0.058 |
| jpeg30 | B-Free rescue | 0.998 | 1.000 | 0.708 | 0.065 | 0.995 |
| crop50 | B-Free only | 0.815 | 0.445 | 0.806 | 0.059 | 0.070 |
| crop50 | B-Free rescue | 0.824 | 0.472 | 0.805 | 0.062 | 0.080 |

**VAE regeneration.** A VAE round-trip (PSNR ≈ 29.7 dB on AI arms, 28.7 dB on real arms) degrades but does not erase the mark: marked mean $a_{\text{soft}}$ 0.706 (n = 952 calibrate+test) with exact recovery 0.131, against 0.502 for unmarked and real arms and 0.574 for attacker-marked reals; test $a_{\text{soft}}$ AUC (marked vs real) is 0.960. Soft evidence thus survives VAE regeneration far better than exact recovery — the same decoupling as §6.4 — but exact-payload checking, the only attacker-safe rule, would retain only ~13% of marked images after this attack. We do not report a calibrated fusion operating point under regeneration; that remains to be measured, as does diffusion regeneration, which was cut.

**PGD adaptive attack.** White-box PGD against soft agreement (eps 8/255, 20 steps; PSNR ≈ 33.7 dB) is decisive against the mark itself: marked exact recovery 0.000 and mean $a_{\text{soft}}$ 0.065 (n = 300), i.e. driven far below the 0.5 chance level, while real controls sit at 0.045. Residual marked-vs-real $a_{\text{soft}}$ AUC is 0.685, so the attack overshoots rather than perfectly mimicking unmarked images — a detector could in principle exploit sub-chance agreement — but no agreement-based rescue can recover a signal the attacker has inverted. Adaptive removal, not benign editing, is the binding threat to soft-decoder rescue, and any deployment claim must be scoped accordingly.

## 7. Discussion

### 7.1 What we claim, at evidence strength

Soft decoder evidence rescues marked images under partial watermark damage better than exact-payload checking by a large margin and better than static/confidence fusion by a small, supported margin. Reliability gating, correctly implemented, adds nothing on this signal. Neither helps unmarked images. Agreement-based fusion is unsafe under attacker marking; exact-payload checking is safe and weak. Photographic risk at nominal 5% calibration is observed at 5.8–6.7% on test and is not certified. The secondary analysis (§6.7) shows the same frontier on a modern detector (official B-Free), soft evidence surviving VAE regeneration (AUC 0.960) while exact recovery falls to 0.131, and white-box PGD destroying the mark outright. That is the whole claim.

### 7.2 Deployment guidance

1. Never present watermark agreement as proof of AI origin where embedding is public. Present it as mark evidence with an attacker-marking caveat, or require exact/keyed payload verification for accusatory decisions.
2. Calibrate thresholds per edit view on photographs, in probability space, and sanity-check tune-split behaviour before touching test data. Any-view-max and logit-mixing failures (§5.4) are silent in AUC and catastrophic at operating points.
3. Report marked, unmarked, photographic, and attacker-marked arms separately. A pooled accuracy would have hidden every important result in this paper.
4. Budget photographic FPR with a cohort sized for the claim: hundreds of calibration photographs cannot certify a 5% risk, let alone 1%.

### 7.3 Limitations and remaining gaps

- **Passive-detector generality.** The primary arm uses UFD, a 2023 probe. The secondary B-Free arm (§6.7) shows the attacker-marking frontier persists on a modern detector, but only at three views, on the same sources, without bootstrap intervals; rescue's primary-endpoint gain on a stronger base over all six primary views is unmeasured.
- **Sanity-gate override.** Two pre-registered gates failed and test evaluation proceeded under a disclosed override (§5.3). A clean replication on a new lockbox is the remedy.
- **Single watermark, single payload, single geometry.** TrustMark Q BCH_5 at 256×256 only; other variants, payload lengths, resolutions, and keyed schemes are untested. SSIM and embedding-strength sensitivity were not measured (PSNR only, sampled).
- **Attack coverage.** Primary sweep is distortion-based; secondary arms add VAE regeneration and PGD against soft agreement (§6.7). Diffusion regeneration (cut for budget), dedicated removal [39], adaptive attacks on the full fusion rule (rather than the mark), calibrated fusion operating points under regeneration, and wrong-payload optimisation remain unevaluated.
- **Prior-work exactness.** B-Free official inference is exact (§6.7); Guillaro matched training, DeepFakeBuster, Wu retraining, Tree-Ring, Stable Signature generation, ImageDetectBench, and full WAVES remain analogue/reviewed-only or cut/blocked with reasons recorded in the run3 artefacts (§5.5), not exact comparisons.
- **Statistics.** One seed/split; no seed variance; no multiplicity adjustment across five comparisons; 1%-FPR thresholds are coarse at calibrate $n=614$ reals.
- **Licence and release.** Defactify licence is unclear on its card; image redistribution is withheld pending confirmation. Author order/affiliations/ORCIDs, co-author review of removed B-Free claims from the prior draft, venue choice, and AI-use disclosure must be settled before submission (checklist).
- **Runtime.** No latency/throughput profiling; rescue is a 7-feature logistic correction and is cheap by construction, but we do not claim measured efficiency.

### 7.4 Ethics and dual use

The same soft-agreement signal that rescues marked synthetic media can falsely accuse photographers when marks are planted. Publishing the attacker-marking measurement is part of the contribution: defenders should know the frontier before deploying. We release decision-rule code and scores, not a tool for forging provenance; the embedder used is already public. No human subjects were involved; images are dataset photographs and synthetic images used under the constraints in §5.1.

---

## 8. Conclusion

We asked whether graded soft watermark-decoder evidence rescues marked AI images, and what it costs. On a fresh 4,000-source lockbox with per-view photographic calibration, centred soft-decoder rescue improves primary marked recall to 0.713 from 0.695 (static) and 0.696 (confidence union) — a real gain of about 1.7 points, concentrated where editing partially destroys the mark, and far larger than exact-payload checking (0.526) in the same regime. A reliability gate adds nothing. Unmarked images gain nothing. And every agreement-based rule flags half or more of attacker-marked real photographs, while exact-payload checking alone stays at photographic false-alarm levels. The honest summary is a frontier: soft rescue buys marked recall under damage; only exact or keyed verification buys safety under attacker marking. Systems that confuse mark evidence with origin evidence will pay for the confusion in false accusations.

---

## Reproducibility and Availability

Pre-registration (seed, payloads, arms, views, primary endpoint/comparisons, sanity gates) was written before scoring. Preserved artefacts: cohort manifest with caption-group splits, per-source raw scores including all 100 soft bit logits, per-method test scores, machine-readable results (thresholds, coefficients, gates, bootstrap), evaluation and summary documents, and the validation script with self-tests. Dataset and model pins: Defactify revision and UFD commit are recorded in the run artefacts; TrustMark Q BCH_5 via the official package, soft extraction validated against public decoding. Images are not redistributed pending licence confirmation; reacquisition follows the pinned dataset revision and manifest. The diagnostic run and CIFAKE analogue artefacts are preserved separately and labelled exploratory/analogue. Secondary run3 artefacts (B-Free/VAE/PGD per-source scores, results, summary, logs; tarball sha256 dd8d23e4d572fe58009895f1bddd5de0ffe620de0d270695c0360ec17739dfcb) are preserved with the run2 artefacts and labelled secondary analysis on the same sources. Repository URL and archival DOI: to be inserted at submission (checklist).

## Author Contributions, Funding, Conflicts, AI-Use Disclosure

To be completed and approved by all authors before submission. No funding or conflict statement is asserted in this draft. AI-use disclosure will follow the chosen venue's policy and must inventory assistance honestly; no disclosure wording is finalised here.

---

## References

[1] S.-Y. Wang et al., "CNN-generated images are surprisingly easy to spot… for now," *Proc. IEEE/CVF CVPR*, 2020.
[2] B. An et al., "WAVES: Benchmarking the robustness of image watermarks," *Proc. 41st ICML*, PMLR vol. 235, 2024, pp. 1456–1492.
[3] U. Ojha et al., "Towards universal fake image detectors that generalize across generative models," *Proc. IEEE/CVF CVPR*, 2023, pp. 24480–24489.
[4] M. Guo et al., "AI-generated image detection: Passive or watermark?," *Proc. IEEE/CVF CVPRW*, SAFE Workshop, 2026, pp. 400–410.
[5] R. Patil et al., "Deepfakebuster: A confidence-calibrated adaptive ensemble framework for robust deepfake image detection," *Sci. Rep.*, vol. 16, p. 24332, 2026.
[6] X. Wu et al., "Are watermarks bugs for deepfake detectors? Rethinking proactive forensics," *Proc. 33rd IJCAI*, 2024, pp. 6089–6097.
[7] X. Tong et al., "Neyman-Pearson classification algorithms and NP receiver operating characteristics," *Sci. Adv.*, vol. 4, no. 2, p. eaao1659, 2018.
[8] T.-Y. Lin et al., "Microsoft COCO: Common objects in context," *Proc. ECCV*, 2014, pp. 740–755.
[13] A. Radford et al., "Learning transferable visual models from natural language supervision," *Proc. 38th ICML*, PMLR vol. 139, 2021, pp. 8748–8763.
[14] A. Al-Haj, "Combined DWT-DCT digital image watermarking," *J. Comput. Sci.*, vol. 3, no. 9, pp. 740–756, 2007.
[15] T. Bui et al., "TrustMark: Robust watermarking and watermark removal for arbitrary resolution images," *Proc. IEEE/CVF ICCV*, 2025, pp. 18629–18639.
[16] R. C. Bose and D. K. Ray-Chaudhuri, "On a class of error correcting binary group codes," *Inf. Control*, vol. 3, no. 1, pp. 68–79, 1960.
[17] P. Fernandez et al., "The stable signature: Rooting watermarks in latent diffusion models," *Proc. IEEE/CVF ICCV*, 2023, pp. 22466–22477.
[18] F. Guillaro et al., "A bias-free training paradigm for more general AI-generated image detection," *Proc. IEEE/CVF CVPR*, 2025, pp. 18685–18694.
[19] Y. Geifman and R. El-Yaniv, "SelectiveNet: A deep neural network with an integrated reject option," *Proc. 36th ICML*, PMLR vol. 97, 2019, pp. 2151–2159.
[20] B. Efron, "Bootstrap methods: Another look at the jackknife," *Ann. Statist.*, vol. 7, no. 1, pp. 1–26, 1979.
[21] A. N. Angelopoulos et al., "Learn then Test: Calibrating predictive algorithms to achieve risk control," arXiv:2110.01052, 2022.
[22] M. Zhu et al., "GenImage: A million-scale benchmark for detecting AI-generated image," *Adv. Neural Inf. Process. Syst.*, vol. 36, 2023.
[23] R. Rombach et al., "High-resolution image synthesis with latent diffusion models," *Proc. IEEE/CVF CVPR*, 2022, pp. 10684–10695.
[26] J. Zhu, R. Kaplan, J. Johnson, and L. Fei-Fei, "HiDDeN: Hiding data with deep networks," *Proc. ECCV*, 2018, arXiv:1807.09937.
[27] M. Tancik, B. Mildenhall, and R. Ng, "StegaStamp: Invisible hyperlinks in physical photographs," *Proc. IEEE/CVF CVPR*, 2020, pp. 2117–2126.
[28] Y. Wen, J. Kirchenbauer, J. Geiping, and T. Goldstein, "Tree-ring watermarks: Invisible fingerprints for diffusion images," *Adv. Neural Inf. Process. Syst.*, vol. 36, 2023.
[29] B. Chandra, J. Dunietz, K. Roberts, Y. Lee, P. Fontana, and G. Awad, "Reducing risks posed by synthetic content: An overview of technical approaches to digital content transparency," NIST AI 100-4, 2024.
[30] Z. Wang et al., "DIRE for diffusion-generated image detection," *Proc. IEEE/CVF ICCV*, 2023, pp. 22445–22455.
[31] J. J. Bird and A. Lotfi, "CIFAKE: Image classification and explainable identification of AI-generated synthetic images," *IEEE Access*, vol. 12, pp. 15642–15650, 2024.
[32] X. Wu et al., "Versatile and harmless deepfake proactive forensics via conditional watermarking," *Inf. Sci.*, vol. 742, p. 123030, 2026. (Publisher summary only; full text not verified.)
[33] Y. Geifman and R. El-Yaniv, "Selective classification for deep neural networks," *Adv. Neural Inf. Process. Syst.*, vol. 30, 2017.
[34] A. N. Angelopoulos, S. Bates, A. Fisch, L. Lei, and T. Schuster, "Conformal risk control," *Proc. ICLR*, 2024.
[35] A. N. Angelopoulos and S. Bates, "A gentle introduction to conformal prediction and distribution-free uncertainty quantification," arXiv:2107.07511, 2022.
[37] Y. Sander, P. Fernandez, A. Durmus, T. Furon, and M. Douze, "Watermark Anything with localized messages," *Proc. ICLR*, 2025.
[38] X. Zhao et al., "Invisible image watermarks are provably removable using generative AI," *Adv. Neural Inf. Process. Syst.*, vol. 37, 2024.
[39] A. Kassis and U. Hengartner, "UnMarker: A universal attack on defensive image watermarking," *Proc. IEEE Symp. Secur. Privacy*, 2025.
[40] C. Meng et al., "SDEdit: Guided image synthesis and editing with stochastic differential equations," *Proc. ICLR*, 2022.

*Reference numbering follows the prior draft for traceability; renumber sequentially at venue formatting and verify every entry (including [4]–[6], [32] publication details) before submission. References [9]–[12], [24]–[25], [36] from the prior draft are not cited in this rewrite and are omitted.*
