# Q1-standard manuscript revision plan

**Paper:** “Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection”  
**Plan date:** 13 December 2026  
**Status:** Revision plan only. No result in this plan is new, and no acceptance at any venue is promised or implied.  
**Inputs read:** `files/paper-methodology/full-paper.docx` (293 paragraphs, ~12,800 words extracted, 40 references, Tables I–III in the extracted text) and the three audits in `files/prior-work-experiment/audit/` (`repo-evidence-audit.md`, `paper-prior-work-matrix.md`, `official-availability.md`, all dated 13 December 2026), plus `files/prior-work-experiment/PROTOCOL.md`.

> **Bottom line.** In its present form the manuscript is **not yet Q1-submittable**, not because the core idea is unpublishable, but because its headline evidence cannot currently be traced to the audited repository, its direct prior-work comparison is far narrower than its literature review, and its strongest claims are broader than its own negative results allow. The honest core is publishable in principle: a bounded, positive-only, dead-zone-fallback rescue that improves **marked-image** recall over internal fusion baselines, does not repair unmarked recall, beats the strongest internal analogue by less than the pre-set practical margin, and does not certify photographic risk. A Q1 revision must either (A) rebuild the evidence on a frozen, source-split lockbox with the minimum comparison set in §6, or (B) narrow every claim to what was actually run. Anything between those paths — literature-review breadth presented as experimental breadth — is the single most likely cause of rejection.

---

## 1. Evidence discipline: two tracks that must never be mixed

This is the gating issue for the whole revision. The audits establish two incompatible evidence tracks.

### Track D — Draft numbers (UNVERIFIED in the audited repo)

The `.docx` headline is a frozen **500-source** confirmation (100 each COCO, Open Images, BigGAN, ADM, VQDM; 3,200 received images; one hash-chosen payload): rescue marked recall **0.9050** vs full-feature fusion **0.807** (+0.0983 [0.0842, 0.1125]), vs tuned confidence union **+0.0233** [0.0125, 0.0342] (below the pre-set 0.05 practical target), unmarked recall **0.1775**, photographic any-view source FPR **0.0050**; independent risk check COCO FPR **0.0200**, upper limit **0.0504** against a 0.05 target (not certified). The repo audit searched `docs/ evidence/ manuscript/` for `0.9050`, `0.0983`, `0.1775` and found **no hits**. These figures exist only in the draft and sibling draft text files. **Until the originating run’s evidence (manifest, per-source scores, frozen thresholds, code version) is produced, every Track D number must be labelled unverified internally and must not appear in a submission as a confirmed result.**

### Track P6 — Phase 6 numbers (repo-evidenced, separate protocol)

Phase 6 is a **1,000-source** final test (200 each COCO, Open Images, BigGAN, ADM, VQDM; 11,200 received images in the primary TrustMark/ResNet comparison; three payloads; 2,000 paired source-bootstrap draws), with aggregate evidence in the repo. Primary rows (marked TPR / unmarked TPR): probe 0.0210/0.0246; static fusion 0.1189/0.0158; hard 13/16 gate 0.0210/0.0246; simple/tuned confidence 0.0385/0.0229; capped positive 0.0775/0.0238; reliability mixture 0.0906/0.0217; full-message union 0.7182/0.0246; **paired correction (proposed) 0.7440/0.0246**; full logistic 0.7690/0.0242 (ineligible on tuning, stronger on test). Photographic source FPR (proposed) 0.0375 [0.0200, 0.0575] (COCO 0/200, Open Images 15/200). Gain over union +0.0258 [0.0096, 0.0417]; full logistic exceeds proposed by 0.0250. UniversalFakeDetect (UFD) unmarked identity: native AUC 0.9192 / TPR 0.6317, common-input AUC 0.8915 / TPR 0.555; study probes on the same common identity images AUC 0.628 (ResNet) / 0.646 (CLIP).

**Rules (non-negotiable for the revision):**

1. Never average, pool, or compare Track D and Track P6 head-to-head. Protocols differ (500 vs 1,000 sources; one vs three payloads; 3,200 vs 11,200 images) and key quantities are incompatible (unmarked recall 0.1775 vs 0.0246; photographic FPR 0.0050 vs source FPR 0.0375).
2. The one number that traces across — UFD AUC ≈0.919 — is the **Phase 6 native-input, 1,000-source** result (0.9192), not a measurement inside the draft’s 500-source confirmation. Cite it only with that provenance.
3. Choose **one** primary evidence track for the submitted manuscript before rewriting results. The other track, if mentioned at all, is a clearly separated secondary/descriptive analysis with its own protocol box. Reviewers must never have to guess which N a number came from.
4. Phase 6 test sources are already scored. Any new comparison on them is secondary/descriptive, not a fresh confirmatory test, and needs its own pre-declared protocol and photographic calibration. “The test must not be used to repair a failed candidate.”
5. No per-image scores, images, embeddings, or checkpoints exist in the release snapshot (aggregate JSON/CSV only; only the two study linear probe heads are in-repo). Therefore no new threshold, ROC, subgroup, paired test, or new-method score can be produced from the repo alone. Every experiment in §6 requires either the excluded research archive (`outputs/` + `data/` caches) or licensed re-acquisition via `reproduction_index/` plus re-extraction. Budget and schedule must assume that.

**Decision required before any rewriting:** locate the Track D archive, or retire Track D and rebuild the paper around Track P6 plus new lockbox work. Writing around both is not an option.

