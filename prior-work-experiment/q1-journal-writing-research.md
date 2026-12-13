# How recent Q1 journal papers are written — and what is missing in Md's paper

**Date:** 13 December 2026  
**Draft examined:** `full-paper.docx` — *Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection* (202 paragraphs, 4 tables, about 12,168 words).  
**Question:** How are relevant Q1 journal papers written, why were they publishable, and what is missing in Md's paper by comparison?

> **Important honesty note.** Reviewer reports and editors' private reasons are not public. Nobody outside the review process knows exactly "why the journal accepted" a paper. Below, documented facts (journal, quartile, structure, experiments, claims) are separated from **inference** about publishability. Quartile also depends on the ranking system, subject category and year; "Q1" is not a permanent property of a journal.

---

## 1. Executive answer

Recent Q1 papers in this area usually win on a simple formula:

1. **One sharp problem** that a named community recognises.
2. **One named method/mechanism** whose novelty can be stated in one sentence.
3. **A comparison against the strongest relevant baselines**, usually on several public datasets and under cross-dataset / unseen-generator conditions.
4. **Ablations that isolate each claimed component.**
5. **Robustness tests** (compression, resizing, attacks, unseen manipulations).
6. **Writing that moves problem → gap → method → evidence → limits**, with the abstract and introduction promising exactly what the experiments later prove.

Md's draft already has unusual strengths: honest negative results, source-paired bootstrap intervals, a frozen 500-source confirmation, matched real edits, separation of message recovery from detection, and explicit failure of the photographic-risk target. Those are better statistical habits than many published papers.

What is missing for Q1 is mainly **evidence breadth and claim strength**, not honesty:

- The passive detector is weak (AUC 0.628/0.646 vs UniversalFakeDetect 0.919), so reviewers may see the fusion as rescuing a weak baseline rather than advancing detection.
- The gain over the strongest simple alternative (tuned confidence union) is only **+0.0233**, below the paper's own 0.05 practical target.
- Unmarked recall is **0.1775**, so the title/abstract claim must be narrowed to marked-image rescue unless a stronger detector is added.
- Photographic safety is **not certified**: COCO FPR 0.0200, upper limit 0.0504 > 0.05.
- Prior-work comparison is selective: DeepFakeBuster itself, Wu et al. retraining, Guillaro-style matched training, Tree-Ring, reported Stable Signature numbers, ImageDetectBench and the full WAVES attack suite are not experimentally reproduced.
- Results are presented mostly in prose; Q1 papers normally make the main comparison visible in one or two dense tables/figures.
- The gate transition `ψγ` is not given in closed form in the draft ("the smooth monotone map ... taken at the selected (δ, γ) pair"), which blocks exact reproduction.
- There is no explicit threat model / attacker model, no runtime/complexity table, no failure-case figure, and no data/code availability statement with a usable artefact link in the draft.

**Bottom line:** the draft reads like a careful, honest study. To become Q1-competitive it must either (a) strengthen the detector and complete the prior-work/attack validation, or (b) reposition explicitly as a **marked-image rescue + matched-edit diagnostic protocol** paper and prove the protocol travels to an external detector.

---

## 2. Relevant Q1 journals and quartile evidence

Quartiles below use SCImago (Scopus-based SJR) evidence found in search results, mainly the 2024 ranking (metrics based on Scopus data as of March 2026 in the retrieved pages) and 2025-edition summaries where noted. Always re-check the exact category/year required by Md's institution before submission, because JCR (Clarivate) and SCImago quartiles can differ.

