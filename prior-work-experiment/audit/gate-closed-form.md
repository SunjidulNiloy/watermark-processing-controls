# Gate ψγ closed form — audit

Date: 2026-12-13. Scope: repository
`~/workspace/research-paper/watermark-processing-controls` and the paper files
under `~/workspace/goals/research-paper-iterative-revision-to-9-9/files/`.

## Verdict

**The closed form of ψγ is absent.** No file searched — code, evidence, docs,
manuscript, or any draft version — states a functional form for ψγ, and no
code implements a δ/γ dead-zone gate. The draft defines ψγ only by properties,
and its own author query already says so. The two gate implementations that do
exist in the repository (a hard 13/16 gate and a learned logistic gate) are
different rules, and neither reproduces the draft's gate numbers (table below).
No form has been invented here; hypothetical forms are named only to show
non-identifiability, and are labelled as such.

## What the draft states

Latest methodology text `paper-methodology/meth-v11.txt`, §3.4 (same wording
in meth-v6…v10 and `uploaded-full.txt`):

- `w(a) = 0` for `|a − 1/2| ≤ δ`;
  `w(a) = ψγ(|a − 1/2| − δ)` for `|a − 1/2| > δ`  — eq. (4)
- "ψγ is a smooth, monotonically increasing transition. ψγ(0) = 0, and
  ψγ(u) → 1 as u → ∞. γ controls how fast the gate approaches one."
- `zg = (1 − w(a))·p + w(a)·F` — eq. (5);
  positive-only variant `zg+ = p + w(a)·(F − p)+` — eq. (6).
- Selection: δ ∈ {.05, .075, .10, .12}, γ ∈ {1, 2, 4, 8}, chosen on validation
  by best average AUC on full validation + seen-crop set; ties by
  full-validation AUC, then larger γ, then larger δ.
  Picks: ResNet (δ, γ) = (.05, 1); CLIP (.10, 2).
- Comparison rules named in the draft: hard gate (fusion if a ≥ 13/16, else
  passive) and entropy weight `w = 1 − H₂(a)`.
- Inline author query in meth-v8…v11: "the closed form of ψγ is stated nowhere
  in the draft, and the repository snapshot holds no δ/γ gate implementation —
  only a hard 13/16 gate and a learned logistic gate. Please supply the form
  and the script that produced the gate numbers."
  `reviewer-fix-plan.md` (Group B, Q2) and
  `methodology-q1-revision-note.md` record the same open item.

Internal inconsistency worth fixing regardless: since a ∈ [0, 1],
u = |a − 1/2| − δ ≤ 0.5 − δ, so w(a) = 1 is never attained at any finite a
under the stated limit ψγ(u) → 1 as u → ∞. Prose/figure claims that the gate
"rises to one" / "a near 0 or 1 → w = 1" do not follow from eq. (4) as written.

## Exactly what was searched

Repository (381 text documents: 182 JSON, 104 Python, 49 CSV, 34 Markdown,
5 txt, 3 YAML, 2 TeX, 1 TOML, 1 BibTeX; `.git` excluded, then checked
separately). Patterns: `ψ`, `γ`, `\psi`, `\gamma`, word-boundary `psi`/`gamma`,
the δ grid `{.05, .075, …}`, `dead zone`, `closed form`,
`reliability-gat*`, and candidate transition shapes
(`1 − exp(…)`, `tanh`, sigmoid/expit of an agreement/delta/gamma argument,
`np.clip(…agreement…)`, powers of γ).

Repository results:

- ψ, γ (symbol or TeX), δ/γ grid, "dead zone", "closed form": **0 hits**.
- Word "gamma": 4 hits, all in `scripts/phase6_attacks.py` (lines 205–213) —
  a CompressAI entropy-model scale parameter, unrelated to the gate.
- "reliability-gat*": 2 hits — `docs/method_extension.md` and
  `scripts/experimental_reliability.py` (the learned logistic gate below).
- Candidate-shape hits were all unrelated on inspection: `tanh` in
  `scripts/phase6_features.py:293` (signed-margin feature), `exp` in
  `tests/test_evaluation.py:119` (test sigmoid), `logaddexp` mixture-odds
  arithmetic in `scripts/phase6_fusion.py:420–421`, and the `bit_ramp` clip
  in `scripts/phase6_fusion.py:352` (candidate 3 below).