---

## 2. What the paper actually is (contribution, restated narrowly)

Stated at the strength the evidence can support, the contribution is a **decision-layer** contribution, not a detector and not a watermark:

1. **Reliability-gated / bounded rescue fusion.** Watermark-decoder evidence may move a frozen passive detector’s decision only outside a dead zone around chance agreement (a = 1/2); the learned rescue adds a bounded (0 ≤ ℓr ≤ B), non-negative correction fitted on paired marked/unmarked sources with an explicit penalty on corrections applied to unmarked inputs, with exact fallback to the passive decision when decoder evidence is absent/untrustworthy.
2. **Matched real edits as a diagnostic.** The same edit applied to real and synthetic images from the same source, with size- and source-mass-matched controls, to separate “the edit fooled the detector” from “the detector never had generation evidence” (draft §4.1 reports large matched-edit effects; provenance per Track D/P6 must be fixed before reuse).
3. **Separated outcome reporting.** Message recovery, synthetic-image classification, abstention/coverage, marked vs unmarked recall, and photographic source-level false alarms reported as distinct quantities at matched operating points, rather than a single accuracy.

Everything else — TrustMark Q, the home-grown DWT–DCT mark, ResNet-18/CLIP ViT-B/32 frozen probes, UFD — is component or comparator, not contribution. The revision should say so explicitly; Q1 reviewers reward that clarity and punish its absence.

**Novelty risk to confront head-on:** confidence-weighted fusion, selective prediction/abstention, Neyman–Pearson thresholding, and conformal risk control are all established. The defensible novelty is the specific combination (bounded positive-only correction + dead-zone exact fallback + unmarked-harm penalty + paired marked/unmarked fitting + matched-edit diagnostic) **and** its measured harm profile. If the revision cannot articulate why that combination is not a re-parameterisation of tuned confidence union / complete-message union / capped-positive evidence — especially given Track D +0.0233 and Track P6 full-logistic superiority — a Q1 reviewer will classify it as incremental engineering.

---

## 3. Target venues: fit, quartile check, and sequencing

Quartile/scope checks below were made by web search on **13 December 2026**. Quartiles change annually and differ by system (Scimago SJR/Scopus vs Clarivate JCR) and by subject category; re-verify on the publisher/Scimago/JCR record immediately before submission and record the category relied upon. Secondary aggregators were used for quartile signals and publisher/ society pages for scope where available; treat aggregator figures as indicative, not authoritative. **No venue below is a prediction of acceptance.** Fees/APCs, page limits, and special-issue status were not verified here and must be checked on the publisher site before submission (show any foreign-currency fee with a BDT conversion when reporting to the authors).

| Venue | Quartile signal (checked 13 Dec 2026) | Scope fit for this paper | Realistic role in sequence |
|---|---|---|---|
| **IEEE Transactions on Information Forensics and Security (TIFS)** | Q1 signals in both JCR (Computer Science, Theory & Methods; Engineering, Electrical & Electronic) and Scopus categories. Society scope: “information forensics, information security, biometrics, surveillance…” | **Best topical fit.** Watermarking, multimedia forensics, detector harm, threat model, and low-FPR operation are core TIFS concerns. Also the most demanding: expects threat model, strong external baselines, attack evaluation, reproducibility. | **Aspirational first target only after §6 minimum set is complete.** Submitting the current draft here risks a fast desk rejection for evidence/comparison gaps. |
| **IEEE Transactions on Multimedia (TMM)** | Q1 signals across Scimago categories (Media Technology, Signal Processing, CS Applications, EEE) and JCR categories. Scope: multimedia technology/applications incl. signal processing, systems, software. | **Good fit** if framed as multimedia provenance/decision fusion with quality, runtime, and resolution analysis. Less forensic-threat-model centred than TIFS, more systems/multimedia centred. | Strong alternative first target; requires multimedia framing (quality–robustness trade-off, payload, runtime) not currently in the draft. |
| **Pattern Recognition** (Elsevier) | Q1 signals in AI, Computer Vision & Pattern Recognition, Signal Processing, Software. Scope: original contributions to theory/methodology/application of pattern recognition. | **Stretch fit.** Needs a pattern-recognition methodology contribution (selective fusion / harm-constrained learning) that generalises beyond one watermark + weak probes; application-only framing will struggle. | Consider only if the method is generalised (multiple detectors/marks, formal harm analysis) and benchmarked broadly. |
| **Information Fusion** (Elsevier) | Q1 signals (top ranks in Signal Processing / Information Systems etc.). Scope: multi-sensor/multi-source/multi-process information fusion; decision/feature/data fusion. | **Topical stretch despite the word “fusion”.** The journal’s centre of gravity is general fusion architectures/algorithms; a single-application watermark+detector rule must present a transferable fusion principle with comparisons to general fusion baselines. | Do not target on title keyword alone. Only if reframed as a general reliability-gated decision-fusion method with non-watermark validation. |
| **Expert Systems with Applications (ESWA)** (Elsevier) | Q1 signals in AI, CS Applications, Engineering (misc.). Scope: expert/intelligent systems design, testing, implementation; multimedia mining listed. | **Plausible applied fit.** More tolerant of application-driven intelligent-system papers, but still expects convincing innovation, strong baselines, and practical validation; “renaming existing concepts” is explicitly discouraged in its aims. | Credible Q1 target after evidence rebuild, especially with deployment/policy framing (abstention, risk limits, runtime). |
| **Scientific Reports** (Nature Portfolio) | Q1 in Multidisciplinary (Scimago/JCR signals). Scope: original research across natural sciences, medicine, engineering; open access. | **Broad-scope fit.** Judged more on technical soundness than field-defining novelty, which suits an honest negative-result-inclusive paper — but soundness bar still requires traceable data, adequate controls, and no overclaiming. APC applies (verify current amount + waiver policy). | **Most realistic Q1 fallback** if the contribution remains narrow but the evidence is made fully traceable. Note: DeepFakeBuster itself appeared in *Scientific Reports* (2026) per the availability audit — cite it accurately, do not claim to have run it. |
| **Computers & Security** (Elsevier) | Q1 signals — **but do not target.** Its aims as retrieved state cryptology-principal submissions (explicitly including watermarking/steganography) are excluded, and an AI/ML moratorium / out-of-scope note for AI-security submissions was reported. | **Scope-excluded** for a watermarking + ML detector paper regardless of quartile. | Exclude. A useful reminder that Q1 ≠ fit. |
| *Signal Processing: Image Communication*; *Journal of Visual Communication and Image Representation* | **Q2** signals in Scimago Signal Processing / CVPR categories (checked 13 Dec 2026). | Topically close (image communication/representation, watermarking). | Not Q1 targets. List only as conscious Q2 fallback if authors prioritise fit/speed over quartile — do not mislabel as Q1. |