| Journal | Q1 evidence found | Fit for Md's paper |
|---|---|---|
| IEEE Transactions on Information Forensics and Security (TIFS) | SJR 2.135, best quartile Q1 (2024); Q1 in Computer Networks and Communications and Safety, Risk, Reliability and Quality. Source: https://www.resurchify.com/impact/details/4000149002 and https://www.journalindexes.com/ieee-transactions-on-information-forensics-and-security-15566013/ | Best topical fit: forensics, watermarking, security. Highest bar: threat model + strong evaluation expected. |
| Information Fusion | SJR 4.128 Q1 (2024 rankings). Source: https://www.scimagojr.com/journalrank.php?category=1710&year=2024&type=j&order=tc&ord=desc | Fit if framed as evidence fusion with generalisable fusion principle; expects strong fusion novelty + broad validation. |
| Pattern Recognition | SJR 2.058 Q1 in Computer Vision and Pattern Recognition (2024); 2025 summary SJR 2.147 Q1 in all categories. Sources: https://www.scimagojr.com/journalrank.php?year=2024&order=tc&ord=desc&category=1707 and https://scienceaijournal.com/journals/pattern-recognition-0031-3203 | Fit only if method generalises as a recognition/detection contribution; weak detector is a major risk. |
| Expert Systems with Applications (ESWA) | SJR 1.854 Q1 (2024). Source: https://www.scimagojr.com/journalrank.php?area=1700&year=2024&type=j&order=titem&ord=desc | More applied; lightweight/efficient detection papers appear there. Still expects clear performance/efficiency advantage. |
| Computers & Security | SJR 1.445 Q1 (2024, Computer Science miscellaneous). Source: https://www.scimagojr.com/journalrank.php?area=1700&year=2024&wos=true&order=tc&ord=desc&category=1701 | Fit if framed as media-integrity/security system with threat model, attack evaluation and deployment discussion. |
| IEEE Transactions on Circuits and Systems for Video Technology (TCSVT) | Listed as Q1 similar venue in Pattern Recognition profile; deepfake papers below are from TCSVT. Source: https://scienceaijournal.com/journals/pattern-recognition-0031-3203 | Fit for multimedia/deepfake detection; expects strong cross-dataset generalisation. |
| IEEE Transactions on Image Processing (TIP) | SJR 4.030 Q1 in 2021 Software ranking retrieved; re-check current year before relying. Source: https://www.scimagojr.com/journalrank.php?category=1712&year=2021&country=OECD&order=h&ord=desc | Very high bar; image-processing novelty must be substantial. |

---

## 3. Eight recent Q1 journal papers: how they are written

Selection principle: recent (2022–2026), journal (not conference), closest available to AI-image/deepfake detection, watermark/proactive defence, or fusion. Where full text was not openly accessible, structure/experiment notes are based on the abstract/publisher page and are labelled accordingly.

### 3.1 CGFormer — IEEE TIFS, 2024

- **Paper:** Quan et al., "CGFormer: ViT-Based Network for Identifying Computer-Generated Images With Token Labeling", *IEEE Transactions on Information Forensics and Security*, vol. 19, 2024. DOI 10.1109/TIFS.2023.3322083. Full PDF: https://weizequan.github.io/2023/CGFormer/CGFormer_ViT.pdf
- **Contribution claim:** patch-wise correlation distributions differ between computer-generated and natural images; a ViT with token labelling exploits near/far patch correlation.
- **Structure:** standard IEEE journal arc — abstract with observation → method → "extensive experiments ... six publicly available datasets ... accuracy, generalization, and robustness" → code link in abstract.
- **Experiments:** six public datasets; classification accuracy, generalisation and robustness are the three headline axes.
- **Writing style:** observation-first ("we observe that..."), then named network, then breadth claim. Abstract ends with code availability.
- **Publishable because (inference):** a measurable forensic observation + a method built directly on it + multi-dataset generalisation/robustness evidence + released code. Reviewers could verify the claim from several angles.

**Lesson for Md:** Q1 abstracts often contain an observation, a named mechanism, dataset count, and code. Md's abstract contains honest limits but no dataset names, no code link, and the headline gain is over ordinary fusion rather than the strongest alternative.

### 3.2 Scalable Universal Adversarial Watermark — IEEE TIFS, 2024

