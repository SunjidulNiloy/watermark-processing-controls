# Q1 readiness extras — ethics, authorship, integrity, reproducibility, power, and submission templates

**Date:** 13 December 2026
**Manuscript:** *Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection*
**Input read:** `../q1-journal-writing-research.md` (13 Dec 2026), with the companion
`q1-revision-plan.md` in this folder for the current numbers and licensing flags.
**Status:** proposed text and decision register only. Nothing here has been sent to a
journal, a co-author, or any third party.

> **No acceptance guarantee.** Nothing in this file — formatting, disclosure,
> sample size, cover letter, or journal choice — guarantees acceptance, a quartile
> outcome, a detector score, or a favourable review. Quartiles vary by ranking
> system, category, and year and must be re-verified on the submission date.
> Several headline numbers in the current draft (the "Track D" 500-source
> confirmation) are, per the revision plan, not yet traceable to the audited
> repository. Every template below therefore uses bracketed placeholders:
> **do not paste a number into a submission document until its originating run
> (manifest, per-source scores, frozen thresholds, code version) is produced.**

---

## 0. Decision register (summary — details in §11)

| # | Decision | Who decides | Blocks submission? |
|---|---|---|---|
| D1 | Final claim: marked-image rescue + matched-edit diagnostic vs general AI-image detection | All authors | Yes |
| D2 | AI-use inventory and disclosure wording (incl. any text-rewriting/humanising tool use) | All authors | Yes |
| D3 | Author list, order, equal-contribution marks, corresponding author | All authors | Yes |
| D4 | Each author's affiliation(s), email, ORCID iD (supplied by that author only) | Each author | Yes |
| D5 | Co-author sight/approval of B-Free comparison removal or retention | Shakira Tabassum, H.N. Ashiqur Ruhullah, Md Sunjidul Islam | Yes |
| D6 | Certification rule for photographic FPR: one-sided 95% vs upper end of two-sided 95% (one-sided 97.5%), fixed **before** the lockbox is opened | All authors | Yes |
| D7 | Photographic cohort size per collection and target (5% / 1% / 0.1%) | All authors | Yes, for any certification claim |
| D8 | Practical margin: keep 0.05, or justify a smaller margin **before** lockbox results | All authors | Yes |
| D9 | Code/data licence choices and what may legally be redistributed | All authors (+ licence check) | Yes |
| D10 | Funding, conflicts of interest, acknowledgements (incl. whether/how to thank non-authors) | All authors | Yes |
| D11 | Target journal and article type; page/APC limits checked that week | All authors | Yes |
| D12 | Preprint posting (yes/no, where, when) and its effect on self-overlap | All authors | No, but decide before posting |

---

## 1. Ethics, dual use, and harm framing

### 1.1 Threat model to state explicitly (currently missing)

Define, in the introduction or method, who the attacker is and what they can do.
Minimum arms to name — and either evaluate or explicitly place out of scope:

1. **Benign editing:** JPEG recompression, resize, crop, blur, format conversion.
2. **Mark removal:** regeneration (VAE/DDIM/SDEdit-style), adversarial removal,
   cropping out / overwriting the marked region.
3. **Mark forgery / spoofing:** embedding the (public, unkeyed) registered message
   into a genuine photograph, or an opposite-message mark into an AI image.
   Because the payload in the draft is public, *message recovery is not
   authentication*; say so in the abstract, method, and limitations.
4. **Adaptive attack:** attacker knows the gate/rescue rule and optimises against
   the fused score, not only against the decoder.
5. **Detector evasion on unmarked images:** the system must not be sold as
   protection against unmarked synthetic media when unmarked recall is low
   (0.1775 in Track D; 0.0246 in Phase 6 — never pool the two tracks).

### 1.2 False-accusation harm (the photographic-FPR ethics point)

A false positive here means calling a real photograph AI-generated. In
journalism, legal evidence, insurance, or academic-integrity settings that error
can damage a person's reputation or livelihood. The paper should therefore:

- report photographic FPR as a **harm endpoint with an upper confidence limit**,
  not as a footnote to accuracy (see §7 for sizing);
- report it **per collection** (Phase 6: COCO 0/200 vs Open Images 15/200 —
  pooling hides a 7.5% collection-level rate);
- recommend an **abstain / human-review band** for deployment rather than a
  hard binary label, and state that the output is evidence, not proof of origin;
- warn against sole-evidence use in punitive decisions.

### 1.3 Dual-use balance

Watermark-removal and forgery evaluations are standard defensive research, but
the manuscript should include one short paragraph: attack arms are evaluated to
measure robustness of a defensive system; no new removal/forgery capability is
released beyond what is needed to reproduce the evaluation; any released attack
code is labelled and licence-checked. Do not release a turnkey "strip the mark /
forge the mark" tool as a headline artefact without an author decision (D9).

### 1.4 Human subjects, privacy, and image content

- The study uses public image collections; **do not claim** IRB/ethics approval
  or exemption unless an institution has actually granted it. If the target
  journal asks, the honest answer is: secondary analysis of public datasets,
  no new data collected from people — confirm wording with the affiliation
  institution (D4).
- Photographs may contain identifiable people. Publish only licence-cleared
  example images; otherwise use schematic/synthetic illustrations labelled as
  such. Check per-image licences before printing any COCO/Open Images example
  (some Open Images items are NoDerivatives — an edited/cropped version in a
  figure may breach the licence even if the original may be shown).
- No biometric identification is performed; state that if faces appear in
  examples, they are shown only as detection inputs.

### 1.5 Proposed ethics/limitations paragraph (template)

> This system provides probabilistic evidence about image origin; it does not
> prove authorship. Because the registered payload is public, recovery of the
> message from an image shows only that the message was embedded at some point,
> by someone; an attacker can embed the same message into a genuine photograph.
> Photographic false alarms are therefore reported as a primary harm endpoint
> with an upper confidence limit, separately for each photographic collection.
> The method does not materially improve detection of unmarked synthetic
> images [confirm on lockbox], and it should not be used as the sole basis for
> punitive, legal, or editorial decisions about a person. Attack evaluations
> are included to measure defensive robustness.