**Recommended sequencing (decision for authors, not a promise):**

1. **If §6 minimum set + lockbox are completed:** TIFS first (forensic framing) or TMM first (multimedia-systems framing) — choose one framing and write to it; do not write a generic paper and venue-shop afterwards.
2. **If evidence is rebuilt but contribution stays narrow:** ESWA or Scientific Reports as primary Q1 target.
3. **If only Track P6 aggregates can be salvaged without new runs:** do not submit as Q1. Either narrow to a workshop/short-paper/Q2 route with honest scope, or pause submission until lockbox data exist. Submitting unverified Track D numbers anywhere is not acceptable at any quartile.

Venue-check sources (accessed 13 Dec 2026; verbatim URLs from search results):
- TIFS scope (IEEE Signal Processing Society): https://signalprocessingsociety.org/publications-resources/ieee-transactions-information-forensics-and-security?page=24
- Information Fusion aims/scope signal: https://journalcompass.com/en/journals/information-fusion-15662535.html
- Pattern Recognition quartile/scope signal: https://journalcompass.com/en/journals/pattern-recognition-00313203.html
- IEEE TMM quartile/scope signal: https://journalcompass.com/en/journals/ieee-transactions-on-multimedia-15209210.html
- ESWA aims & scope (ScienceDirect): https://www.sciencedirect.com/journal/expert-systems-with-applications?_gl=1
- Scientific Reports quartile/scope signal: https://journalcompass.com/en/journals/scientific-reports-20452322.html
- Computers & Security exclusion signal: https://journalcompass.com/en/journals/computers-security-01674048.html


---

## 4. Reviewer risks (ranked; assume a competent, sceptical Q1 reviewer)