- **Paper:** Qiao et al., "Scalable Universal Adversarial Watermark Defending Against Facial Forgery", *IEEE TIFS*, vol. 19, pp. 8998–9011, 2024. DOI 10.1109/TIFS.2024.3460387. Record: https://psau.sa.elsevierpure.com/en/publications/scalable-universal-adversarial-watermark-defending-against-facial/
- **Contribution claim:** prior adversarial watermarks need retraining per forgery model; the proposed expansion scheme (inheriting / defence / constraint steps) keeps prior defence range and extends to a new, unknown forgery model.
- **Experiments:** "extensive experimental results" claiming superior performance and reduced computational time vs state of the art (abstract-level evidence).
- **Writing style:** limitation of prior work stated as a scalability cost; method decomposed into three named steps; efficiency claimed alongside effectiveness.
- **Publishable because (inference):** it removes a deployment bottleneck (retraining per model) and quantifies both defence and compute. Proactive-forensics papers are judged on threat realism and cost, not only accuracy.

**Lesson for Md:** state the deployment constraint Md solves — frozen watermark/decoder/detector, only the decision rule is fitted — as a first-class contribution, and add runtime/compute numbers. Currently that advantage is present but buried.

### 3.3 Triple-Modality Interaction for Deepfake Detection — Information Fusion, 2024

- **Paper:** Yoon et al., "Triple-modality interaction for deepfake detection on zero-shot identity", *Information Fusion*, vol. 109, 102424, 2024. Publisher page: https://www.sciencedirect.com/science/article/pii/S1566253524002021
- **Contribution claim:** a new evaluation setting (zero-shot identity + one-shot deepfake, data-limited) plus TMI-Former, a multimodal transformer with vision extraction, representation, residual connection and late-level fusion.
- **Experiments:** FakeAVCeleb with non-overlapping identities across train/validation/test; unimodal vs multimodal comparison; accuracy/F1 reported for the hard setting.
- **Writing style:** the *setting* is sold as a contribution before the model. Abstract defines zero-shot identity and one-shot evaluation precisely, then the architecture, then numbers.
- **Publishable because (inference):** Information Fusion rewards a fusion mechanism plus a clearly defined hard regime. Even modest absolute numbers are acceptable when the regime is new and the comparison is controlled.

**Lesson for Md:** this is the closest precedent for Md's positioning. A hard, well-defined regime (damaged marks + photographic false-alarm constraint + unmarked-harm limit) can carry a paper even when absolute detector strength is low — but the regime must be named, motivated and compared against the strongest simple fusion rule. Md's +0.0233 over tuned confidence union must be framed with its interval and practical meaning, not hidden.

### 3.4 Capture Artifacts via Progressive Disentangling — IEEE TCSVT, 2025

