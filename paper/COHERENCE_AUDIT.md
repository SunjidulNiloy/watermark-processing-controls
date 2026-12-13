# Coherence audit — q1-paper vs run2 results (13 Dec 2026)

Scope: `paper.md`, `tables.md`, `highlights.md`, `cover-letter.md` checked against
`prior-work-experiment/results/q1-run2/results.json` and `EVALUATION.md`.

## Verdict: COHERENT — minor fixes applied, no major claim/number mismatch

Title, abstract, contributions, results, discussion, conclusion, highlights and
cover letter all carry the same three-part claim at the same strength:
rescue +1.7 points (real, small, below 5-point margin), gate no advantage,
attacker-marking trade-off dominating; unmarked not helped; photographic FPR
observed above nominal, not certified. No section promises more than the
primary endpoint supports; non-primary views (crop70/lowres32/jpeg10) are
labelled supporting evidence wherever cited.

## Numbers verified against source

- Primary endpoint Table 1 = EVALUATION.md/results.json exactly (rescue
  0.7126/0.8868/0.5047/0.0601/0.7184; static 0.6953; confidence 0.6962;
  gate 0.6962; complete 0.5258; present 0.5104; UFD 0.0881).
- Bootstrap: rescue−static +0.0173 [0.0107, 0.0245]; rescue−confidence
  +0.0164 [0.0088, 0.0252]; gate−static +0.0009 [−0.0022, 0.0044];
  gate−confidence ~0.0000; attacker gate−present +0.1833 [0.1724, 0.1940].
  Abstract/intro/conclusion roundings (+1.7 [1.1, 2.5], +1.6 [0.9, 2.5],
  +0.1 gate) are correct.
- Per-view Table 2 and per-generator Table 3 match EVALUATION.md rates and
  TrustMark recovery (exact/a_soft) at stated precision.
- Cohort/splits (4,000; 2,400+320×5; fit 604/411, tune 370/237,
  calibrate 614/422, test 812/530; 104,000 rows), PSNR 44.68/44.79 dB,
  tuned δ=0.0/γ=0.5, B=2.0, B=32.0, p0=0.4653, tune TPRs — all match.
- Derived claims checked: exact-vs-rescue gap ≈19 points (0.713−0.526);
  soft-vs-exact ≈17 points (0.695−0.526); photo FPR range 0.058–0.067;
  attacker range 50–72% (0.498–0.718); attacker a_soft 0.638–0.669 mild views.

## Deleted-data numbers

None present as own results. Search for 0.905/0.807/0.1775/0.0983/0.0233:
absent. The single "0.919" is complete-union jpeg50 marked recall in
Table 2 — a run2 value, coincidentally equal to the deleted draft AUC;
context makes this unambiguous.

## Method consistency

Definitions in §4 (Platt per view, static, confidence, complete, present,
gate, centred rescue; fit/tune/calibrate/test roles; attacker arm never
fitted) match EVALUATION.md and results.json parameters. Limitations (§7.3)
cover override, attacker marking, unmarked weakness, photo-FPR
non-certification, weak detector, single watermark/geometry, attack
coverage, prior-work exactness, statistics, licence.

## Minor fixes applied directly

1. Abstract unmarked AUC: "≈0.54 for all rules; 0.505 for rescue" →
   "0.505–0.542 across rules; 0.505 for rescue" (rescue was outside the
   stated approximation).
2. §5.3 sanity-gate count: list previously implied eight items for seven
   gates; now counts gate/rescue pairs explicitly and labels batched-decode
   validation a separate pre-scoring check. "Five passed" → "Five of the
   seven gates passed."
3. §5.1 citation: [8] is the MS-COCO paper, not Defactify; text now cites
   [8] for real images only and flags the missing dataset citation.
4. Reference [23] (latent diffusion) was defined but uncited; now cited at
   first Stable Diffusion mention in §5.1.

## Major issues (not fixed here; submission blockers already in checklist)

- Defactify dataset has no proper reference entry — add verified citation
  (authors/title/venue or dataset DOI) at formatting; do not invent.
- Reference numbering is non-sequential by design (traceability note present);
  renumber and verify [4]–[6], [32] publication details before submission.
- Author order/affiliations/ORCIDs, co-author approval incl. B-Free removal,
  venue, licence, AI-use disclosure: unresolved, correctly flagged in text.
- Evidence gaps (clean replication without override, modern detector,
  regeneration/adaptive attacks, exact prior-work comparisons) remain;
  manuscript states them rather than implying coverage.