1. **Untraceable headline (fatal if unresolved).** “Your 0.905/0.807/0.1775 confirmation does not appear in your evidence; your repo numbers are materially different. Which is the paper?” No writing fix survives this. Resolve per §1 before submission.
2. **Weak-detector straw man.** Study probes AUC 0.628/0.646 vs UFD 0.919 (Track P6 provenance). Reviewer: “Rescue only repairs a detector nobody would deploy; show UFD + rescue and B-Free + rescue, or narrow every claim to weak probes.” This is the single most important missing experiment.
3. **Increment over simple unions is small / negative vs unconstrained model.** Track D: +0.0233 over tuned confidence union, below the 0.05 practical target. Track P6: full logistic (0.7690) exceeds proposed (0.7440); capped-positive/reliability-mixture family is close. Reviewer: “Why the constrained rescue rather than logistic fusion / complete-message union?” Answer must be harm profile at matched FPR, not marked recall alone — and must be measured.
4. **Prior-work breadth ≠ experimental breadth.** Of 40 references: only UFD clearly run as a published detector on study images; TrustMark/DWT–DCT are components; Stable Signature diagnostic is unreported (and repo audit finds no script/evidence — treat as not run until proven otherwise); DeepFakeBuster is an analogue (tuned confidence union weights watermark-vs-passive, DeepFakeBuster weights passive-vs-passive); AdvMark/ConMark/Wu conditional, Guillaro B-Free training, Tree-Ring, HiDDeN, DIRE, Wang CNN, ImageDetectBench, full WAVES are citation-only. Any “beats prior work” wording beyond internal baselines + UFD identity comparison will be flagged.
5. **Public/unkeyed payload = recovery ≠ authentication.** Registered message is public in the draft (16-bit message printed; TrustMark 61-bit = 16 bits + 45 zeros). Opposite-message and attacker-marked photograph arms are therefore mandatory for any safety/deployment claim. Without them, remove deployment-safety language.
6. **Photographic risk not certified + FPR resolution.** Track D COCO upper limit 0.0504 > 0.05; Track P6 source FPR 0.0375 with Open Images 15/200 vs COCO 0/200 (collection heterogeneity). A 200-photograph arm cannot certify 1% or 0.1% operation. WAVES-style TPR@0.1%FPR claims would need ~50,000 photographic sources for ~50 expected false alarms (matrix §6.3). Do not substitute AUC/accuracy for an underpowered FPR claim.
7. **Confounds / shortcut learning.** 256×256 common preparation; AI images JPEG95→256→PNG vs COCO original format in the original study; collection/content differences between photographs and GenImage AI; CLIP/UFD pretraining exposure cannot be excluded; TrustMark/DWT–DCT Phase 5/6 embeddings residual-rescaled to 40 dB PSNR (adaptation, not untouched default); common128→256/JPEG95 bottleneck changes geometry+resolution+encoding jointly (UFD native 0.9192 vs common 0.8915 illustrates input-pipeline sensitivity). Each needs a control or an explicit limitation with direction of bias.
8. **Generator/edit generalisation.** Original test is Midjourney-heavy (962/1,680) with Midjourney absent from train/validation; confirmation generators (BigGAN/ADM/VQDM) differ from development generators (SD/DALL·E 3). Per-generator/per-edit/worst-stratum results and seen-vs-held-out edit splits are required; pooled gains driven by one stratum must not be reported as uniform.
9. **Attack robustness rests on accidental edits.** JPEG/crop/low-resolution ≠ WAVES coverage. Regeneration/adversarial removal (Zhao, UnMarker, SDEdit-style, VAE/DDIM) must be run as labelled adapted arms or robustness claims narrowed to the edits actually tested. Draft §V reconstruction/caption studies (204 sources; 136 pairs; main residual gain 0.0294 [0.0000, 0.0784], includes zero, below 0.05) currently dilute rather than support the main claim — see §8.
10. **Selective-policy / risk-control language overreach.** Neyman–Pearson, Learn-then-Test, conformal risk control, SelectiveNet are cited as principles. Unless implemented faithfully, no guarantee language is permitted. Pooled edited-real FPR passing must not hide per-edit failure (draft itself notes reduced-edit FPRs 0.0660/0.0748 > 0.05). Coverage must be compared at matched coverage.
11. **Statistical scope.** Current intervals are conditional (frozen models/thresholds, source bootstrap). Claims about the learning procedure need full-pipeline uncertainty (refit/re-tune/re-calibrate across resamples/splits/seeds). Multiplicity across RQs, edits, generators, and ablations needs a primary endpoint + gatekeeping/Holm or exploratory labelling.
12. **Reproducibility / licensing.** Release snapshot explicitly does not reproduce exact dataset/numbers; no pixels/scores/checkpoints; GenImage CC BY-NC-SA + extra terms; per-image COCO/Open Images licences (incl. NoDerivatives items — publish IDs/instructions, not edited bytes); B-Free nonprofit, Stable Signature CC-BY-NC, AdvMark non-commercial restrictions. Q1 (especially TIFS reproducible-research encouragement) will probe data/code availability statements line by line.
13. **Authorship / contribution hygiene.** Confirm final author list, order, contributions, and that every co-author has seen and approved removal/retention of any comparison (including any B-Free-related change) before submission. Do not submit with unresolved co-author consent. (Process point only; this plan takes no position on author list.)
14. **Presentation.** ~12,800-word draft with tutorial-style related work (§II.A–F) reads as a survey + method + two extra studies. Q1 journals will desk-reject for length/focus if venue limits are exceeded. Cut related work to decision-relevant prior art; move tutorial material to supplement or delete.

---

## 5. Claims to narrow, reword, or remove

| Current / implied claim | Required revision |
|---|---|
| Title/abstract imply general “AI image detection” improvement | Narrow to **marked-image rescue / harm-constrained fusion** unless a strong detector + rescue lifts unmarked performance. Suggested direction (authors to approve): “…for Marked AI Images” or “…without Harming Unmarked Images” — only if harm endpoints in §6 pass. |
| “Frozen confirmation … never scored before” (Track D) | **Remove until archive produced.** If archive cannot be produced, delete Track D confirmation framing entirely; do not relabel Track P6 as that confirmation. |
| Rescue 0.905 vs 0.807 as headline | Same as above. If Track P6 becomes primary, headline must be the Phase 6 paired-correction result with its comparators (including full logistic exceeding it) — no cherry-picking the flattering track. |
| “Beats prior fusion / previous work” | Replace with row-labelled comparison: internal baselines (named), analogue (tuned confidence union, explicitly not DeepFakeBuster), direct UFD identity comparison (provenance stated), all other prior work = reviewed/principle/separate-arm. Delete any sentence implying DeepFakeBuster/AdvMark/ConMark/ImageDetectBench/WAVES were beaten experimentally. |
| Stable Signature diagnostic (§3.3) | **Remove** unless script, carrier-image provenance, configuration, operating point, and numbers are produced. Decoder-only scoring of non-carrier images is a null test, not a system evaluation; label it as such if retained. |
| B-Free / Guillaro comparison (if added) | Only as **official model inference** (feasible per availability audit) and/or labelled matched-training analogue. Never as retrained B-Free paradigm. Verify weights link/size/licence before download; batch-1 CPU inference with incremental checkpointing. |
| “No published fusion rule / diagnostic …” gap claims (§II.F, three undone things) | Soften to a scoped, dated literature claim with search method, or delete absolutes. “No published…” is falsifiable by one counterexample and invites reviewer hostility. State the exact combination claimed as new. |
| Risk “certification” / guarantee language | Delete unless one-sided upper limit < target on untouched lockbox photographs **and** the risk-control procedure is implemented as cited. Report point estimate + upper limit + verdict separately (Track D example: 0.0200, upper 0.0504, target 0.05 → **not certified**). |
| Watermark recovery as proof of AI origin / issuer | Explicitly deny: public payload recovery proves only that the bit string was embedded. Marked-AI label semantics must be redefined accordingly throughout (algorithm, policy, abstract). |
| General detection AUC improvement | Draft full-test AUC gains +0.0022 (ResNet) / +0.0001 (CLIP), intervals include zero → state **no general ranking improvement established**; reduced-recovery subset gain is a subgroup claim needing multiplicity control. |
| Practical superiority | Report three verdicts separately: (i) interval excludes zero, (ii) point estimate ≥0.05, (iii) lower limit ≥0.05. Track D tuned-union comparison satisfies only (i). Do not call statistical superiority practical superiority. |
| ConMark detailed claims | Keep publisher-summary-only caveat; make no implementation/optimisation/numerical ConMark claim until full text verified. Consider demoting to one sentence. |
| §V reconstruction + caption-residual studies as supporting evidence | Demote to supplement or remove from main paper. Main residual claim was not promoted by the draft’s own rule (gain below 0.05, interval includes zero). Retaining §V in main text invites “two half-papers” rejection. |
| CIFAKE pilot | Keep excluded from manuscript measurements; at most a labelled small-domain external check in supplement. |
| Any acceptance / detector-score / outcome guarantee | None. In manuscript, cover letter, and author communications. |

