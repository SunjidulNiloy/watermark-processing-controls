# Repo / evidence audit — prior-work experiment

Date of audit: 2026-12-13 (read-only; no repo code was executed, imported, or tested).

- Repo audited: `~/workspace/research-paper/watermark-processing-controls`
- Paper audited: `~/workspace/goals/research-paper-iterative-revision-to-9-9/files/paper-methodology/full-paper.docx`
  ("Reliability-Gated Watermark Fusion and Matched Real Edits for AI Image Detection")
- Repo manuscript (separate from the .docx): `manuscript/main.tex`
  ("Testing Paired Detector and Watermark Fusion under Generator Shift", anonymous)

**Headline finding.** The repo is an anonymised *release snapshot* containing
implementation code plus **selected aggregate evidence only**. It contains no
images, no per-image scores, no embeddings/features, and no pretrained
checkpoints. Exactly one published prior detector was actually run
(UniversalFakeDetect), two watermark systems were actually run (TrustMark Q
and a home-grown DWT–DCT mark), and WAVES-style attacks were run in adapted
form. Every other prior method named in the .docx related-work section is
citation-only in this repo. The .docx headline numbers (500-source
confirmation, marked recall 0.905 vs 0.807, unmarked 0.1775) **do not appear
in any repo evidence file** and do not match the Phase 6 numbers; the two
must not be mixed (Section 6).

---

## 1. What physically exists in the repo

426 files, ~36 MB total (including `.git`, ~9.6 MB). By type: 182 JSON,
104 Python, 49 CSV, 34 Markdown, 11 PNG, 4 PDF, 3 YAML, 2 TeX, 1 BIB.

| Path | Files | Contents |
|---|---|---|
| `src/aiwstudy/` | 12 `.py` | Watermark, transforms/attacks, frozen probes, fusion, decision, evaluation, pipeline, CLI |
| `scripts/` | 80 `.py` | Phase 3–6 drivers, baselines, reporting, submission checks (Section 5) |
| `tests/` | 12 `.py` | Synthetic-fixture checks; no image/data fixtures exported (`README.md`) |
| `docs/` | 34 `.md` + 1 `.bib` | Protocols and result notes per phase (`docs/phase6_*.md`, `docs/prior_work_gap.md`, …) |
| `evidence/` | 221 files | **Aggregate** JSON/CSV only: `conference_clean/` (3), `extension/` (18), `extension_controls/` (1), `phase3/` (23), `phase4/` (38), `phase5/` (61), `phase6/` (77) |
| `manuscript/` | 21 | `main.tex`, `conference_template.tex`, bibliography text, figure assets (PNG/PDF) |
| `reproduction_index/` | 5 CSV | Public source IDs, splits, hashes, licences — **no pixels, no scores** (Section 4) |
| `decision_parameters/passive_heads.json` | 1 | The two study-owned linear probe heads (ResNet/CLIP coefficients, base64 NPZ). Explicitly: `"pretrained_network_weights_included": false` |
| `configs/` | 3 YAML | `study.yaml`, `demo.yaml`, `extension_encoding.yaml` (portable relative paths) |
| `requirements/` | 4 txt | Recorded CPU-refit / figure / GPU / verification environments |
| `release_manifest.json`, `README.md` | 2 | Released-file checksums; scope statement |

**Absent (verified by directory listing):** there is no `data/`, no
`outputs/`, no `.tools/` (checkpoints), no image dataset, no
`features.csv`, no `predictions.csv`, no embeddings file anywhere in the
tree. `README.md` states this explicitly: "Dataset images, private
acquisition manifests, pretrained network checkpoints, embeddings, downloaded
third-party code, and private source metadata are absent… The package does
not by itself reproduce the paper's exact dataset or numbers… No independent
end-to-end reproduction of this portable snapshot is claimed."
`docs/phase6_reproducibility.md`: "No pixels, prompts, per-image scores,
features, private manifests, pretrained [weights]…" in the release.
`docs/release_export.md`: "manifests, per-image predictions, decoder outputs,
feature vectors, [and] third-party code are excluded."

---

## 2. Prior methods: actually run vs citation-only

### 2.1 Actually run (code + aggregate evidence in repo)