---

## 2. AI-use disclosure

### 2.1 What the policies require (verify again at submission)

- **IEEE:** use of AI-generated content in an article — explicitly including
  text, figures, images, and code — must be disclosed in the acknowledgments
  section; the AI system must be identified, the sections using AI-generated
  content identified, and the level of use briefly explained. Editing/grammar
  enhancement is generally outside the policy's intent, and disclosure of that
  narrower use is recommended rather than required.
  Source: https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/
- **Elsevier journals** (Information Fusion, Pattern Recognition, ESWA,
  Computers & Security): a declaration of generative-AI use in writing is
  normally required at submission, AI tools cannot be listed as authors, and
  authors remain fully responsible for the content. Check the exact journal's
  Guide for Authors in the submission week; wording and placement differ.

In all cases: **an AI system is not an author**, cannot approve the manuscript,
and cannot take responsibility for errors. Every reference, number, equation,
and claim that AI tooling touched must be verified by a named human author
against a primary source or the run artefacts.

### 2.2 Inventory first, wording second (D2)

Before drafting the disclosure, the authors must complete this inventory
honestly. An incomplete inventory is the risk, not the disclosure itself.

| Tool / system | Used for (drafting, rewriting, code, figures, analysis, literature search, translation, grammar) | Sections / artefacts affected | Output retained verbatim, edited, or discarded? | Verified by (author name) | Disclose? (per journal policy) |
|---|---|---|---|---|---|
| [tool 1] | [ ] | [ ] | [ ] | [ ] | [ ] |
| [tool 2] | [ ] | [ ] | [ ] | [ ] | [ ] |

**Specific flag for the authors:** if any text-rewriting / "humanising" tool
was used on manuscript prose, that use must be discussed openly among the
authors before submission. Rewriting AI-generated text specifically to evade
AI-text detection, and then presenting the result as unaided human writing,
would misrepresent authorship. The safe routes are: (a) rewrite the passage
genuinely in the authors' own words from their own notes/results, and/or
(b) disclose the tool use exactly as the journal policy requires. No detector
score — from any tool — should be quoted in the manuscript, cover letter, or
author communications as evidence of originality.

### 2.3 Disclosure templates (choose and adapt; brackets must be resolved)

**Template A — editing/grammar only (only if the inventory truly shows this):**

> During the preparation of this work the authors used [tool/system] for
> language editing and grammar checking. After using this tool, the authors
> reviewed and edited the content as needed and take full responsibility for
> the content of the publication.

**Template B — substantive drafting/code/figure assistance (IEEE placement:
Acknowledgments):**

> The authors used [AI system, provider, version/date if known] to assist with
> [drafting/revising text in Sections X–Y / generating and debugging code in
> the reproducibility package / producing draft figures Z]. All AI-assisted
> text, code, and figures were reviewed, corrected where necessary, and
> verified by the authors against [primary sources / run artefacts]. The AI
> system is not an author and bears no responsibility for the content; the
> authors take full responsibility for all claims, references, and results.

**Template C — analysis assistance:**

> [AI system] was used to assist with [statistical calculations / sample-size
> computations / code review] reported in [Section/Appendix]. The calculations
> were independently checked by [author] using [method/software], and the
> checking code is included in the reproducibility package.

Rules for whichever template is used: name the system, name the sections, state
the level of use, and do not minimise. If a section was substantially drafted
by a tool, "language editing" is not an accurate description of it.

---

## 3. Author order, affiliation, and ORCID flags — do not invent

Recorded author names for this paper are **Shakira Tabassum**,
**Md Sunjidul Islam**, and **H.N. Ashiqur Ruhullah**. Nothing below assumes
their order, affiliations, or identifiers; every cell needs the named person's
own confirmation.

| Item | Shakira Tabassum | Md Sunjidul Islam | H.N. Ashiqur Ruhullah |
|---|---|---|---|
| Exact name spelling/initials for publication | [confirm] | [confirm — use exact legal/passport spelling, no title] | [confirm — expand initials or keep as H.N.?] |
| Position in author order | [decide jointly] | [decide jointly] | [decide jointly] |
| Equal-contribution footnote? | [yes/no] | [yes/no] | [yes/no] |
| Affiliation where the work was done | [supply] | [supply] | [supply] |
| Current affiliation (if different) | [supply] | [supply] | [supply] |
| Email for submission system | [supply] | [supply] | [supply] |
| ORCID iD | [author supplies own iD or registers] | [author supplies own iD or registers] | [author supplies own iD or registers] |
| CRediT roles | [assign] | [assign] | [assign] |
| Funding / grants to declare | [declare or "none"] | [declare or "none"] | [declare or "none"] |
| Conflicts of interest | [declare or "none"] | [declare or "none"] | [declare or "none"] |
| Approved final manuscript + supplement + cover letter | [date] | [date] | [date] |

Flags:

1. **ORCID:** never invent, guess, or copy an ORCID iD from a similar name.
   Each author registers/authenticates their own iD; the submitting author
   enters only what each co-author supplied. A missing ORCID is a minor delay;
   a wrong ORCID attaches the paper to a stranger.
2. **Affiliation:** use the institution where the work was actually done.
   Listing an institution that did not host/support the work (or omitting one
   that did) is an authorship-ethics problem, not a formatting choice. If an
   author has no institutional affiliation for this work, "Independent
   researcher, [city, country]" is honest — decide jointly.
3. **Corresponding author:** one named person, with an email that will remain
   monitored for years (post-publication queries, corrections). Decide who
   holds the reproducibility artefacts.
4. **Non-author contributors:** anyone who contributed but does not meet
   authorship criteria belongs in Acknowledgments, with their permission, and
   described by what they actually did (e.g. feedback on a draft) — not as a
   supervisor unless they were one.
5. **B-Free gate (D5):** all co-authors must see and approve the removal or
   retention of the B-Free comparison before submission. Do not submit while
   this is unresolved.