---

## 6. Required experiments, ablations, and statistics (minimum Q1 set)

Organised by claim, not by running every cited paper. Every row must carry its category label: **exact reproduction / official model inference / faithful reimplementation / analogue baseline / infeasible-blocked** (per `PROTOCOL.md`). A method is not “reproduced” unless official code/model and a comparable evaluation were actually run. Feasibility notes reflect the CPU-only audit machine (4 cores, ~7.8 GiB RAM, no torch installed at audit time); GPU access would change feasibility but not labelling rules.

### 6.1 Design: lockbox first, then systems

- **Prospective frozen lockbox (preferred).** New photographic + AI sources collected/selected after method, thresholds, and analysis plan are frozen and hashed; source-level split (no source in more than one partition; derivatives inherit source role); separate photographic calibration set; near-duplicate/hash decontamination against all development sources; generator families and photographic collections including at least one not used in tuning.
- **If lockbox is impossible:** state plainly that evaluation is retrospective/secondary, downgrade confirmatory language, and do not certify risk. Do not present re-scored Phase 6 test sources as a fresh confirmation.
- **Arms per source (same sources for every system):** unmarked AI, marked AI (each mark), clean photograph, edited photograph (matched edits), opposite-message photograph, attacker-marked photograph (queried public message embedded in a real photo). Views: identity + pre-declared primary edits (e.g. JPEG50, crop, low-resolution) + held-out edits + attack arms (§6.4). Independent unit = source; views/payloads/queries are dependent copies.
- **Sample-size floor.** Power the primary paired difference from discordant-pair rates in development data, inflated for clustering/strata; never power from row counts. Photographic lockbox: ~1,000 sources gives ~50 expected false alarms at 5% FPR; ~5,000 for 1%; 0.1% needs ~50,000 and should be exploratory unless that scale is genuinely available. Calibration sources are additional. If achievable N cannot resolve the target FPR, report the achievable bound and do not certify.

### 6.2 Primary endpoint and harm endpoints (pre-register)

- **Primary:** difference in marked-AI **source-level** recall, frozen rescue vs strongest pre-declared comparator, at threshold calibrated on separate photographic sources to target any-view source FPR (1% if N permits; 5% retained as legacy operating point), equal weight over pre-declared generator strata and primary edit views.
- **Harm/safety (gate-kept):** (1) unmarked-AI recall difference vs passive-only and each comparator, with pre-declared non-inferiority margin (e.g. 0.01–0.02 absolute, chosen before seeing lockbox); (2) photographic source FPR with one-sided upper limit vs target; (3) opposite-message + attacker-marked photograph FPR; (4) edited-real vs clean-real FPR gap per edit and pooled; (5) coverage/selective risk at matched coverage if abstention claimed.
- **Secondary:** TPR at calibrated FPR 5%/1% (0.1% only if powered); descriptive AUC/partial AUC labelled descriptive; exact message recovery / ECC-valid / bit agreement / false strict-match separate from classification; per-generator/per-collection/per-edit/seen-vs-held-out/worst-stratum; image quality (PSNR/SSIM + perceptual metric), payload, resolution, runtime/memory/model calls; calibration (Brier/log-loss/reliability) with source-cluster uncertainty.

### 6.3 Systems / ablations that must appear on the common set

**Decision layer (same detector + same mark):** passive-only; watermark-only strict match; static fusion; hard gate; entropy gate; reliability gate; positive-only gate; full-feature (unconstrained logistic) fusion; tuned confidence union (analogue label); complete-message union; capped-positive; reliability mixture; proposed rescue; selective policy at matched coverage. Ablate rescue components one at a time: no dead zone; no bound B (and B sensitivity over {1,2,4,8,16} as in draft); no unmarked/null penalty (penalty ∈ {1,10} sensitivity); no pair term; no stability features; no full-message/ECC features; single-query vs three-query max; each decoder-feature group removed (agreement / margin / stability / ECC-full-match). The draft lists eleven decoder features — verify that list character-for-character against code before submission; any feature used in fitting but not named in the manuscript (or vice versa) is a reproducibility defect.