- Git history: the repository has a single commit
  (`914b031 Update anonymous research code snapshot`); `git grep` over all
  revisions finds no ψ/γ/dead-zone content. There is no earlier revision in
  this snapshot to recover a deleted implementation from.
- `outputs/` does not exist in the snapshot: the per-image validation/test
  prediction CSVs and fitted NPZ files that the scripts read/write
  (e.g. `outputs/conference_clean/test_predictions.csv`,
  `outputs/extension/reliability/`) are absent. Only aggregate evidence JSON
  is present. This is why hypothetical ψγ forms cannot be re-run against the
  draft numbers from this snapshot (see below).

Paper files (1,369 documents under `files/`, excluding `.venv`: txt, md, py,
json, yaml, plus 39 docx read via extracted `word/document.xml` text).
Same patterns:

- ψ: 212 lines / 174 files; γ: 383 lines / 197 files; δ/γ grid: 125 lines /
  115 files; "dead zone": 299 lines / 157 files; "closed form": 31 lines /
  24 files. These are the repeated draft versions, humanizer chunks and
  revision notes. Every ψ occurrence is either eq. (4), the properties
  sentence, or a note/query stating the form is missing
  (`reviewer-fix-plan.md`, `methodology-reviewer-fixes-note.md`,
  `methodology-q1-revision-note.md`, meth-v8…v11 author query).
- Candidate transition shapes (`1 − exp(`, `tanh`, sigmoid of
  agreement/delta/gamma, clip-ramp on agreement, γ powers): **0 hits** in the
  paper files. No draft version, note, or build script
  (`build-condensed.py`, `make_figure1_detailed.py`, etc.) contains a formula
  for ψγ.

## Gate implementations that do exist (candidates — none is ψγ)

### 1. Hard 13/16 gate (repository's "gated" system)

`scripts/hard_gate_analysis.py:18–23`, repeated in
`phase3_analyze_controls.py`, `phase4_domain_generalization.py:120`,
`evaluate_frozen_extension.py:60–64`, `check_phase5_submission.py:106`:

```
gated = fusion probability  if active_score ≥ 13/16 (= 0.8125)
        passive probability otherwise
```

Protocol frozen in `evidence/extension/hard_gate/protocol.json`
(threshold 0.8125, 13 of 16 bits). No δ, no γ, no smooth transition, and it is
one-sided (only high agreement), whereas eq. (4) is symmetric in |a − 1/2|.
The draft itself lists this as a separate comparison rule, so it cannot be
ψγ.

### 2. Learned logistic reliability mixture

`scripts/experimental_reliability.py` (`ReliabilityMixture`, lines 83–175),
documented in `docs/method_extension.md`; refitted as a Phase 6 comparator in
`scripts/phase6_fusion.py:312–337` (`fit_reliability`). Exact form:

```
r = 2·(a − 0.5)
u = min(|l| / s, 3),   s = max(90th percentile of |l| on fitting partition, 1)
q = sigmoid(θ0 + θ1·r + θ2·u + θ3·r·u)
M = (1 − q)·P + q·F
```

where l is the passive logit, P = sigmoid(α0 + α1·l) is a calibrated passive
expert and F = sigmoid(β0 + β1·p + β2·a) a refitted static-fusion expert;
experts are fitted first and held fixed; θ minimises class-balanced log loss
plus ridge penalty (λ/2)·‖θ[1:]‖². Parameters: seed 20261008, 5 source-grouped
folds, ridge candidates {0.001, 0.01, 0.1, 1.0}; selected ridge 0.001 for both
backbones and all gate variants (`evidence/extension/reliability/selection.json`,
`protocol.json`). Fitted θ values themselves are not in the snapshot (they were
saved to NPZ under the absent `outputs/`); Phase 6 refit parameters are in
`evidence/phase6/fusion/models.json` / `fusion_v2/models.json` under
`old_reliability_mixture`, but on Phase 6 data.

This is not ψγ: q depends on passive certainty u as well as agreement, has no
dead zone (q > 0 inside |a − 1/2| ≤ δ), is not symmetric in a, and its
parameters are learned θ, not a (δ, γ) grid pick. `docs/method_extension.md`
also reports it as a negative result: it fails the 0.005 reduced-recovery
preservation criterion for both backbones.

