# Submission checklist — remaining gaps (nothing here is done until ticked by authors)

## Author decisions (blocking)
- [ ] Author order re-confirmed (draft order: Shakira Tabassum, Md Sunjidul Islam, H.N. Ashiqur Ruhullah)
- [ ] Affiliations for all authors; corresponding author + contact
- [ ] ORCIDs (do not invent)
- [ ] Co-authors Shakira Tabassum and H.N. Ashiqur Ruhullah see and approve: (a) this rewrite, (b) removal of prior-draft B-Free claims, now superseded by official B-Free inference secondary results (§6.7; inference only, no retraining claim), (c) honest-claim framing and negative results
- [ ] Author contributions, funding, conflicts statements
- [ ] AI-use disclosure per venue policy, honestly inventoried
- [ ] Venue choice (candidates from Q1 research: IEEE TIFS best topical fit/highest bar; Computers & Security; Information Fusion; ESWA — quartile depends on system/category/year, re-check institution requirement; no acceptance guarantee at any venue)

## Evidence gaps (reviewer-risk order)
- [ ] Clean replication lockbox without sanity-gate override, or accept override disclosure risk
- [x] Modern strong-detector arm (official weights) alongside UFD — run3 B-Free official inference, 3 views, secondary on run2 sources (§6.7); six-primary-view B-Free endpoint + bootstrap still open if venue requires
- [ ] Regeneration/removal/adaptive attacks beyond distortion sweep — PARTIAL: VAE regeneration + PGD vs soft agreement done (run3, §6.7); diffusion regeneration cut (budget), dedicated removal, fusion-rule adaptive attack, calibrated fusion under regeneration still open
- [ ] Exact prior-work comparisons or reasoned exclusions: B-Free/Guillaro official inference DONE (run3); DeepFakeBuster (no official code/weights), Wu retraining, Guillaro training, Tree-Ring, Stable Signature generation, ImageDetectBench, full WAVES blocked/cut with reasons in run3 results.json — author sign-off on exclusions still needed
- [ ] Larger photographic cohort if any safety-certification language is desired (currently observed FPR only)
- [ ] Seed/split variance; multiplicity handling; calibration/ECE; runtime profiling; SSIM
- [ ] Failure-case figure with licence-cleared examples; ROC curves from preserved scores if venue expects them

## Artefact / licence
- [ ] Defactify dataset licence confirmed with authors; COCO terms for reals; no image redistribution until cleared
- [ ] Public repo release: code, configs, manifest/split IDs, scores, environment, hashes; archival DOI; insert URL/DOI in paper.md
- [ ] Verify TrustMark/UFD/CLIP licence terms for released artefacts (MIT notes in run artefacts)
- [ ] Confirm raw scores (90 MB CSV / tarball hash) hosting route — not in git

## Manuscript mechanics
- [ ] Venue template formatting (IEEEtran or Elsevier), page/word limits
- [ ] Renumber references sequentially; verify every reference incl. [4]–[6], [32] details; remove publisher-summary-only reliance or verify full text
- [ ] Build Figs. 1–6 from figure-specs.md + figure-data/*.csv; check Fig. 1 labels against final text (old figure not reused)
- [ ] Highlights/graphical abstract per venue; cover letter venue fit + originality statements
- [ ] Proofread numbers against results.json one final time; confirm no deleted-data/draft numbers anywhere (search: 0.905, 0.1775, 0.919, 0.0983, 0.0233 as own results; 0.807 is now legitimate ONLY as run3 B-Free identity marked AUC 0.8071)
- [ ] Supplementary material: full per-view AUC/TPR tables, thresholds, coefficients, sanity gates