**Detector generalisation (most important):** UFD official inference extended to **all** arms/views (marked, unmarked, edited, opposite/attacker-marked) + UFD + same rescue; study CLIP probe + rescue; study ResNet probe + rescue. Plus at least one more external detector family — B-Free official inference is the most feasible per availability audit (official PyTorch code/weights; inference feasible at modest N on CPU once torch installed; retraining infeasible) — and that detector + rescue. DIRE/Wang only if official/faithful route verifies; choose by verification status, not favourable result.

**Fusion prior art:** DeepFakeBuster exact = blocked (no official code/weights found; Kaggle face data account-gated). Options: labelled analogue ensemble only, with explicit “not DeepFakeBuster” wording, and cite its 97.8% only as in-domain face result. Do not spend Q1 revision time pretending otherwise.

**Embedder generalisation:** TrustMark Q official (freeze version/model/strength/payload schema; declare 40 dB PSNR residual rescaling as adaptation wherever used); DWT–DCT adaptation (declare home-grown implementation, 16-bit payload, ≥13/16 rule, strength); at least one learned post-hoc alternative (HiDDeN or Watermark Anything) official/faithful if verification succeeds, each with passive-only / static / rescue. Stable Signature + Tree-Ring: generation-arm only (matched prompts/seeds/quality, embedder-access assumption stated); decoder-only null results may be reported but not ranked. Tree-Ring exact is compute/version-blocked on the audit CPU; Stable Signature extractor-only inference is feasible but meaningful only on carrier images or as false-positive behaviour.

**Harm/conflict prior art:** AdvMark retraining exact = infeasible/blocked on audit machine (reference-only code, non-commercial terms, retraining scale); feasible routes are official-model inference if Drive checkpoint is publicly accessible without account (tests their finetuned detector, not retraining on your data) or labelled analogue direction test. Wu conditional watermarking: blocked, cite only. Any system-level comparison must match payload, image quality, detector, and calibration — otherwise keep narrative-only with explicit no-numerical-comparison statement.

**Matched-edit diagnostic portability:** apply the diagnostic to at least one detector outside the study (UFD and/or B-Free) with inputs, controls (size-matched, source-mass-matched), alignment measure, and pass/fail criteria written as a reusable protocol. Without this, matched edits are a result about one system, not a contribution.

### 6.4 Attacks / robustness

- **Feasible now:** WAVES **distortion family** with official implementations (rotation, crop, erase, brightness, contrast, blur, noise, JPEG + combinations) applied to existing watermarked images, labelled “WAVES distortion attacks”, not “WAVES benchmark”.
- **Adapted arms (label adaptations):** VAE-only + DDIM regeneration, Regen-VAE, SD regeneration at declared strengths/checkpoint; adversarial embedding only as tiny-N analogue if attempted. State explicitly: not exact WAVES Regen-Diff, not Zhao, not UnMarker, unless those exact methods are run.
- **Cite-only unless run:** full WAVES suite (26 attacks, TPR@0.1%FPR, regeneration/adversarial families), ImageDetectBench benchmark (repo/data availability failure per audit — cite findings as context, analogue subset only), Zhao/UnMarker/SDEdit exact arms.
- Report attack results per mark × per detector × per strength with quality metrics; a robustness claim cannot rest on accidental edits alone.

### 6.5 Statistics and reporting rules

1. Paired source-cluster bootstrap, stratified by class/collection/generator, all arms/views of a source together, every system on the same resample; ≥2,000 resamples (10,000 for headline if compute permits); state percentile vs BCa and seed.
2. Label uncertainty scope: conditional (frozen artefact) vs full-pipeline (procedure). Headline superiority of the procedure requires the latter (repeated splits/seeds; report between-seed variance separately).
3. Wilson/Clopper–Pearson for proportions; one-sided upper limit for risk certification; no normal approximations at low FPR/small counts.
4. Threshold uncertainty: bootstrap calibration sources; a threshold calibrated to exactly 1%/5% on finite photographs is not a guarantee.
5. Multiplicity: one primary endpoint; harm gatekeeping; Holm within secondary families or exploratory labels. Subgroup wins (e.g. reduced-recovery) without control are hypothesis-generating.
6. Matched operating points everywhere: calibrate each system on the same photographic calibration sources to the same target; never compare at equal theoretical thresholds or test-ROC-read thresholds as if deployable.
7. Archive for reproducibility: comparison-category table per reference; common-set manifest (IDs, hashes, provenance, split, arm/view derivation, payload regime); system cards (version, weights hash, preprocessing, training/calibration data, threshold, runtime, licence); deviation log; hashed frozen analysis plan; per-source/per-view score file for every system; negative/infeasible results with reasons. Silent omission of attempted-and-failed methods is reporting bias.


---

## 7. Required figures and tables

Design every display to answer a reviewer objection in §4. No display may mix Track D and Track P6 without separate panels, Ns, and provenance in the caption.

**Figures**