6. **Authorship criteria:** every listed author should be able to explain and
   defend the paper's main claims and approve the exact submitted files
   (manuscript, supplement, highlights/graphical abstract if any, cover
   letter). Gift/ghost authorship — in either direction — must be resolved
   before submission, not after review.

---

## 4. Plagiarism and self-overlap plan

There is no magic similarity percentage that makes a manuscript "safe".
Editors and reviewers judge *what* matches, not only how much. The plan:

1. **Run a similarity check before submission** (institutional iThenticate /
   Turnitin or the journal's own screening if offered pre-submission), on the
   full manuscript **including** supplement, figure captions, and tables.
2. **Inspect every match above a trivial length by eye.** Classify each as:
   (a) reference-list entry — fine; (b) standard terminology / method name —
   fine; (c) boilerplate (dataset names, metric definitions) — shorten and
   cite; (d) another author's sentence structure or distinctive phrasing —
   rewrite from understanding and cite; (e) own prior text — see step 4.
3. **Paraphrase is not a cure by itself.** Rewording a source sentence-by-
   sentence while keeping its structure and ideas, without citation, is still
   plagiarism. Summarise the idea, cite it, and move on. Direct quotations are
   rare in this field; if used, quote, cite, and keep them short.
4. **Self-overlap inventory.** List every prior output that shares text, data,
   figures, or results with this manuscript: earlier drafts, any preprint,
   conference/workshop version, thesis, project report, blog post. For each:
   what overlaps, whether it is cited in the manuscript, and whether the
   journal's prior-publication policy permits it. Methods text reused from
   the authors' own prior work still needs citation and, for substantial
   reuse, permission/licence compliance.
5. **No duplicate or simultaneous submission.** The same manuscript (or a
   minimally changed version) must not be under review at two venues. Track
   submissions in one log with dates and manuscript IDs.
6. **Figures and tables:** redraw, do not copy, figures from prior papers.
   If a figure/table is adapted from a published source, label it "adapted
   from [ref]" and obtain permission where the licence requires it.
7. **References:** verify every reference bibliographically from the primary
   source (authors, venue, year, DOI/pages). Delete or verify any reference
   known only from a summary/abstracting service. An AI-assisted reference
   list is a known hallucination risk — check that each cited work exists and
   actually supports the sentence citing it.
8. **Data overlap:** Track D and Phase 6 numbers must never be pooled or
   presented as one experiment; the supplement must state which track each
   number came from (see §8).
9. **Keep the similarity report** with the submission records, together with
   notes on how each flagged match was resolved.

---

## 5. Supplementary material outline

Main paper carries the claim; the supplement carries the audit trail. Every
supplementary item must be cited from the main text ("see Supplementary
Table S3"), and the supplement must not contain a claim that contradicts or
quietly upgrades the main text.

| Item | Contents |
|---|---|
| S1. Protocol and deviation log | Frozen analysis plan (hash, date), endpoints, margins, stopping/downgrade rules, every deviation with reason and date |
| S2. Dataset manifest summary | Per collection/generator: source counts per split, acquisition route, licence, exclusion counts with reasons |
| S3. Comparison-category table | Every prior method named: exact / official-model inference / faithful reimplementation / analogue / infeasible, what was run, on what images, version, licence |
| S4. Full per-stratum results | Per generator, per collection, per edit, seen vs held-out, worst stratum — with intervals, not only pooled |
| S5. Sensitivity analyses | §9 grid: thresholds, gate parameters, payload, embedding strength/PSNR, edit severity, seeds |
| S6. Negative and infeasible results | §9 table: everything attempted that failed, was null, or could not be run, with reasons |
| S7. Calibration and selective policy | Reliability diagrams, ECE/Brier, coverage–risk curves at matched coverage, per-edit selective FPR |
| S8. Runtime and complexity | Parameters, latency/image, memory, throughput per component and baseline; hardware stated |
| S9. Failure cases | False positives, missed marked, opposite/attacker-marked examples (licence-cleared images or labelled schematics) |
| S10. Secondary studies | Reconstruction/caption-residual studies and any CIFAKE-type pilot, labelled secondary/exploratory, if retained at all |
| S11. Reproducibility and licensing detail | Artefact inventory, licences, reacquisition instructions, environment, seeds (§6) |
| S12. Notation and hyperparameter search space | Full symbol table; search ranges, selection rule, selected values |

File hygiene: one supplementary PDF (or the journal's required format),
numbered S1, S2, … for tables/figures, page numbers, title/authors matching
the main manuscript, and a statement of what is *not* in the supplement and
why (e.g. image pixels withheld for licence reasons, with IDs provided).

---

## 6. Reproducibility package

### 6.1 Non-negotiable contents

The gate transition `ψγ` currently lacks a closed form in the draft; without
it the method cannot be reimplemented. The package must contain the exact
formula, and the reported numbers must reproduce from it.

```
reproducibility-package/
  README.md                  # what this is, claim map, how to run, expected outputs
  LICENSE                    # code licence (D9); data licences listed separately
  CITATION.cff               # authors as confirmed in §3; no invented ORCIDs
  environment/
    requirements.lock        # pinned versions; python version; CUDA/cuDNN if used
    Dockerfile (optional)
  configs/                   # every run config, incl. frozen thresholds + hashes
  src/                       # embedding, decoding, probe, gate, rescue, evaluation
  scripts/
    00_acquire_data.*        # IDs + official download routes; no redistributed pixels
    01_build_manifest.*      # source-level splits, hashes, decontamination
    02_extract_scores.*      # per-source/per-view scores for every system
    03_fit_and_freeze.*      # fitting on development data only; freeze + hash
    04_evaluate_lockbox.*    # one command; refuses to refit on lockbox
    05_make_tables_figures.* # regenerates every table/figure from score files
    06_power_calculations.*  # §7 computations, runnable
  manifests/
    sources.csv              # source_id, collection, generator, split, sha256, licence
    arms_views.csv           # derivation of every arm/view from a source
  scores/                    # per-source/per-view scores (see schema below)
  results/                   # aggregate JSON/CSV exactly as printed in the paper
  tests/
    smoke_test.*             # tiny synthetic input; checks gate formula + pipeline
  DEVIATIONS.md              # mirrors Supplementary S1
  NEGATIVE_RESULTS.md        # mirrors Supplementary S6
```

### 6.2 Score-file schema (one row per source × arm × view × system)

`source_id, collection, generator, split, arm, view, payload_id, system,
system_version, weights_sha256, passive_score, decoder_features…, gate_weight,
rescue_correction, fused_score, threshold, decision, message_recovered,
bit_agreement, runtime_ms`

Without per-source scores, no paired test, ROC, subgroup, or threshold
analysis can be checked — that is the current repo's central weakness.

### 6.3 Rules

- **One-command reproduction** of tables/figures from score files; a separate,
  honestly-labelled route for full re-extraction from reacquired data.
- **Expected outputs with tolerances:** state which numbers reproduce exactly
  (deterministic, from scores) and which only approximately (retraining,
  hardware nondeterminism), with the tolerance.
- **Seeds everywhere:** data selection, payload choice, training, bootstrap
  (2,000 draws, seed stated). Report seed variance, not only bootstrap CIs.
- **Frozen artefacts hashed:** thresholds, configs, weights, manifest —
  SHA-256 listed in README and in the supplement.
- **Anonymised review version** if the journal uses double-blind review:
  strip author names, affiliations, and identifying repo history; check file
  metadata. Decide per journal (D11) — IEEE Transactions are typically
  single-blind, but verify.
- **Archival deposit:** a versioned DOI (e.g. Zenodo/OSF) for the exact
  submission snapshot, so "code available at [link]" cannot silently change
  after review. Authors decide the host and licence (D9).
- **Availability statement must match reality.** Template:

> Code, configurations, split manifests (source identifiers and hashes), and
> per-source score files are available at [DOI/link] under [licence]. Image
> pixels are not redistributed because [licence reason]; Supplementary
> Section S11 gives reacquisition instructions from the original providers.
> [Model weights are / are not] included because [licence reason].

---

## 7. Data and model licensing

Verify each licence **at download date** and record version/date in the
manifest; the summary below is a checklist, not legal advice.

| Asset | Known constraint to verify | Safe publication route |
|---|---|---|
| COCO images | Per-image licences (mostly CC BY) | Publish IDs/URLs + hashes; attribute as required; check examples individually |
| Open Images | Per-image CC licences, incl. NoDerivatives items | Publish IDs only; never publish edited derivatives of ND items |
| GenImage | CC BY-NC-SA plus additional terms (per revision-plan audit) | Non-commercial, share-alike obligations; IDs + instructions, not a re-hosted copy, unless terms clearly allow |
| SD / DALL·E 3 / Midjourney outputs | Provider terms of use; output ownership/use terms differ | Confirm research publication + redistribution terms per provider; prefer IDs/prompts/seeds where redistribution is unclear |
| TrustMark, DWT–DCT components | Component licences/weights terms | Cite, version, hash; redistribute only if licence allows |
| UniversalFakeDetect | Code/weights licence | Official-model inference; cite; do not re-host weights unless allowed |
| B-Free (Guillaro et al.) | Non-profit restriction (per audit) | Inference only if terms permit; no commercial framing; co-author gate D5 |
| Stable Signature | CC-BY-NC (per audit) | Non-commercial only; label any diagnostic use |
| DeepFakeBuster / AdvMark / ConMark / Tree-Ring / HiDDeN / DIRE / Wang CNN | Varies; some non-commercial or unavailable | Comparison-category table (S3) records licence + run status for each |
| Authors' own code | Authors choose (e.g. MIT/Apache-2.0 for code) | Code licence cannot override NC terms of data/weights it loads; state both |
| Authors' derived scores/manifests | Authors' to license, subject to source terms | Usually shareable; check NC/share-alike triggers before applying a permissive licence |

Decision needed (D9): if any component is non-commercial-only, the paper and
package must not imply commercial deployment rights. A permissive code licence
plus NC data/weights is a common, honest combination — say so explicitly.

---

## 8. Power and sample size

All calculations below were computed for this file (exact binomial /
Clopper–Pearson and normal-approximation paired-difference formulas as stated)
and should be re-run from the package script `06_power_calculations.*` before
the protocol is frozen. **Unit of analysis is the source image**, never the
row: views, payloads, and edits derived from one source are dependent copies.

### 8.1 Photographic FPR certification — setup

Let $n$ = number of independent photographic **sources** in the lockbox,
$k$ = number falsely flagged (any-view source-level decision), $\hat p = k/n$,
and $p$ = true photographic FPR at the frozen threshold. Certification against
a target $p_0$ (e.g. 0.05) means the **upper confidence limit** $U(k,n)$ is
below $p_0$ — not merely $\hat p < p_0$.

Clopper–Pearson upper limit (one-sided level $1-\alpha$):

$$U(k,n) = \mathrm{Beta}^{-1}(1-\alpha;\; k+1,\; n-k), \qquad U(0,n)=1-\alpha^{1/n}.$$

**Why the current result fails, and the alpha decision (D6).** The draft's
independent COCO check is $\hat p = 0.0200$ with upper limit 0.0504. That
0.0504 is exactly the upper end of the **two-sided** 95% Clopper–Pearson
interval for $k=4, n=200$ (one-sided 97.5% limit). The one-sided 95% limit
for the same data is 0.0452, which would pass a 0.05 target. Switching from
the two-sided to the one-sided rule *after* seeing that it flips the verdict
is not legitimate. The authors must pre-declare one rule before the lockbox
is opened — this file sizes the study for the stricter, already-used rule
($\alpha = 0.025$, i.e. upper end of two-sided 95%) and shows the one-sided
95% numbers only for comparison. Whichever rule is chosen, report point
estimate, upper limit, target, and verdict as four separate items.

**Heterogeneity warning.** Phase 6 photographic FPR was COCO 0/200 (upper
limit 0.0183) vs Open Images 15/200 = 0.0750 (upper limit 0.1207); pooled
15/400 = 0.0375 (upper limit 0.0611) also fails a 0.05 target. A pooled
certificate that hides a failing collection is not a safety result. Size
**per collection**, and pre-declare whether certification must hold per
collection, pooled, or both (recommended: per collection, with pooled as
secondary). With $m$ collections certified simultaneously, consider a
multiplicity adjustment (e.g. Bonferroni $\alpha/m$): at $n=1000$ per
collection, target 0.05, the maximum allowable false alarms fall from
$k\le36$ ($m=1$) to $k\le34$ ($m=2$), $k\le33$ ($m=4$), $k\le31$ ($m=8$),
and power at true $p=0.03$ falls from 0.88 to 0.80 / 0.75 / 0.62.

### 8.2 Zero-false-alarm shortcut (rule of three, exact)

If $k=0$, certification needs $n > \ln\alpha\,/\,\ln(1-p_0)$:

| Target $p_0$ | $n$ needed if $k=0$, $\alpha=0.025$ | $n$ needed if $k=0$, $\alpha=0.05$ |
|---|---|---|
| 0.05 | 72 | 59 |
| 0.01 | 368 | 299 |
| 0.005 | 736 | 598 |
| 0.001 | 3,688 | 2,995 |

This is a best case, not a design: a single false alarm breaks it. Design
for power instead (§8.3).

### 8.3 Power-based sizing for the 5% target

Power $= P_p\bigl(U(K,n) < 0.05\bigr)$ where $K \sim \mathrm{Binomial}(n,p)$,
$\alpha = 0.025$. Smallest $n$ (photographic sources **per collection** if
certifying per collection) achieving the stated power, with the maximum
allowable false-alarm count $k_{\max}$ at that $n$:

| True FPR $p$ | $n$ for 80% power | $k_{\max}$ | $n$ for 90% power | $k_{\max}$ |
|---|---|---|---|---|
| 0.005 | 110 | 1 | 142 | 2 |
| 0.010 | 142 | 2 | 173 | 3 |
| 0.020 | 312 | 8 | 390 | 11 |
| 0.030 | 780 | 27 | 1,083 | 40 |
| 0.0375 | 2,203 | 90 | 2,902 | 122 |

Round-number power at $\alpha=0.025$ (one-sided 95% power in parentheses):

| $n$ per collection | $k_{\max}$ ($\alpha=.025$) | Power if $p=0.01$ | $p=0.02$ | $p=0.03$ | $p=0.0375$ |
|---|---|---|---|---|---|
| 200 | 3 | 0.86 (0.95) | 0.43 (0.63) | 0.15 (0.28) | 0.06 (0.13) |
| 400 | 11 | 1.00 (1.00) | 0.89 (0.94) | 0.46 (0.58) | 0.18 (0.26) |
| 500 | 15 | 1.00 (1.00) | 0.95 (0.97) | 0.57 (0.67) | 0.23 (0.31) |
| 1,000 | 36 | 1.00 (1.00) | 1.00 (1.00) | 0.88 (0.94) | 0.44 (0.58) |
| 2,000 | 80 | 1.00 | 1.00 | 1.00 | 0.74 (0.84) |
| 3,000 | 126 | 1.00 | 1.00 | 1.00 | 0.91 (0.96) |

Reading: the current $n=200$ per collection had only ~43% power to certify
5% even if the true FPR were 0.02 — the 0.0504 near-miss was the expected
outcome of an undersized check, not bad luck. If the true rate is near the
Phase 6 pooled 0.0375, certification at 5% needs roughly 2,200–2,900
sources per collection; if a collection's true rate is at or above 0.05
(as Open Images' observed 0.075 suggests it may be), **no sample size
certifies it** — larger $n$ only proves the failure more precisely. The
remedy then is a better threshold/system (recalibrated on separate
calibration sources), not more lockbox photographs.

**Recommendation (decision D7):** recalibrate so the worst collection's
expected FPR is $\le 0.02$–$0.03$, then use **1,000 photographic sources per
collection** for the lockbox (power 0.88 at $p=0.03$, ~1.00 at $p=0.02$,
$\alpha=0.025$), plus a **separate calibration set** of comparable size —
calibration sources cannot double as lockbox sources, and a threshold fitted
to hit exactly 5%/1% on finite calibration data carries its own uncertainty,
which must be propagated (bootstrap over calibration sources) rather than
treated as exact.

### 8.4 Stricter targets: 1% and 0.1%

Power at $\alpha=0.025$, target $p_0=0.01$:

| $n$ | $k_{\max}$ | Power if $p=0.001$ | $p=0.002$ | $p=0.005$ | $p=0.0075$ |
|---|---|---|---|---|---|
| 500 | 0 | 0.61 | 0.37 | 0.08 | 0.02 |
| 1,000 | 3 | 0.98 | 0.86 | 0.26 | 0.06 |
| 2,000 | 11 | 1.00 | 1.00 | 0.70 | 0.18 |
| 3,000 | 19 | 1.00 | 1.00 | 0.88 | 0.27 |
| 5,000 | 36 | 1.00 | 1.00 | 0.99 | 0.45 |
| 10,000 | 80 | 1.00 | 1.00 | 1.00 | 0.74 |

Certifying 1% is realistic only if the true FPR is $\le$0.005 and
$n\approx3{,}000$ per collection. Certifying 0.1% ($p_0=0.001$) needs
$n\approx19{,}000$–$25{,}000$ for 80–90% power even if the true rate is
0.0005 (one-sided $\alpha=0.05$; more at $\alpha=0.025$), and ~50,000
sources merely to expect ~50 false alarms. Unless that scale is genuinely
available, TPR@0.1%FPR must be labelled exploratory/descriptive, never
certified. Do not substitute AUC or accuracy for an underpowered FPR claim.

### 8.5 The +0.05 practical margin — three different questions

Current Track D result vs tuned confidence union: $\hat\Delta = +0.0233$,
95% CI $[0.0125, 0.0342]$. Report three verdicts separately:

1. **Statistical superiority:** CI excludes 0 — **met** (lower limit 0.0125).
2. **Point estimate reaches the practical margin:** $\hat\Delta \ge 0.05$ —
   **not met** (0.0233).
3. **Practical superiority proven:** lower CI limit $\ge 0.05$ — **not met**,
   and not close.

Sample size cannot rescue verdicts 2–3 if the true effect stays at 0.0233:
enlarging $n$ narrows the interval around ~0.0233 and *refutes* the 0.05
margin more precisely. Proving $\Delta > 0.05$ requires a genuinely larger
true effect (better method) or a smaller, pre-justified margin (D8) —
chosen before lockbox results are seen, with a cost/risk justification
(e.g. false-alarm budget, coverage gained per unit FPR), never lowered
post hoc to fit the observed 0.0233.

For a paired per-source difference $d_i$ (rescue minus comparator, averaged
over that source's pre-declared views) with variance $\sigma_d^2$, one-sided
$\alpha=0.025$ (lower end of two-sided 95% CI), the required number of
**marked AI sources** is approximately

$$n \;=\; \frac{(z_{0.975}+z_{\text{power}})^2\,\sigma_d^2}{(\Delta-\Delta_0)^2},$$

where $\Delta$ is the assumed true effect and $\Delta_0$ the null boundary
(0 for superiority, 0.05 for practical superiority). $\sigma_d^2$ must be
estimated from development per-source scores before freezing — the table
spans plausible values. (Back-calculation: the current CI half-width 0.0109
implies SE $\approx$ 0.0055; if that rested on ~300 independent sources,
$\sigma_d^2 \approx 0.009$ — but the Track D archive is unverified, so treat
this only as a plausibility anchor, and never power from row counts.)

| Question | $\sigma_d^2=0.01$ | 0.025 | 0.05 | 0.10 | 0.15 |
|---|---|---|---|---|---|
| Detect $\Delta=0.05$ vs 0 (80% / 90% power) | 32 / 43 | 79 / 106 | 157 / 211 | 314 / 421 | 471 / 631 |
| Detect $\Delta=0.0233$ vs 0 (replication) | 145 / 194 | 362 / 484 | 723 / 968 | 1,446 / 1,936 | 2,169 / 2,904 |
| Prove $\Delta>0.05$ if true $\Delta=0.065$ | 349 / 467 | 873 / 1,168 | 1,745 / 2,335 | 3,489 / 4,670 | 5,233 / 7,005 |
| Prove $\Delta>0.05$ if true $\Delta=0.08$ | 88 / 117 | 219 / 292 | 437 / 584 | 873 / 1,168 | 1,309 / 1,752 |
| Prove $\Delta>0.05$ if true $\Delta=0.10$ | 32 / 43 | 79 / 106 | 157 / 211 | 314 / 421 | 471 / 631 |

If the endpoint is instead a single binary decision per source, replace
$\sigma_d^2$ by $q-\Delta^2$ where $q$ is the discordant-pair rate
(McNemar form); e.g. detecting 0.05 vs 0 at $q=0.10/0.15/0.20$ needs
307 / 464 / 621 sources at 80% power. Inflate all figures for strata
(generator × edit) if per-stratum claims are wanted, and for any
multiplicity/gatekeeping across the primary + harm endpoints. The harm
endpoints (unmarked-recall non-inferiority margin, opposite/attacker-marked
FPR, edited-vs-clean FPR gap) need their own sizing with margins fixed in
the frozen protocol; a study powered only for the primary difference is
not powered to declare "no harm".

### 8.6 Design summary to freeze

- Primary: paired marked-recall difference vs strongest pre-declared
  comparator, $n$ from §8.5 with $\sigma_d^2$ measured on development data.
- Photographic lockbox: 1,000 sources/collection minimum for a 5% claim
  (more per §8.3–8.4 if true FPR or target demands); separate calibration set.
- Pre-declare: $\alpha$ rule (D6), per-collection vs pooled (D7), margin
  (D8), gatekeeping order (primary → harm endpoints), and the downgrade
  rule if any endpoint fails. No optional stopping, no adding photographs
  after peeking at $k$ to push $U$ below target — sequential looks require
  a pre-declared alpha-spending plan.

---

## 9. Sensitivity analyses and negative results

### 9.1 Pre-declared sensitivity grid (report all cells, not the best cell)

| Dimension | Vary | Hold fixed | Report |
|---|---|---|---|
| Operating threshold | Calibration target 5% / 1% (0.1% exploratory) | Method, lockbox | Marked/unmarked recall, photo FPR + upper limit per collection |
| Gate parameters ($\delta$, $\gamma$, $\psi_\gamma$ form) | Pre-declared grid around selected pair | Threshold rule | Damaged-mark subset gain; full-test gain (currently +0.0022/+0.0001, intervals include zero — claim stays on the subset) |
| Rescue bound / penalty weights | Bound $B$, unmarked-harm penalty | Features, splits | Harm–benefit frontier, not a single tuned point |
| Payload | Each payload separately + pooled | Sources, edits | Message recovery vs classification, kept separate |
| Embedding strength / quality | PSNR levels around the used setting | Decoder, detector | PSNR/SSIM + bit accuracy + recall trade-off |
| Edit severity | JPEG quality, resize factor, crop fraction, blur/noise levels | Thresholds (fixed) | Robustness curves at fixed thresholds |
| Resolution | 256 / 512 / native where feasible | Pipeline otherwise | Pipeline-sensitivity (cf. UFD native 0.9192 vs common-input 0.8915) |
| Seeds / splits | $\ge$5 seeds for fitted probes/rescue | Protocol | Mean ± SD beside bootstrap CIs |
| Subgroups | Generator, collection, edit, seen vs held-out | — | Forest plot; worst stratum named |
| Comparator strength | Ordinary fusion → tuned union → full logistic | Lockbox | Gain vs *strongest* alternative headlined |

Sensitivity results that overturn the headline claim belong in the main
paper's limitations, not only in the supplement.

### 9.2 Negative-results table (template — keep every row that applies)

| Attempt / result | Outcome | Where reported | Implication stated in paper |
|---|---|---|---|
| Gate on full test set | Gain ≈ +0.0022/+0.0001, CI includes zero | [section] | Gate claim restricted to damaged-mark subset |
| Rescue vs tuned confidence union | +0.0233 [0.0125, 0.0342], below 0.05 margin | [section] | Statistically positive, practical margin not met |
| Full logistic fusion (Phase 6) | 0.7690 vs proposed 0.7440 marked TPR | [section] | Constrained rescue justified, if at all, by harm profile — measured, not asserted |
| Unmarked recall | 0.1775 (Track D) / 0.0246 (Phase 6) | [section] | No general-detection claim |
| Photographic certification | Upper limit 0.0504 > 0.05; Open Images 15/200 | [section] | Not certified; per-collection reporting |
| Reconstruction/caption residual study | Gain 0.0294 [0.0000, 0.0784], includes zero | Supplement S10 or removed | Secondary; does not support main claim |
| [Method attempted and infeasible: name] | [blocked because …] | Supplement S3/S6 | Labelled infeasible, never implied as run |
| [Attack that breaks the mark: name] | [recovery/recall after attack] | [section] | Robustness claim narrowed to surviving edits |

Silent omission of attempted-and-failed methods is reporting bias; the
comparison-category table (S3) plus this table are the antidote reviewers
for this venue will look for.

---

## 10. Formatting and submission templates

### 10.1 IEEEtran (IEEE Transactions, e.g. TIFS/TCSVT/TIP)

- Start from the journal's current template via the IEEE Template Selector;
  typical class line: `\documentclass[journal]{IEEEtran}`. Do not add
  `geometry`, change margins/fonts, or compress spacing to fit — page limits
  are enforced as written; check the journal's limit and overlength charges
  (report any fee to the authors with a BDT conversion before deciding).
- Title in title case; authors with `\thanks{}` affiliation footnotes
  (journal style) using only the §3-confirmed affiliations; corresponding
  author identified as the journal requires.
- Abstract: single paragraph, no citations, define abbreviations; length per
  journal (often ~150–250 words — verify). `IEEEkeywords` index terms.
- Figures: caption **below**, tables: caption **above**; `\label` after
  `\caption`; one-column `figure`/`table`, two-column `figure*`/`table*`
  (floats to page top); every figure legible at column width and in
  grayscale; vector PDF/EPS for line art, $\ge$300 dpi raster for images.
- Equations numbered; the gate $\psi_\gamma$ in closed form (§6.1); long
  equations split rather than shrunk.
- References: IEEE numbered style, ordered by first citation
  (`IEEEtran.bst` if using BibTeX); DOIs where available; every reference
  cited, every citation listed.
- Acknowledgments section carries funding **and** the AI-use disclosure
  (§2.3, Template B/C) for IEEE venues.
- Supplementary material as a separate file per journal instructions;
  author biographies/photos only if/when the journal requests them
  (typically at acceptance for Transactions).
- Compile clean: no undefined references/citations, no overfull boxes
  spilling into margins, fonts embedded, PDF/A-compatible if required.
- If the journal is double-blind, anonymise manuscript + supplement +
  artefact links and scrub PDF metadata; if single-blind, do not anonymise
  half-heartedly. Verify which applies (D11).

Minimal skeleton (placeholders only — affiliations/ORCIDs from §3):

```latex
\documentclass[journal]{IEEEtran}
\usepackage{graphicx,amsmath,amssymb,booktabs,url}
\begin{document}
\title{[Narrowed Title: Marked-Image Rescue \ldots]}
\author{[Author One]\thanks{[Affiliation as confirmed; email]},
        [Author Two]\thanks{[...]},
        and~[Author Three]\thanks{[...]}}
\maketitle
\begin{abstract}
[Problem -> limitation -> named mechanism -> strongest-baseline evidence
 -> harm endpoints -> limits -> artefact availability. No citations.]
\end{abstract}
\begin{IEEEkeywords}
[watermarking, image forensics, AI-generated image detection, fusion,
 false-alarm control]
\end{IEEEkeywords}
\section{Introduction}
% threat model early; contribution bullets mapped to sections/tables
\section{Related Work}
% families -> limitation each -> one-sentence gap; comparison-category table
\section{Method}
% notation, closed-form gate, rescue objective as one displayed equation,
% inference rule, complexity
\section{Evaluation Protocol}
% lockbox/calibration, arms/views, endpoints, margins, statistics, licences
\section{Results}
% main table first; harm panel; ablations; attacks; sensitivity
\section{Discussion and Limitations}
% claim restated at evidence strength; ethics paragraph (Section 1.5)
\section{Conclusion}
\section*{Acknowledgment}
% funding + AI-use disclosure (Section 2.3)
\bibliographystyle{IEEEtran}
\bibliography{refs}
\end{document}
```

### 10.2 Elsevier venues (Information Fusion / Pattern Recognition / ESWA / Computers & Security)

Use the journal's Guide for Authors (single-column review manuscript unless
stated otherwise), structured abstract if required, keywords, CRediT author
statement, declaration of competing interest, data-availability statement,
and the generative-AI declaration (§2) in the journal's prescribed place.
Highlights and graphical abstract per §10.4–10.5 where required/encouraged.

### 10.3 Cover letter template

> Dear Editor-in-Chief and Editors of [Journal],
>
> We submit our manuscript, "[Title]," for consideration as a [article type]
> in [Journal]. [One sentence: the deployment failure mode — watermark
> evidence can harm unmarked/photographic decisions at low-false-alarm
> operating points.] We propose [named mechanism in one sentence] and
> evaluate it under [frozen lockbox protocol: collections, generators,
> arms/views, $n$ sources] against [strongest comparators, labelled
> exact/official/analogue].
>
> The central findings are stated at the strength the evidence supports:
> [primary result with interval vs strongest baseline]; [harm endpoints:
> unmarked recall, per-collection photographic FPR with upper limit];
> [what the method does **not** do]. [If applicable: the gain does not
> reach our pre-stated 0.05 practical margin / photographic risk is not
> certified at the 1% level — we report this rather than claim it.]
>
> This work fits [Journal] because [scope match: e.g. multimedia forensics,
> watermark evidence fusion, low-FPR evaluation]. Code, configurations,
> split manifests, and per-source scores are available at [DOI/link];
> image pixels are not redistributed for licence reasons, and
> reacquisition instructions are provided.
>
> This manuscript is original, is not under consideration elsewhere, and
> [has not been published previously / a preprint is posted at … and is
> cited]. All authors have approved the submitted version. [Funding /
> conflicts statement.] [AI-use disclosure sentence consistent with §2.]
> We suggest the following reviewers, who have no conflict with the authors:
> [names, affiliations, emails — only people the authors genuinely believe
> are qualified and unconflicted; or omit if the journal discourages
> suggestions.] [Opposed reviewers, if any, with brief factual reason.]
>
> Corresponding author: [name, affiliation, email, ORCID if supplied].
>
> Yours faithfully, [corresponding author], on behalf of all authors.

Cover-letter rules: no acceptance predictions, no quartile boasting, no
numbers that are not in the manuscript, no undisclosed prior version, and
the narrow claim — an editor who discovers the broad claim in review will
trust the paper less, not more.

### 10.4 Highlights template (Elsevier: 3–5 bullets, max 85 characters each incl. spaces)

Draft from final lockbox numbers only; recount characters after inserting
numbers. Illustrative shape (replace bracketed values):

- `Bounded rescue raises marked recall by [x.xx] over tuned confidence fusion.`
- `Matched real edits show part of the fusion gain is an edit artefact.`
- `Photographic FPR is certified per collection with an upper limit.`
- `Unmarked recall stays low; the claim is marked-image rescue only.`
- `Code, manifests and per-source scores are openly available.`

Do not include a highlight the results section does not prove (e.g. do not
write "certified" if §8's verdict is "not certified").

### 10.5 Graphical abstract template

Elsevier-style specification to verify per journal: separate file, minimum
531 × 1328 px (h × w) or proportionally larger, readable at 5 × 13 cm,
TIFF/EPS/PDF preferred. Content layout (left → right, three panels, minimal
text, colourblind-safe palette, no licence-restricted example images):

1. **Problem:** received image → two evidence arrows (passive detector score;
   watermark decoder) with a conflict/damage icon; caption
   "Damaged marks, photographic false alarms".
2. **Mechanism:** gate + bounded positive-only rescue + dead-zone fallback +
   abstain band; caption "Reliability-gated bounded rescue".
3. **Evidence:** two numbers only — primary gain vs strongest baseline with
   interval, and per-collection photographic FPR upper limit vs target —
   plus "unmarked recall unchanged/low" if that is the honest result.

If a panel needs a paragraph to explain, it belongs in Figure 1 of the
paper, not in the graphical abstract. Any AI-generated graphical-abstract
artwork falls under the §2 disclosure.

---

## 11. Decisions for the user and co-authors (full list)

**Blocking (resolve before submission):**

1. D1 claim scope and resulting title/abstract wording.
2. D2 AI-use inventory (§2.2) signed off by all authors; disclosure template
   chosen; any humanising-tool use resolved as in §2.2.
3. D3 author order, equal contribution, corresponding author.
4. D4 affiliations, emails, ORCID iDs — each supplied by that author.
5. D5 B-Free removal/retention seen and approved by Shakira Tabassum and
   H.N. Ashiqur Ruhullah (and Md Sunjidul Islam).
6. D6 FPR certification rule ($\alpha=0.025$ recommended, matching the
   existing 0.0504) fixed before lockbox.
7. D7 photographic target and per-collection $n$ (recommendation §8.3:
   recalibrate worst collection to $\le$0.02–0.03 expected FPR, then
   1,000 sources/collection lockbox + separate calibration set; 1% target
   only with $\approx$3,000/collection and true FPR $\le$0.005).
8. D8 keep the 0.05 margin (and improve the method) or pre-justify a
   smaller margin with cost/risk analysis — not after seeing lockbox data.
9. D9 code/data/weights licences; artefact host and DOI; dual-use release
   scope (§1.3).
10. D10 funding, conflicts, acknowledgements (including permission from
    anyone thanked).
11. D11 target journal/article type; quartile, scope, page limit, APC/fees
    (with BDT conversion), blind-review mode, AI-disclosure placement —
    all re-verified in the submission week.

**Non-blocking but decide explicitly:**

12. D12 preprint posting and its citation in the manuscript/cover letter.
13. Suggested/opposed reviewers for the cover letter.
14. Whether secondary studies (reconstruction/caption, CIFAKE-type pilot)
    go to supplement S10 or are dropped.
15. Long-term artefact custodian (who answers reproducibility queries in
    five years).

**Explicit non-goals / honesty constraints:** no acceptance guarantee; no
detector-score claims; no pooling Track D with Phase 6; no certification
language unless §8's upper-limit verdict passes under the pre-declared
rule; no invented affiliations, ORCIDs, funding, or ethics approvals.

---

## 12. Sources

- Q1 journal-writing research (input): `../q1-journal-writing-research.md`
- Companion revision plan (numbers, licensing flags): `q1-revision-plan.md`
- IEEE AI-generated content disclosure guidance:
  https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/
- Elsevier highlights/graphical-abstract format (3–5 bullets, ≤85 characters;
  graphical abstract ≥531 × 1328 px, readable at 5 × 13 cm) — verify in the
  target journal's Guide for Authors, e.g.
  https://www.sciencedirect.com/journal/international-communications-in-heat-and-mass-transfer/publish/guide-for-authors
- IEEEtran journal formatting conventions (two-column, caption placement,
  author `\thanks` footnotes): journal template via IEEE Template Selector;
  verify against the target journal's author kit at submission.
- Sample-size computations: exact Clopper–Pearson/binomial calculations and
  paired-difference normal approximation as derived in §8 (re-run from the
  reproducibility package before freezing the protocol).