- **Paper:** Zhou et al., "Capture Artifacts via Progressive Disentangling and Purifying Blended Identities for Deepfake Detection", *IEEE TCSVT* (arXiv version: https://arxiv.org/pdf/2410.10244).
- **Contribution claim:** coarse- and fine-grained disentangling separates blended identities; an Identity-Artifact Correlation Compression module, motivated by information bottleneck theory, purifies artifact features.
- **Experiments:** abstract claims superior detection and better generalisation vs state of the art (full tables in paper).
- **Writing style:** mechanism named after the failure mode (identity–artifact correlation); theory hook (information bottleneck) used to justify the module; contribution list tied to modules.
- **Publishable because (inference):** each module answers a named failure, and generalisation — the field's central weakness — is the headline result.

**Lesson for Md:** Md's modules (gate, rescue, abstention) also answer named failures, but the draft does not give each module a one-line failure → mechanism → evidence mapping in the introduction. Add that mapping.

### 3.5 Semantics-Oriented Multitask Learning — IEEE TCSVT, 2025

- **Paper:** Zou et al., "Semantics-Oriented Multitask Learning for DeepFake Detection: A Joint Embedding Approach", *IEEE TCSVT* (arXiv version: https://arxiv.org/pdf/2408.16305).
- **Contribution claim:** reframes deepfake detection from binary classification + manipulation auxiliary tasks to semantics-oriented multitask learning; automated dataset expansion for global attribute and local region labels; joint image–text embedding.
- **Experiments:** six DeepFake datasets; generalisability and human-understandable explanations claimed.
- **Writing style:** abstract explicitly criticises the prevailing framing, then offers a new framing, a dataset contribution, and a method. Introduction positions against manipulation-oriented detectors.
- **Publishable because (inference):** reframing + dataset expansion + multi-dataset evidence. Journals like contributions that other researchers can reuse (labels, protocol, benchmark).

**Lesson for Md:** the matched-edit diagnostic is Md's reusable-protocol contribution, analogous to a dataset/protocol contribution — but only if it is written as a protocol (inputs, controls, alignment measure, pass/fail criteria) and demonstrated on an external detector. The draft itself admits this is still missing.

### 3.6 Safeguarding Media Integrity (HODFF-DD) — Computers & Security, 2024

- **Paper:** Jayashre & Amsaprabhaa, "Safeguarding media integrity: A hybrid optimized deep feature fusion based deepfake detection in videos", *Computers & Security*, vol. 142, 103860, 2024. DOI 10.1016/j.cose.2024.103860. Record: https://colab.ws/articles/10.1016%2Fj.cose.2024.103860
- **Contribution claim:** hybrid InceptionResNetV1/V2 frame features + BiLSTM temporal classification + spotted-hyena optimisation; resilient across ethnicities and lighting.
- **Experiments:** Kaggle deepfake data, FaceForensics++ (five manipulation types) and FakeAVCeleb; accuracy >90% on several FF++ subsets.
- **Writing style:** security framing first (impersonation, defamation, misinformation), then architecture, then multi-dataset evaluation. Fairness/robustness dimensions (ethnicity, lighting) named explicitly.
- **Publishable because (inference):** security venue fit + several recognised datasets + robustness dimensions reviewers care about. The method itself is an ensemble of known parts; packaging and evaluation breadth carried it.

**Lesson for Md:** Computers & Security does not require a new backbone. It requires a security problem, a system, recognised datasets and robustness dimensions. Md would need a threat model, attack/removal evaluation and deployment discussion to fit this venue.

### 3.7 Lightweight AI-Generated Image Detection — Expert Systems with Applications, 2025

- **Paper:** Li et al., "Lightweight AI-Generated image detection based on enhanced common artifact features", *Expert Systems with Applications*, 2025. DOI 10.1016/j.eswa.2025.130500. Record: https://api.openalex.org/works/doi:10.1016%2FJ.ESWA.2025.130500
- **Contribution claim (from title/venue pattern):** common artifact features for AI-generated image detection with a lightweight model — efficiency as the selling point.
- **Writing style (inference from ESWA pattern):** applied problem, feature/architecture novelty, benchmark comparison, efficiency metrics (parameters/FLOPs/latency) beside accuracy.
- **Publishable because (inference):** ESWA rewards usable systems: a clear accuracy–efficiency trade-off on recognised benchmarks.

**Lesson for Md:** if Md targets ESWA, add parameters, latency, memory and throughput for gate+rescue vs baselines. A bounded logistic correction is cheap; prove it numerically.

### 3.8 Robust Deepfake Detection in Compressed Videos — ESWA, 2026

- **Paper:** Perelli et al., "Robust deepfake detection in compressed videos with scalable network strategies", *Expert Systems with Applications*, vol. 317, 131761, 2026. Open PDF: https://iris.unica.it/bitstream/11584/485366/1/1-s2.0-S0957417426006743-main.pdf
- **Contribution claim:** MPEG-based compression augmentation exposing the model to continuous compression levels at comparable training cost, plus Multi-Head and Multi-Branch architectures (classification + compression-level estimation).
- **Experiments:** FaceForensics++ and Celeb-DF under compressed scenarios; contribution bullets in the introduction mirror the method sections.
- **Writing style:** one deployment degradation (compression) is the organising problem; augmentation + architecture both serve that problem; received/revised/accepted dates show a normal major-revision cycle.
- **Publishable because (inference):** a realistic degradation, a matched training strategy, and evaluation exactly under that degradation.

**Lesson for Md:** Md's organising degradation is editing damage to marks. Every experiment should visibly serve that problem, including a compression/resizing sweep with fixed thresholds — currently edits are limited (identity, JPEG 50, crop, low-res 32 in confirmation).

---

## 4. The common Q1 writing pattern

Across these papers, the structure is remarkably consistent:

### Abstract (5 moves)
1. Problem + why it matters now.
2. Limitation of existing approaches, stated specifically.
3. "We propose X" — named method, 2–4 components.
4. Evidence: dataset count/names, headline metric vs baselines, robustness/generalisation axis.
5. Code/data availability or deployment implication.

### Introduction
- Opens with the threat/problem, not with definitions.
- Narrows to one failure mode the paper fixes.
- States contributions as 3–4 bullets, each later matched by a method subsection and an experiment.
- Often includes a figure early (pipeline or failure example).

### Related work
- Organised by approach family, ending each family with its limitation.
- Final paragraph states the gap in one or two sentences that the method directly fills.
- Closest prior work is compared explicitly, not merely cited.

### Method
- Problem formulation and notation table.
- Each module: motivation → equation → why it helps.
- Training objective and inference rule stated exactly enough to reimplement.
- Complexity/runtime where deployment is claimed.

### Experiments
- Datasets table (source, size, split, generators/manipulations).
- Baselines: strongest published methods, re-run or official models where possible; simple strong baselines included.
- Metrics matched to deployment (AUC, accuracy, F1, TPR at low FPR, bit accuracy, PSNR/SSIM for watermark quality).
- Main comparison table; cross-dataset/unseen-generator table; robustness/attack table; ablation table; sensitivity analysis.
- Qualitative examples / failure cases.
- Implementation details: hardware, epochs, optimiser, seeds, code link.

### Discussion / limitations / conclusion
- Restates the claim at the strength the evidence supports.
- Names failure modes and scope limits.
- Future work follows from the limits, not generic wishes.

**What Q1 papers rarely do:** report only prose results without a main table; compare only against weak baselines; claim general detection from one dataset; hide the strongest competitor; or leave a core equation undefined.

---

## 5. Section-by-section: Q1 pattern vs Md's current draft

| Section | Q1 pattern | Md's draft now | Gap |
|---|---|---|---|
| Title | Names method + task, sometimes the regime | "Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection" | Title implies general AI-image detection; evidence supports marked-image rescue + diagnostic. Narrow or strengthen detector. |
| Abstract | Problem → limitation → named method → datasets/baselines/numbers → code | Problem → gate+rescue → three-layer test → honest numbers incl. failures | No dataset/generator names, no code link, headline gain vs ordinary fusion (+0.0983) before strongest alternative (+0.0233). Reorder around strongest baseline. |
| Introduction | Threat, one failure mode, contribution bullets, early figure | Two evidence types, failure modes, four RQs, weak-detector warning, roadmap | No explicit contribution bullets; no failure→mechanism→evidence map; RQs are good but contributions are diffuse. |
| Related work | Families → limitation each → one-sentence gap | Very thorough: watermarking, detection, benchmarks, fusion, robustness, gap, closest prior work, still-missing | Strength. Risk: length and self-critique inside related work (II.F.1–F.3) read like a review report; move "what is still missing" to limitations/discussion. Verify every "no published..." claim. |
| Method | Notation, exact equations, objective, inference, complexity | Notation table, algorithm, gate/rescue equations, selective policy, evaluation protocol, implementation versions/seeds | Critical: `ψγ` closed form missing. No threat model. No complexity/runtime. Rescue feature list is good; training objective described in prose, should be one displayed objective. |
| Datasets | Public datasets, splits, generators, sizes in a table | COCO/Open Images/SD/DALL·E 3/Midjourney; GenImage BigGAN/ADM/VQDM in confirmation; retained-source table | Need one consolidated dataset table with source counts per split/collection/generator and licence/access route. 256×256 only. |
| Baselines | Strongest published + simple strong baselines, same protocol | UFD direct; static/hard/entropy gates; ordinary full-feature; tuned confidence union; complete-message union | Missing experimental DeepFakeBuster, Wu retraining, Guillaro matched training, Tree-Ring, reported Stable Signature, ImageDetectBench, full WAVES attacks. Label analogue vs exact clearly. |
| Metrics | AUC/accuracy/F1/TPR@FPR + quality (PSNR/SSIM) + efficiency | AUC, TPR5, marked/unmarked recall, photo FPR, coverage, selective accuracy, intervals | Strong low-FPR focus. Missing watermark imperceptibility (PSNR/SSIM) for the marks as used, calibration error, runtime. TPR5 is test-ROC descriptive — keep that caveat prominent. |
| Statistics | Often only means; better papers add CIs/tests | Source-paired bootstrap 2,000×, intervals, frozen confirmation, independent risk check | Strength — better than many Q1 papers. Add multiplicity handling and seed variance for fitted probes/rescue. |
| Robustness/attacks | Compression/resize/blur sweeps, adversarial/regeneration attacks | JPEG/crop/low-res views; VAE/DDIM reconstruction secondary study | Missing systematic edit sweep at fixed thresholds, removal/forgery/spoofing attacks, adaptive attack on gate/rescue, other resolutions. |
| Ablations | One table removing each component | Prose ablation: gate, matched edits, rescue, risk check, selective policy | Convert to ablation table with CIs. Gate full-test AUC gain is near zero (+0.0022/+0.0001, intervals include zero) — claim must stay on damaged-mark subset. |
| Results presentation | Main table + figures (ROC, robustness curves, examples) | Four tables total; results mostly prose; Fig. 1 pipeline | Missing main comparison table, ROC/PR curves, robustness curves, coverage–risk curve, failure examples. Figure 1 vs text consistency still unchecked. |
| Discussion/limitations | Claim restated at evidence strength; failure modes | Conclusion is admirably narrow and honest | Add separate Discussion: why rescue helps, when it cannot, deployment guidance, ethics/misuse, forged-mark risk. |
| Reproducibility | Code/data link, hyperparameters, hardware | Versions, seed, optimiser details; repo exists but snapshot lacks images/checkpoints/embeddings/outputs | Need public artefact: code, configs, split IDs, score files or exact reacquisition protocol, data/code availability statement. Gate closed form required. |
| Ethics/security | Threat model, misuse, privacy where relevant | Message ≠ authorship caveat present | Add attacker model (removal, forgery, spoofing, adaptive), false-accusation harm, and AI-use disclosure per journal policy. |

---

## 6. Missing-items table (priority order)

### Critical — likely rejection reasons if unfixed

| # | Missing item | Evidence needed to fix |
|---|---|---|
| C1 | Strong-detector validation: fusion only shown on weak probes (0.628/0.646 vs UFD 0.919) | Run gate+rescue on top of UniversalFakeDetect (official model) and/or a strong CLIP detector; report marked/unmarked/photo metrics at matched FPR. If gain vanishes, reposition as diagnostic/protocol paper. |
| C2 | Practical significance vs strongest alternative: +0.0233 < own 0.05 target | Either improve rescue to clear a pre-stated margin, or justify a smaller margin with cost/risk analysis (false-alarm budget, coverage) and state it before results. |
| C3 | Photographic safety not certified (upper limit 0.0504 > 0.05) | Larger independent photographic cohort so the upper confidence limit is clearly below target, or lower the claim to "observed FPR" without certification language. |
| C4 | Unmarked recall 0.1775 vs general detection title/abstract | Stronger passive detector, or narrow title/abstract/claims to marked-image rescue everywhere. |
| C5 | Gate transition `ψγ` closed form absent | Publish exact formula, parameters, and code; verify reported numbers reproduce from it. |
| C6 | Incomplete prior-work validation | Head-to-head table: UFD, DeepFakeBuster (exact or labelled analogue), Wu-style retraining or reasoned exclusion, Guillaro matched training, Tree-Ring/Stable Signature where feasible, ImageDetectBench/WAVES protocol elements. Exact vs analogue vs blocked must be labelled. |
| C7 | Retrospective evaluation | Prospective/frozen confirmation on new photographic collections + generator families not used in tuning, collected after freezing method and thresholds. |
| C8 | No threat/attacker model | Define attacker capabilities: edit, removal, regeneration, forgery/spoofing, adaptive attack on gate/rescue; evaluate at least removal + forgery. |

### Important — expected by Q1 reviewers

| # | Missing item | Evidence needed |
|---|---|---|
| I1 | Main comparison table + figures | One table: method × marked recall, unmarked recall, photo FPR, AUC, TPR@1%/5% FPR, coverage, with CIs. ROC, robustness and coverage–risk curves. |
| I2 | Robustness sweep | JPEG quality, resize, crop, blur, noise, recompression chains at fixed thresholds; multiple resolutions (e.g. 256/512/native). |
| I3 | Cross-generator generalisation | Leave-one-generator-out and unseen-generator confirmation; per-generator tables, not only pooled. |
| I4 | Watermark quality | PSNR/SSIM (and payload/bit accuracy) for DWT-DCT and TrustMark as embedded; embedding strength sensitivity. |
| I5 | Calibration + selective policy analysis | Reliability diagram/ECE; coverage–risk curve; per-edit selective results, not only pooled. |
| I6 | Seed/split variance | Multiple seeds/splits for probes and rescue; report mean ± SD beside bootstrap CIs. |
| I7 | Runtime/complexity | Parameters, latency/image, memory, throughput for probe, decoder, gate, rescue and baselines. |
| I8 | Failure cases | Figure/table of false positives, missed marked, forged/opposite-message cases with analysis. |
| I9 | External protocol validation | Apply matched-edit diagnostic to a detector outside the study; publish protocol inputs/controls/alignment measure/pass–fail criteria. |
| I10 | Data/code availability | Public repo release with configs, split IDs, scores, environment; dataset licences and reacquisition steps. |

### Polish — writing and presentation

| # | Item | Fix |
|---|---|---|
| P1 | Contribution bullets | Add 3–4 bullets in introduction, each mapped to a section and experiment. |
| P2 | Abstract reorder | Strongest baseline first; name datasets/generators; add code availability. |
| P3 | Related-work self-critique | Move II.F.3 "still missing" to Limitations; keep gap statement tight. |
| P4 | Terminology | Define TPR5, marked/unmarked, source vs row once; use consistently. Avoid explaining basic terms repeatedly. |
| P5 | Figure 1 check | Verify every box/label/number in Fig. 1 against final text. |
| P6 | References | Verify all 40 references, DOIs, and that each "no published..." claim is supported; remove publisher-summary-only citations or verify full text. |
| P7 | Author/affiliation metadata | Confirm author order, affiliations, corresponding author, funding, conflicts, AI-use disclosure. Co-authors must see B-Free removal before submission. |
| P8 | Journal formatting | IEEE two-column or Elsevier template, highlights/graphical abstract where required, cover letter naming fit. |

---

## 7. Concrete revision plan in priority order

1. **Decide the claim.** Marked-image rescue + matched-edit diagnostic (defensible now) vs general AI-image detection (requires C1+C4). Do not submit with a general claim on current numbers.
2. **Run rescue/gate on a strong detector** (UniversalFakeDetect official model first). This single experiment decides the paper's ceiling.
3. **Complete the prior-work validation table** with exact/analogue/blocked labels; include DeepFakeBuster-style confidence fusion as the key comparator.
4. **Enlarge photographic risk cohort** until the upper limit clears the target or the claim is downgraded.
5. **Publish the exact gate formula** and freeze code/configs/splits.
6. **Add robustness + attack evaluation**: edit sweep at fixed thresholds, regeneration, removal, forgery/spoofing, adaptive attack.
7. **Rebuild results presentation**: main table, ablation table, ROC/coverage–risk/robustness figures, failure cases.
8. **Rewrite abstract/introduction** around problem → failure → mechanism → strongest-baseline evidence → limits → code.
9. **Add threat model, deployment guidance, ethics and availability statements.**
10. **Choose journal by final evidence strength** (below), format to template, and write a cover letter that states the narrow claim honestly.

---

## 8. Target journal shortlist

| Rank | Journal | Fit | Main risk |
|---|---|---|---|
| 1 | IEEE TIFS | Best topical home for watermark + forensics + fusion; honest statistics and low-FPR focus suit it | Reviewers will demand strong detector baseline, threat model, attack evaluation; weak probe may be fatal without C1 |
| 2 | Computers & Security | Security/system framing; ensemble-of-known-parts precedent exists | Needs threat model, recognised datasets, deployment/attack evaluation; method novelty questioned |
| 3 | Information Fusion | Fusion mechanism + hard regime precedent (TMI-Former) | Fusion novelty vs confidence weighting must be proven; +0.0233 may be too small |
| 4 | Expert Systems with Applications | Applied, efficiency-friendly | Needs accuracy/efficiency advantage on benchmarks; current unmarked recall hurts |
| 5 | IEEE TCSVT | Multimedia/deepfake generalisation venue | Cross-dataset generalisation evidence currently thin |
| 6 | Pattern Recognition | Prestigious recognition venue | Detector strength far below field standard; only after major strengthening |
| 7 | IEEE TIP | Image-processing prestige | Novelty bar highest; not recommended on current evidence |

No journal choice guarantees acceptance. The same manuscript can be rejected at a lower-ranked journal for scope and accepted at a higher-ranked one for fit; quartile is a ranking label, not a quality certificate for an individual paper.

---

## 9. Sources

- CGFormer (TIFS 2024): https://weizequan.github.io/2023/CGFormer/CGFormer_ViT.pdf
- Scalable Universal Adversarial Watermark (TIFS 2024): https://psau.sa.elsevierpure.com/en/publications/scalable-universal-adversarial-watermark-defending-against-facial/
- Triple-Modality Interaction (Information Fusion 2024): https://www.sciencedirect.com/science/article/pii/S1566253524002021
- Capture Artifacts via Progressive Disentangling (TCSVT): https://arxiv.org/pdf/2410.10244
- Semantics-Oriented Multitask Learning (TCSVT): https://arxiv.org/pdf/2408.16305
- Safeguarding Media Integrity (Computers & Security 2024): https://colab.ws/articles/10.1016%2Fj.cose.2024.103860
- Lightweight AI-Generated Image Detection (ESWA 2025): https://api.openalex.org/works/doi:10.1016%2FJ.ESWA.2025.130500
- Robust Deepfake Detection in Compressed Videos (ESWA 2026): https://iris.unica.it/bitstream/11584/485366/1/1-s2.0-S0957417426006743-main.pdf
- SCImago 2024 Computer Science rankings: https://www.scimagojr.com/journalrank.php?area=1700&year=2024&type=j&order=titem&ord=desc
- SCImago 2024 Information Systems rankings: https://www.scimagojr.com/journalrank.php?category=1710&year=2024&type=j&order=tc&ord=desc
- SCImago 2024 Computer Vision and Pattern Recognition rankings: https://www.scimagojr.com/journalrank.php?year=2024&order=tc&ord=desc&category=1707
- SCImago 2024 Computer Science (miscellaneous) rankings: https://www.scimagojr.com/journalrank.php?area=1700&year=2024&wos=true&order=tc&ord=desc&category=1701
- TIFS quartile record: https://www.resurchify.com/impact/details/4000149002
- Pattern Recognition Q1 profile: https://scienceaijournal.com/journals/pattern-recognition-0031-3203
- Computers & Security Q1 profile: https://scienceaijournal.com/journals/computers-and-security-0167-4048