- **Fig. 1 — System + threat model.** Received image → passive score + decoder features → bounded rescue/gate → label/abstain + separate message-verification result. Annotate: public payload, attacker-marked photo path, exact dead-zone fallback, what is frozen vs fitted. Replace tutorial flowchart with this decision/threat diagram.
- **Fig. 2 — Gate/rescue mechanics.** Gate weight w(a) vs agreement a (dead zone, δ, γ) and rescue correction ℓr distribution by arm (marked / unmarked / clean photo / opposite / attacker-marked). Shows harm mechanism, not just outcomes.
- **Fig. 3 — Primary result at matched FPR.** Marked recall (source-level) by system at calibrated 5% (and 1% if powered) any-view photographic FPR, paired-difference intervals vs strongest comparator. Include full logistic and complete-message union even where they beat the proposal.
- **Fig. 4 — Harm panel.** Unmarked recall, photographic source FPR (per collection), opposite/attacker-marked FPR, edited-vs-clean FPR gap per edit. One panel per harm endpoint with target/margin lines.
- **Fig. 5 — Matched-edit diagnostic.** Performance/alignment with vs without matched edits under size- and source-mass matching, for study probes **and** external detector (UFD/B-Free). This is the portability evidence.
- **Fig. 6 — Robustness.** Marked recall + message recovery vs edit/attack strength (distortions, regeneration strengths), per mark, with quality (PSNR/SSIM) on secondary axis or companion panel.
- **Fig. 7 — Selective policy (only if claimed).** Risk–coverage curves at matched coverage; per-edit FPR at chosen coverage. Delete if abstention is demoted to supplement.
- **Supplement:** ROC/partial-AUC (descriptive label), calibration/reliability diagrams, per-generator/per-edit forest plots, B/penalty sensitivity, seed variance, runtime scaling, failure-case image grid (with licence-cleared examples only; otherwise schematic/synthetic illustrations labelled as such).

**Tables**

- **Table 1 — Notation + frozen configuration.** Every symbol, payload schema, mark versions/strengths, detector checkpoints/preprocessing, thresholds, seeds. One place, no hunting.
- **Table 2 — Data manifest.** Sources by collection/generator × split (train/validation/calibration/lockbox) × arm/view counts; independent N = sources stated first, row counts second. Include decontamination method.
- **Table 3 — Comparison-category table.** Every prior method named: category (exact/official/faithful/analogue/infeasible), what was run, on what images, licence/version. This table pre-empts the breadth-vs-depth rejection.
- **Table 4 — Primary + harm results.** Per system: marked recall, unmarked recall, photographic source FPR [interval, upper limit, verdict], opposite/attacker FPR, coverage if applicable — all at matched calibrated operating point, source-level, with paired differences vs comparator.
- **Table 5 — Ablations.** One row per removed component (§6.3) with primary + harm deltas and intervals. Include negative ablations.
- **Table 6 — External detector generalisation.** UFD / B-Free (official inference label) ± rescue, all arms. If this table cannot be produced, claims narrow per §5.
- **Table 7 — Attacks.** Per attack family/strength × mark: message recovery, marked recall, photographic FPR, quality. Label official-subset vs adapted vs cited.
- **Supplement tables:** per-stratum results, hyperparameter search space + selection rule, system cards, deviation log, licence/access constraints, compute/runtime.

Caption rule: every caption states N sources, split/lockbox status, operating point and calibration set, interval method, and evidence track. A caption that cannot state those is not ready.

---

## 8. Section-by-section revision plan

Target structure for a Q1 journal article (adapt headings to chosen venue; keep supplement for overflow). Length must meet venue limits — verify before writing, not after.

**Title / Abstract / Keywords**
- Retitle to marked-image/harm-constrained scope (§5). Abstract: problem (two evidence types, harm failure mode), method in two sentences, lockbox design in one sentence, primary result + harm results + negative results (unmarked, practical margin, risk verdict) with Ns and intervals. No number without provenance. No “state-of-the-art”, “certified”, “guaranteed”, or general-detection claim. Keywords: AI-generated image detection; image watermarking; decision fusion; selective prediction; multimedia forensics (venue-dependent).

**1. Introduction**
- Open with deployment failure mode: watermark evidence harming unmarked/photographic decisions at low-FPR operating points. State threat model and public-payload assumption early. Contributions as the three narrow items in §2, each tied to a results table. Preview negative results honestly. Delete tutorial exposition; define passive/watermark evidence once, precisely.

**2. Related work (compress §II.A–F drastically)**
- Organise by decision the paper must defend: (a) passive detectors incl. bias-aware training (UFD, Guillaro B-Free, DIRE/Wang as context); (b) watermarks as evidence (TrustMark, DWT–DCT family, Stable Signature/Tree-Ring as generation-arm context, HiDDeN/Watermark Anything); (c) fusion/conflict (static/confidence fusion, DeepFakeBuster analogue distinction, AdvMark/ConMark retraining route vs decision-layer route); (d) evaluation/risk (WAVES principles, ImageDetectBench context, selective/conformal/Neyman–Pearson principles with guarantee caveats). End with scoped gap + comparison-category summary pointing to Table 3. Every method sentence must make run-vs-reviewed status unambiguous.

**3. Method**
- Problem formulation with labels redefined for public payload (message recovery ≠ origin proof). Formal gate/rescue definitions, boundedness/positivity/fallback properties proved or stated as exact algebraic facts with limits (destroyed message can land outside dead zone by chance; protecting visual “yes” protects false alarms; no AUC/recall guarantee after recalibration). Fitting objective with unmarked/null penalty, pair term, bounds, optimiser, search space, selection rule. Selective policy only if retained as claim. Algorithm box matching code exactly (feature list verified).