| Method | Role | Evidence / script |
|---|---|---|
| **UniversalFakeDetect** (Ojha et al., released CLIP ViT-L/14 backbone + released linear head, official CenterCrop224, logit-0 polarity kept, no refit) | Only published passive detector run. Three separate scopes — do not merge (Section 3) | `scripts/evaluate_published_baseline.py`, `scripts/native_baseline.py`, `scripts/phase6_native_baseline.py`; `evidence/extension/published_baseline/`, `evidence/phase3/native_baseline/`, `evidence/phase6/native_baseline/metrics.json`; `docs/native_baseline.md`, `docs/phase6_native_baseline.md` |
| **TrustMark Q** (official release 0.9.2, BCH5, 61-bit expected message; Phase 5/6 use residual rescaling to 40 dB PSNR — an adaptation, not untouched default) | Primary learned watermark | `scripts/benchmark_watermarks.py`, `scripts/phase3_watermarks.py`, `scripts/phase5_fair_watermarks.py`, `scripts/phase6_features.py`; `evidence/phase3/watermarks/`, `evidence/phase5/fair_watermarks/`, `evidence/phase6/` |
| **DWT–DCT classical mark** (Al-Haj family; study's own implementation, 16-bit payload, ≥13/16 agreement; strength 12) | Contrasting classical watermark | `src/aiwstudy/watermark.py`; same evidence folders as above; `docs/watermark_comparison.md` |
| **Frozen ResNet-18 and CLIP ViT-B/32 probes** (study-fitted logistic heads on 512-d frozen features; *not* a published detector) | Passive detector the fusion sits on | `decision_parameters/passive_heads.json`; `src/aiwstudy/models.py`, `src/aiwstudy/decision.py` |
| **WAVES attacks, adapted** — AdvEmbB-RN18 PGD (ε = 2/4/6/8 /255, 200 steps), Regen-VAE = bmshj2018-factorized q3 (CompressAI), SD1.5 DDIM regeneration (Realistic Vision V5.1, strengths .05/.1/.2) | Secondary attack diagnostics. Docs state these are adaptations, **not** exact WAVES Regen-Diff, not Zhao, not UnMarker | `scripts/phase6_attacks.py`, `scripts/phase6_attack_reporting.py`; `evidence/phase6/attack_analysis/`; `docs/phase6_attacks.md` |
| **VAE-only + DDIM reconstruction** (Realistic Vision V5.1 SD1.5-family VAE/denoiser, DDIM 20 steps, strengths 0.25/0.50) | Extension / regeneration study | `scripts/run_diffusion_extension.py`, `scripts/phase3_regeneration.py`; `evidence/extension/diffusion/`, `evidence/phase3/regeneration/` |
| **Internal fusion comparators** (all study-built, same frozen scores): probe alone, static logistic fusion, hard 13/16 gate, fixed + tuned confidence weighting, smooth reliability mixture (refit), capped positive evidence (refit), full-feature unconstrained logistic, complete-message union, paired bounded correction (proposed), plus ablations (no null penalty / no pair term / no stability / no full-message-ECC) | The actual Phase 6 comparison set | `scripts/phase6_fusion.py`, `scripts/phase6_additional_baselines.py`, `scripts/experimental_reliability.py`, `scripts/positive_evidence_fusion.py`; `evidence/phase6/fusion_v2/`, `evidence/phase6/additional_baselines/`, `evidence/phase6/presentation/primary_comparison.csv`; `docs/phase6_method.md`, `docs/phase6_additional_baselines.md` |
| **GenImage** (BigGAN / ADM / VQDM image collections) | Data source only — the GenImage benchmark protocol itself was not run | `scripts/phase6_prepare_sources.py`; `docs/phase6_data.md`; `reproduction_index/phase6/public_source_index.csv` (1,800 rows) |
| **CIFAKE / CIFAR** | Historical pilot only, explicitly excluded from manuscript measurements | `scripts/prepare_cifake.py`; `docs/reproducibility.md` ("CIFAKE/CIFAR pilots and demonstration outputs are excluded"), `docs/prior_work_gap.md` |

### 2.2 Citation-only — no code, no scores, no evidence in this repo

Named in the .docx related work (Section II) and/or `docs/phase6_gap.md`, but
a repo-wide search finds no implementation, driver, or result file for any
of: **HiDDeN, StegaStamp, Tree-Ring, DIRE, Wang et al. CNN-fingerprint
detector, Guillaro et al. bias-free training, DeepFakeBuster, AdvMark,
ConMark, SelectiveNet / Geifman–El-Yaniv selective classification,
Watermark Anything, ImageDetectBench (as a runnable system), WAVES watermark
methods (as embedders), Zhao et al. regeneration, UnMarker, SDEdit (as a
named attack), NIST overview, conformal / Learn-then-Test / Neyman–Pearson
(as implemented procedures beyond the study's own order-statistic cut).**
`docs/phase6_gap.md` is a literature-gap review of ImageDetectBench, AdvMark/
ConMark, DeepFakeBuster, SelectiveNet and Watermark Anything — it reports no
new runs of them. `docs/prior_work_gap.md` likewise warns: "Avoid saying all
prior detectors omit transformed real controls without reviewing their exact
protocols" and "not an exact implementation of Zhao's or UnMarker's
published attack."

### 2.3 Two specific unsupported claims in the .docx

1. **Stable Signature diagnostic.** .docx §3.3: "A separate Stable Signature
   check [17], scored by simple bit agreement and exact-message recovery, is
   a diagnostic only… its numbers are not reported here." Repo search:
   "Stable Signature" occurs only as a citation in
   `manuscript/conference_template.tex` and `scripts/prepare_phase5_template.py`
   (template text). **No script, no evidence file, no scores.** As far as
   this repo shows, it was not run.
2. **B-Free.** No occurrence of "B-Free"/"bfree" anywhere in
   `docs/ evidence/ scripts/ src/ manuscript/`. If a B-Free comparison is
   planned for the prior-work experiment, it starts from zero in this repo.

---

## 3. Sample sizes by scope (keep these separate)

Independent unit is the **source image**; views/payloads/queries are dependent
copies and do not add sample size (stated throughout `docs/phase6_*.md`).

| Scope | Sources | Composition / rows |
|---|---|---|
| Original conference study (.docx Table II) | 5,823 retained of 6,000 (177 near-duplicates removed) | Train 3,415 / validation 728 / test 1,680 (test: 284 COCO, 300 SD, 134 DALL·E 3, 962 Midjourney). 13 rows/source train+val, 16 rows/source test = 26,880 test rows |
| Phase 3 watermark comparison | 204 AI + 204 COCO | 68 each SD / DALL·E 3 / Midjourney; 21,216 transformed covers, 42,432 decoder rows, 13 conditions (`docs/watermark_comparison.md`) |
| Extension published baseline (UFD, common 256/JPEG95 inputs) | protocol `input_rows: 3312` | `evidence/extension/published_baseline/{protocol,metrics}.json` |
| Phase 3 native baseline (UFD, native resolution) | 192 | 96 DALL·E archive + 48 COCO + 48 Open Images; native AUC 0.6593 vs 0.4423 archived 256/JPEG95 (`docs/native_baseline.md`) |
| Phase 5 fair watermarks | 1,004 distinct | 400 calibration photos + 400 test photos (200 COCO + 200 Open Images each) + 204 AI; 2,228 covers, 8,912 images (`docs/phase5_fair_watermarks.md`) |
| Phase 6 development (fusion fitting) | 936 | 68 SD + 68 DALL·E + 400 COCO + 400 Open Images; 50% fit / 25% tune / 25% constraint (`docs/phase6_method.md`) |
| Phase 6 calibration | 800 photographs | 400 COCO + 400 Open Images, disjoint from test (`docs/phase6_data.md`) |
| **Phase 6 final test** | **1,000** | 200 COCO + 200 Open Images + 200 BigGAN + 200 ADM + 200 VQDM (GenImage); 11,200 received images in primary TrustMark/ResNet comparison (4 views × unmarked + 3 payloads); 2,000 paired source-bootstrap draws |
| Phase 6 UFD baseline | same 1,000 test + 800 calibration | Identity view only, native + common inputs (`evidence/phase6/native_baseline/metrics.json`) |
| Phase 6 attacks (secondary) | 20 sources/collection subset + 100 calibration photos (per `manuscript/main.tex`) | `evidence/phase6/attack_analysis/results.json`, `evidence/phase6/presentation/attack_*.csv` |
| Caption-paired study | 200 pairs / 400 unmarked sources (README figure provenance); .docx §V says 136 pairs for the VAE-residual variant | `reproduction_index/public_pair_index.csv` (200 COCO annotation IDs + seeds, no caption text) |
| Reconstruction study (.docx §V) | 204 AI sources | 408 covers (DWT–DCT + TrustMark), 1,224 reconstructed outputs |

Reproduction indexes (IDs/hashes only): `reproduction_index/public_source_index.csv`
(7,592 data rows), `original_split_assignments.csv` (6,000),
`five_seed_split_assignments.csv` (34,115), `public_pair_index.csv` (200),
`phase6/public_source_index.csv` (1,800 = 800 calibration + 1,000 test).

---

## 4. Per-image scores: not available for reanalysis

**No per-image / per-cover / per-source score file exists in this repo.**
What exists is aggregate: per-system/per-condition/per-family rates with
bootstrap CIs (`evidence/phase6/presentation/*.csv`, 20 CSVs;
`primary_comparison.csv` has 10 system rows), aggregate JSON result trees
(e.g. `evidence/phase6/fusion_v2/evaluations/fresh_test/results.json`,
1.9 MB; `evidence/phase6/attack_analysis/results.json`, 3.1 MB), per-seed
aggregate metrics for Phases 3–5 (`per_seed_metrics.csv` etc.), model
coefficients/cuts (`evidence/phase6/fusion_v2/models.json`,
`thresholds_locked.json`, `evidence/phase6/additional_baselines/cuts_locked.json`),
and source indexes with hashes/licences but no scores.

The scripts expect the missing layer under `outputs/…` / `data/…`, e.g.
`scripts/phase6_fusion.py … fit --features outputs/phase6/development/features.csv`,
`… calibrate --features outputs/phase6/calibration/features.csv`,
`… evaluate --features outputs/phase6/test/features.csv`
(`docs/phase6_method.md`, `docs/phase6_reproducibility.md`). Those feature
CSVs, the per-cover prediction files the evaluator writes, decoder outputs,
and embeddings are exactly what the release excludes.

Consequences for a prior-work experiment:
- **Possible from repo alone:** quote/re-tabulate stored aggregates; use
  stored paired comparisons (`evidence/phase6/presentation/paired_primary_comparisons.csv`);
  refit nothing; verify hashes/manifests; re-derive rates that are pure
  functions of stored aggregate counts.
- **Not possible from repo alone:** any new threshold, ROC, subgroup,
  paired test, calibration, or fusion variant; scoring any new prior method
  on the same images; joining a new method's scores to existing systems
  source-by-source. All of those need the excluded `outputs/` feature/
  prediction caches (or a full re-acquisition + re-extraction, Section 7).

---

## 5. Scripts relevant to a prior-work experiment

Present (80 in `scripts/`, 12 in `src/aiwstudy/`). Most relevant:
`evaluate_published_baseline.py`, `native_baseline.py`,
`phase6_native_baseline.py` (UFD); `benchmark_watermarks.py`,
`phase3_watermarks.py`, `phase4_watermark_reporting.py`,
`phase5_fair_watermarks.py` (TrustMark/DWT–DCT);
`phase6_features.py`, `phase6_fusion.py`, `phase6_additional_baselines.py`,
`phase6_reporting.py`, `phase6_prepare_sources.py` (Phase 6 pipeline);
`experimental_reliability.py`, `positive_evidence_fusion.py` (earlier fusion
candidates); `phase6_attacks.py`, `run_diffusion_extension.py`,
`phase3_regeneration.py` (attacks/reconstruction);
`materialize_passive_heads.py` (probe heads); `check_phase6_submission.py`,
`paper_numbers.py`, `presentation_statistics.py` (verification/reporting).

Caveat: these are release-snapshot copies with portable paths
(`README.md`: "Archived original script/config hashes describe the research
run before these portable edits"). They reference inputs, checkpoints
(`.tools/extension-assets/ViT-L-14.pt`, `univfd_fc_weights.pth`,
`official_clip_model.py` — `docs/phase6_native_baseline.md`) and caches that
are not in the repo, so none of them can run end-to-end from this snapshot
alone. This audit did not execute any of them.

---

## 6. Phase 6 numbers vs .docx draft numbers — do not mix

### 6.1 Phase 6 (repo evidence + `manuscript/main.tex`, mutually consistent)

Primary system TrustMark/ResNet, 1,000 test sources / 11,200 images,
separately calibrated photographic source cuts
(`evidence/phase6/presentation/primary_comparison.csv`):

| System | Marked TPR | Unmarked TPR |
|---|---|---|
| Probe | 0.0210 | 0.0246 |
| Static fusion | 0.1189 | 0.0158 |
| Hard 13/16 gate | 0.0210 | 0.0246 |
| Simple / tuned confidence | 0.0385 | 0.0229 |
| Capped positive (frozen strongest eligible comparator) | 0.0775 | 0.0238 |
| Reliability mixture | 0.0906 | 0.0217 |
| Full-message union (secondary) | 0.7182 | 0.0246 |
| **Paired correction (proposed)** | **0.7440** | **0.0246** |
| Full logistic (ineligible on tuning, stronger on test) | 0.7690 | 0.0242 |

Photographic source FPR (proposed): 0.0375 [0.0200, 0.0575]; COCO 0/200,
Open Images 15/200 = 0.075. Gain over union +0.0258 [0.0096, 0.0417];
full logistic exceeds proposed by 0.0250. UFD unmarked identity:
native AUC 0.9192 / TPR 0.6317, common AUC 0.8915 / TPR 0.555
(`evidence/phase6/native_baseline/metrics.json`); study probes on same
common identity images AUC 0.628 (ResNet) / 0.646 (CLIP) per `main.tex`.

### 6.2 .docx draft (no matching repo evidence found)

Frozen **500-source** confirmation (100/collection: COCO, Open Images,
BigGAN, ADM, VQDM; 3,200 received images; one hash-chosen payload):
rescue marked recall **0.9050** vs full-feature fusion **0.807**
(+0.0983 [0.0842, 0.1125]), vs tuned confidence union +0.0233
[0.0125, 0.0342], unmarked recall **0.1775**, photographic any-view source
FPR 0.0050; independent risk check COCO FPR 0.0200, upper limit 0.0504
(target 0.05 not certified). A repo-wide search for `0.9050`, `0.0983`,
`0.1775` in `docs/ evidence/ manuscript/` returns **no hits**; those figures
exist only in the .docx and its sibling draft text files under
`~/workspace/goals/research-paper-iterative-revision-to-9-9/files/paper-methodology/`.
The 500-source / one-payload / 3,200-image protocol also differs from the
Phase 6 1,000-source / three-payload / 11,200-image protocol, and its
unmarked recall (0.1775) and photographic FPR (0.0050) are incompatible
with Phase 6 (0.0246; source FPR 0.0375). The one number that does trace to
repo evidence is UFD AUC 0.919 — but that is the **Phase 6 native-input,
1,000-source** result (0.9192), not a measurement inside the draft's
500-source confirmation. **Until the 500-source run's own evidence is
produced, its numbers must be treated as unverified by this repo, and never
averaged, pooled, or compared head-to-head with Phase 6 numbers.**

---

## 7. Blockers for a prior-work experiment

1. **No images / no per-image scores / no features** (Section 4). Any new
   prior method (e.g. DIRE, HiDDeN, StegaStamp, Tree-Ring, Stable
   Signature, B-Free, DeepFakeBuster, AdvMark) needs either the excluded
   research-archive `outputs/` + `data/` caches, or licensed re-acquisition
   via `reproduction_index/` + re-running preprocessing/feature extraction.
   README: "Licensed acquisition of the original releases… followed by the
   recorded preprocessing and feature extraction, is additionally needed."
2. **No checkpoints.** UFD ViT-L/14 + head, TrustMark Q, ResNet-18/CLIP
   backbones, Realistic Vision V5.1, CompressAI q3 — all external, pinned
   by hash in protocols; must be re-obtained from primary sources and
   hash-checked. Only the study's two linear heads are in-repo.
3. **Licences.** GenImage CC BY-NC-SA 4.0 + extra terms; per-image COCO/
   Open Images licences (198/600 Phase 6 COCO items are NoDerivatives
   variants — publish IDs/instructions, not edited bytes;
   `docs/phase6_data.md`). No licence is assigned to this snapshot itself.
4. **Environment split.** Recorded CPU-refit and GPU environments differ
   (NumPy/scikit-learn) and must stay separate; Python 3.12; GPU runs were
   on a GTX 1050 Ti (`requirements/`, `README.md`, `docs/phase6_attacks.md`).
5. **Frozen-test discipline.** Phase 6 test sources are already scored;
   `docs/phase6_method.md`: "The test must not be used to repair a failed
   candidate." A new prior-work comparison on those sources is a secondary/
   descriptive analysis, not a fresh confirmatory test, and needs its own
   pre-declared protocol + photographic calibration (800 calibration
   sources) to be comparable at matched operating points.
6. **Draft-evidence gap.** The .docx 500-source numbers (Section 6.2) and
   Stable Signature diagnostic (Section 2.3) have no repo evidence; either
   locate the originating archive or remove/replace those claims before
   building a prior-work table on them.
7. **Known confounds to carry into any comparison:** common128→256/JPEG95
   bottleneck vs native inputs change geometry+resolution+encoding jointly;
   collection/content differences between photographs and GenImage AI;
   pretraining exposure of CLIP/UFD cannot be excluded; TrustMark/DWT–DCT
   Phase 5/6 embeddings are residual-rescaled to 40 dB PSNR (adaptation);
   payloads are public/unkeyed — recovery ≠ authentication
   (`docs/phase6_data.md`, `docs/watermark_comparison.md`, `docs/prior_work_gap.md`).

## 8. Bottom line

Usable today, from this repo alone: the Phase 6 aggregate comparison table
(internal fusion baselines + UFD identity baseline + TrustMark vs DWT–DCT),
Phase 3–5 aggregate watermark/detector results, protocols, source indexes,
and code as a specification. Not usable without the excluded archive or a
re-acquisition run: per-image reanalysis, any new prior method scored on
the same sources, and verification of the .docx draft's 500-source headline
numbers.