### 3. Phase 6 ramp / confidence rules (not interpolation gates)

`scripts/phase6_fusion.py:350–352, 402–421`:

```
bit_ramp(a) = clip((a − 12/16) / (1 − 12/16), 0, 1)  if a ≥ 13/16, else 0
simple_confidence:  z + max_q [ 2·max(2a − 1, 0) · stability ]
capped:             z + b · bit_ramp
hard_gate:          static fusion if a ≥ 13/16 else passive logit
```

These act on logits in the Phase 6 multi-query setting, are one-sided, and
have no δ/γ. The draft's entropy comparison `w = 1 − H₂(a)` likewise has no
repository implementation (no binary-entropy gate code found; "entropy" hits
are CompressAI entropy models and a Phase 6 feature note).

## Do the draft numbers reproduce?

Draft gate claims (meth-v11 §4.1), gain of reliability gating over static
fusion: full test AUC +0.0022 [−0.0035, 0.0066] ResNet, +0.0001
[−0.0045, 0.0029] CLIP; reduced-recovery AUC +0.0387 [0.0328, 0.0450] ResNet,
+0.0317 [0.0237, 0.0403] CLIP; TPR5 ResNet 0.8204 → 0.8385, CLIP
0.9923 → 0.9820.

Aggregate evidence for the two repository gates, same static-fusion baseline
(`evidence/extension/hard_gate/results.json`,
`evidence/extension/reliability/results.json`):

| Quantity | Draft (ψγ) | Hard 13/16 gate | Learned logistic mixture |
|---|---|---|---|
| ResNet full AUC gain vs static | +0.0022 | −0.0002 (0.9644 vs 0.9646) | +0.0049 [0.0040, 0.0057] |
| CLIP full AUC gain vs static | +0.0001 | −0.0002 (0.9938 vs 0.9940) | +0.0017 [0.0012, 0.0022] |
| ResNet reduced-recovery AUC gain | +0.0387 | +0.0407 (0.9225 vs 0.8818) | +0.0207 [0.0180, 0.0233] |
| CLIP reduced-recovery AUC gain | +0.0317 | +0.0316 (0.9883 vs 0.9567) | +0.0157 [0.0117, 0.0202] |
| ResNet full TPR5 (static → gated) | 0.8204 → 0.8385 | not in hard-gate evidence | 0.8204 → 0.8339 |
| CLIP full TPR5 (static → gated) | 0.9923 → 0.9820 | not in hard-gate evidence | 0.9923 → 0.9854 |

Neither repository gate reproduces the draft numbers. The static-fusion
anchors match exactly (TPR5 0.8204 / 0.9923; static AUCs 0.9646 / 0.9940 full,
0.8818 / 0.9567 reduced), so the draft numbers come from the same test set and
baseline — but from a third, unrecorded gating rule. The CLIP
reduced-recovery hard-gate gain (+0.0316) is close to the draft's +0.0317,
but the full-test gains, ResNet reduced gain, and TPR5 values all disagree,
so the hard gate is not the source. The learned mixture disagrees everywhere
and its intervals exclude the draft point values on the full test.

Hypothetical ψγ forms cannot be tested against these numbers from this
snapshot, because the per-image validation/test predictions needed to apply
any w(a) are absent (`outputs/` missing; only aggregates survive). The
properties in eq. (4) do not identify a form: for example — as illustrations
of non-identifiability only, **not** as candidates found anywhere —
1 − exp(−γu), tanh(γu), and u/(u + 1/γ) all satisfy ψγ(0) = 0, monotonicity
and the limit, yet give materially different weights at the picked
(δ, γ) = (.05, 1) / (.10, 2) over the 17 attainable agreement values.
Picking any of them would be fabrication.

## What is needed to close this

From the authors (the standing author query): (1) the closed form of ψγ as
actually run, or the fitted w values at the 17 agreement levels if it was a
lookup; (2) the script that produced the §4.1 gate numbers and the (δ, γ)
grid search; (3) the per-image validation/test predictions, or a rerun.
Until then, eq. (4) is not reproducible, the (δ, γ) picks cannot be verified,
and the §4.1 gate gains/TPR5 values cannot be attributed to any implementation
in the repository. The honest alternatives are to supply the missing form and
code, or to replace the ψγ branch in the paper with one of the two recorded
gates and its actual numbers above.