**4. Experimental design**
- Lockbox/calibration/splits, arms/views, matched edits protocol, comparators with category labels, primary/harm endpoints, margins/targets, statistics (§6.5), reproducibility/licensing. This section is where Q1 credibility is won; write it before results and freeze it.

**5. Results**
- Order by endpoint hierarchy: primary → harm → external-detector generalisation → ablations → matched-edit portability → attacks/robustness → selective policy. Report per-stratum and worst-stratum alongside pooled. Keep flattering and unflattering comparators in the same tables. No Track D/P6 mixing.

**6. Discussion / Limitations**
- Why constrained rescue vs unconstrained logistic (harm profile, auditability, fallback) with evidence; weak-detector dependence; resolution/payload/keying limits; collection/generator shift; pretraining exposure; quality/runtime cost; what would falsify the claim. Deployment guidance only within measured arms (incl. attacker-marked results).

**7. Conclusion**
- Narrow answer, numbers with provenance, next step = prospective lockbox / stronger detector / keyed payload as applicable. No new claims.

**Supplement / Data & code availability**
- Full protocols, manifests, system cards, deviation log, per-source scores (or access procedure respecting licences), negative/infeasible log, §V-type secondary studies if retained at all, tutorial related-work overflow only if venue permits. Availability statement must match reality: if pixels/checkpoints cannot be shared, say what can (IDs, hashes, instructions, aggregate + per-source scores) and why.

**References**
- Verify every reference bibliographically (authors, venue, year, DOI/pages) from primary sources; remove summary-only reliance or flag it; add missing closest prior art only if genuinely decision-relevant. Reference count is not a quality signal; 40 references with 17 reviewed-only is a liability unless Table 3 places each one.

---

## 9. Work plan and go / no-go gates

**Gate 0 — Evidence decision (stop/go).** Locate Track D archive with manifest/scores/thresholds, or retire Track D. Confirm archive access (`outputs/`/`data/`) or re-acquisition licence/compute path. Confirm author list/contributions/consent. *No-go: neither archive nor re-acquisition path → do not write Q1 manuscript; consider narrow-scope venue with Track P6 aggregates honestly labelled.*

**Gate 1 — Frozen protocol.** Hash analysis plan: lockbox definition, primary/harm endpoints, margins, comparators, categories, statistics, stopping/downgrade rules (§5). Verify B-Free/UFD artefacts, licences, sizes before download; benchmark CPU inference on 2–3 images before committing N. *No-go: photographic N cannot resolve target FPR → lower target claim or increase N; do not proceed on AUC substitution.*

**Gate 2 — Minimum experiments.** §6.3 decision-layer + UFD/B-Free ± rescue + harm arms + matched-edit portability + WAVES distortions. *Downgrade rules: no UFD+rescue → weak-probe-only claims; no attacker/opposite arms → no deployment-safety claims; no faithful fusion prior art → internal-baseline-only superiority.*

**Gate 3 — Manuscript rebuild.** Rewrite to §8 for **one** chosen venue framing (TIFS forensic vs TMM multimedia vs ESWA applied vs Scientific Reports soundness). Independent internal review simulating §4 objections; line-by-line number-to-evidence trace (every number → manifest/score file/table cell).

**Gate 4 — Submission checks.** Re-verify quartile/category, scope exclusions, page/format limits, APC/fees (with BDT conversion for author decision), data/code policy, AI-use disclosure policy, and co-author approval on the exact submission files. No simultaneous submission. Cover letter states contribution narrowly and discloses retrospective vs prospective evaluation honestly.

**Explicit non-goals for this revision:** exact DeepFakeBuster reproduction, Wu conditional/AdvMark retraining at paper scale, Tree-Ring end-to-end generation/inversion, full WAVES/ImageDetectBench benchmarks, B-Free retraining — all blocked/infeasible on the audit machine per availability audit. Listing them as future work with reasons is honest; implying they were done is not.

---

## 10. Final checklist before any Q1 submission

- [ ] One primary evidence track; Track D verified or deleted; Track P6 never pooled with it.
- [ ] Primary endpoint + harm margins pre-registered and hashed before lockbox scoring.
- [ ] UFD + rescue and B-Free (official inference) + rescue on all arms, or claims narrowed.
- [ ] Opposite-message + attacker-marked photograph results, or deployment claims deleted.
- [ ] Photographic risk verdict by upper limit, per collection, at powered N.
- [ ] Comparison-category table places all 40 references; analogue ≠ named method everywhere.
- [ ] Stable Signature diagnostic removed or fully evidenced as null/generation arm.
- [ ] Ablations include bound, dead zone, null penalty, feature groups, query max.
- [ ] Matched-edit diagnostic applied to external detector as reusable protocol.
- [ ] Attacks labelled official-subset / adapted / cited; no full-benchmark implication.
- [ ] Figures/tables per §7 with provenance-complete captions.
- [ ] Data/code/licence availability statement matches what can actually be shared.
- [ ] Venue quartile/scope/fees/format re-verified on submission date; co-authors approved exact files.
- [ ] No acceptance, certification, or outcome guarantee anywhere.

*End of plan. Prepared 13 December 2026 from the draft and audits listed at the top; venue quartile/scope signals checked the same date as described in §3. No new experiments were run for this plan and no results were invented.*
