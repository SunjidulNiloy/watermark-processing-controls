# Official availability and CPU-feasibility audit — missing prior-work comparisons

Date checked: 2026-12-13. Scope: official code / data / model availability only;
no downloads, accounts, purchases, or gated/ToS-restricted access were used.
Machine assumed (and locally confirmed at audit time): CPU-only, 4 cores,
~7.8 GiB RAM total (much less free under load), Python 3.12, **no torch
installed**. Any PyTorch route therefore first needs a CPU torch install
(large, roughly hundreds of MB to >1 GB depending on wheel/index — estimate,
not verified here) plus repo-specific pinned old versions that may not have
Python 3.12 wheels. That version friction is a recurring blocker below.

Verdict scale follows `../PROTOCOL.md`: exact reproduction; official model
inference; faithful reimplementation; analogue baseline; infeasible/blocked.
A method is **not** "reproduced" unless official code/model and a comparable
evaluation were actually run.

## Summary table

| Item | Official code? | Official weights/data? | Licence | Exact on this CPU? | Best feasible category |
|---|---|---|---|---|---|
| DeepFakeBuster | None found | No weights; Kaggle data only (account) | Paper open access; data licence unclear | No | Analogue ensemble only; exact = blocked |
| Wu AdvMark ("Are watermarks bugs…") | Reference-only snippets + supplement | Drive: finetuned Xception, dataset, detectors | "Strictly non-commercial academic"; no licence file | No (retraining) | Analogue / partial official-model test if Drive accessible without account |
| Wu conditional watermarking (2025/26) | None found | None found; paper paywalled (Elsevier) | — | No | Blocked; cite only |
| Guillaro et al. B-Free (matched real/fake) | Yes, official PyTorch | Yes: weights zip + 360k training set + viral/new-gen sets | GRIP-UNINA informational/nonprofit only | Inference yes (small N); retraining no | **Official model inference** (most feasible item) |
| Tree-Ring | Yes, official | No watermark weights needed; needs SD / ImageNet diffusion + CLIP | MIT | No (generation + DDIM inversion per image) | Analogue Fourier-key statistic only |
| Stable Signature | Yes, official (Meta) | Yes: extractor + watermarked SD2 decoder weights | CC-BY-NC (majority); `src/ldm`,`src/taming` MIT | Extractor-only yes; generation/finetune no | Official extractor inference on existing images; generation blocked |
| ImageDetectBench | Nominal repo, 1-line README, submodules | No data in repo; 4×22k images not downloadable from repo | None stated | No | Blocked as benchmark; analogue subset only |
| WAVES full attack suite | Yes, official | ONNX decoders in repo; data/models external | README says MIT; no licence file detected by GitHub | Distortions yes; regen/adversarial no | Partial: distortion subset exact-ish; full suite blocked |

---

## 1. DeepFakeBuster

- Paper: Patil et al., "Deepfakebuster: a confidence-calibrated adaptive
  ensemble framework for robust Deepfake image detection", *Scientific
  Reports* 16:24332 (2026), DOI https://doi.org/10.1038/s41598-026-61247-6
  - https://www.nature.com/articles/s41598-026-61247-6.pdf
  - https://pubmed.ncbi.nlm.nih.gov/42562833
- Official code/model: **none found** in the paper's data-availability
  statement or web search. Implementation is described only as Python 3.10 +
  TensorFlow 2.x/Keras + OpenCV/Pillow/scikit-learn, with standalone/web UI
  mentioned but no repository, weights, or checkpoint link.
- Data: Kaggle "deepfake and real images" (Manjil Karki),
  https://www.kaggle.com/datasets/manjilkarki/DeepFake-and-real-images/code
  (paper prints a truncated variant of this URL). ~190k 256×256 face images,
  roughly 1.8–2 GB (secondary sources; Kaggle download normally requires an
  account/API token — excluded by task constraints). Source is a Zenodo
  record; per-image licence/provenance is not cleanly stated on the Kaggle
  page. Paper reports 192,000 images and 97.8% accuracy.
- CPU feasibility: even with data, exact reproduction is impossible without
  the constituent models, fusion/calibration weights, splits, and seeds.
  Training a heterogeneous ensemble on ~192k images in TensorFlow on
  4 CPU cores / ~8 GB is infeasible in reasonable time; inference of a
  re-built small ensemble would be feasible but is not DeepFakeBuster.
- Verdict: **exact = infeasible/blocked (no official artefact)**. Only an
  explicitly-labelled *analogue*: confidence-calibrated adaptive fusion of
  whatever small detectors/probes already exist in this project, evaluated
  at matched operating points. Do not report analogue numbers as
  DeepFakeBuster results; cite the paper's 97.8% only as their in-domain
  face-image result, not comparable to watermarked-AI-image detection.

## 2. Wu et al. — watermark retraining / conditional watermarking

### 2a. "Are Watermarks Bugs for Deepfake Detectors?" (AdvMark, IJCAI 2024)

- Paper: Wu, Liao, Ou, Liu, Qin, DOI https://doi.org/10.24963/ijcai.2024/673 ;
  arXiv https://arxiv.org/pdf/2404.17867 ; proceedings
  https://ijcai.org/proceedings/2024/673
- Official repo: https://github.com/sh1newu/AdvMark — but README is explicit:
  "we regrettably did not save all the code from the intermediate processes…
  the code here is for **reference only**", plus `AdvMark-Supplement.pdf`.
  It links (Google Drive) an adversarially finetuned Xception model
  (released 2025-03-04, "quick test", SepMark-style config), the experiment
  dataset, and detectors. Drive file sizes/licences were not verified
  (avoiding large/account-gated downloads); Drive access may or may not
  require sign-in depending on sharing settings.
- Licence: no licence file; README: "strictly for non-commercial academic
  use only." Upstream dependencies (MBRS, SepMark, FaceSigns, FIN, PIMoG;
  Xception/EfficientNet/CNND/FFD/PatchForensics/MultiAtt/RFM/RECCE/SBI;
  SimSwap/FOMM/StarGAN/StyleGAN) each carry their own terms; face datasets
  in this lineage (e.g. FaceForensics++-style) typically require agreements.
- Method cost: AdvMark = plug-and-play adversarial fine-tuning of a robust
  watermark encoder/decoder (MBRS / SepMark robust branch) against a
  downstream deepfake detector. Retraining that pipeline (watermark model +
  detector + noise layer) on CPU-only 4 cores/~8 GB, no torch, is
  **infeasible** at paper scale; even a tiny subset run would be a
  reimplementation, since intermediate code was not saved.
- Verdict: **exact retraining = infeasible/blocked**. Feasible options:
  (i) if the Drive Xception checkpoint is publicly downloadable without an
  account, *official-model inference* on a small existing image set
  (Xception CPU inference is fine once torch is installed) — but note it
  tests their finetuned detector, not watermark retraining on our data;
  (ii) otherwise an *analogue*: fine-tune/reweight only a lightweight head
  or threshold on watermarked vs unmarked fakes to show the direction of
  the "watermark as bug / adversarially helpful" effect. Label clearly.

### 2b. Conditional watermarking — "Versatile and harmless deepfake proactive forensics via conditional watermarking"

- Wu, Liao, Zhang, Chen, Wu, Guo, *Information Sciences* 742:123030
  (2025/2026), DOI https://doi.org/10.1016/j.ins.2025.123030 . Group
  bibliography: https://msf-hnu.github.io/bibliography/
- Official code/data/model: **none found** (searches of title, authors, and
  group page). Full text is Elsevier/ScienceDirect (paywalled; abstract
  only publicly). A related "Local Conditional Watermarking…" (*IEEE Signal
  Processing Letters* 2026, DOI 10.1109/LSP.2026.3731912) likewise showed no
  code release.
- Verdict: **blocked**. Cite conceptually (conditional watermarking as the
  retraining-side answer to watermark–detector interference); do not claim
  any empirical comparison. An analogue conditional-embedding experiment
  would be a new method, not a reproduction, and still needs torch +
  training compute beyond this machine at meaningful scale.

## 3. Guillaro et al. — matched real/fake training (B-Free, CVPR 2025)

- Paper: Guillaro et al., "A Bias-Free Training Paradigm for More General
  AI-generated Image Detection", CVPR 2025, pp. 18685–18694;
  arXiv https://arxiv.org/abs/2412.17671 ;
  https://openaccess.thecvf.com/content/CVPR2025/html/Guillaro_A_Bias-Free_Training_Paradigm_for_More_General_AI-generated_Image_Detection_CVPR_2025_paper.html
- Official page: https://grip-unina.github.io/B-Free/
- Official code: https://github.com/grip-unina/B-Free (official PyTorch
  implementation; `code/` with single-image and CSV inference,
  five-crop wrapper). Architecture: DINOv2-pretrained ViT with 4 registers,
  504×504 crops, multi-crop averaging at inference.
- Official weights: linked from the repo/code (`BFREE_dino2reg4` config +
  `model_epoch_best.pth`; a third-party paper cites
  https://www.grip.unina.it/download/prog/B-Free/weights/BFREE_dino2reg4.zip
  — verify against the repo link before downloading). Size not stated on
  official pages checked; ViT-B-scale weights are on the order of a few
  hundred MB in fp32 (estimate only).
- Official data: training set 51,517 real COCO (CC-filtered, 512×512 central
  crops) + 309,102 SD 2.1 generated (self-conditioned + inpainted same/diff
  category, ±original background; watermark explicitly **not** embedded),
  as several zips with md5sums listed in
  https://github.com/grip-unina/B-Free/blob/main/training_data/ — total
  download size not stated; 360k 512×512 images will be tens of GB
  (estimate) — **do not download wholesale** under task constraints.
  Also: viral-images set (~1,400 images) and new-generators set
  (1k RAISE + 1k FLUX + 1k SD 3.5) via GRIP links.
- Licence: GRIP-UNINA custom — "used, reproduced and modified only for
  informational and nonprofit purposes", all rights reserved
  (`LICENSE.txt`). Research/nonprofit use here fits; redistribution of
  weights/data should be avoided. COCO/SD2.1 upstream terms also apply.
- CPU feasibility:
  - **Official-model inference: feasible** for a modest image count once CPU
    torch is installed. ViT-B at 504×504 with 5 crops is heavy per image on
    4 cores (expect seconds-to-tens-of-seconds per image; estimate, must be
    benchmarked on 2–3 images first, batch=1, watch RAM). Hundreds of images
    = hours; plan N accordingly and checkpoint scores incrementally.
  - **Retraining (the matched-training paradigm itself): infeasible** —
    360k images, ViT training, plus SD 2.1 inpainting generation to rebuild
    matched pairs. Neither compute nor download budget allows it.
  - Analogue of the *paradigm*: train only a small head/probe on existing
    matched real/fake pairs already in the project (semantic/format matched)
    vs an unmatched control — cheap and directly tests the bias claim.
- Verdict: **official model inference = feasible and recommended** (the
  single strongest missing comparison obtainable); exact retraining =
  infeasible; paradigm analogue feasible with existing pairs.

## 4. Tree-Ring (Wen et al., NeurIPS 2023)

- Paper: arXiv 2305.20030, https://ar5iv.labs.arxiv.org/html/2305.20030
- Official code: https://github.com/YuxinWenRick/tree-ring-watermark
  (MIT licence). Dependencies pinned old: PyTorch 1.13.0,
  transformers 4.23.1, diffusers 0.11.1 ("higher diffusers version may not
  be compatible with the DDIM inversion code") — Python 3.12 wheel/compat
  problems are likely.
- Models/data: no watermark weights (key is a Fourier ring pattern in the
  initial noise). Needs a full diffusion model: Stable Diffusion (via
  diffusers/HF, multi-GB, possibly gated depending on mirror) or the
  ImageNet 256×256 guided-diffusion checkpoint
  (openaipublic.blob.core.windows.net link in README), plus CLIP ViT-g-14
  (laion2b_s12b_b42k) for CLIP-score tracking, and a 5,000-image COCO set
  via Google Drive for FID. SD 2.1-base single checkpoint alone is 5.21 GB
  (HF file listing); full diffusers pipeline is larger.
- CPU feasibility: detection requires **DDIM inversion of every test image**
  through the diffusion model, and generation requires full sampling.
  On 4 CPU cores/~8 GB this is infeasible beyond a handful of images
  (and RAM-marginal for SD fp32); the paper's runs are `--start 0 --end 1000`
  / 5000 for FID.
- Verdict: **exact = infeasible on this machine** (code is available and
  MIT, so this is a compute/version blocker, not an availability blocker).
  Feasible *analogue*: compute a Tree-Ring-style Fourier-ring statistic on
  already-available latents/images without diffusion inversion, explicitly
  labelled as not Tree-Ring detection. Prefer citing published Tree-Ring
  robustness numbers (e.g. via WAVES) over a misleading analogue.

## 5. Stable Signature (Fernandez et al., ICCV 2023)

- Paper: arXiv 2303.15435; Meta page
  https://ai.meta.com/research/publications/the-stable-signature-rooting-watermarks-in-latent-diffusion-models/
- Official code: https://github.com/facebookresearch/stable_signature
  (developed with Python 3.8, PyTorch 1.12.0, CUDA 11.3 — old pins again).
- Official weights (direct, no account):
  - Extractor: https://dl.fbaipublicfiles.com/ssl_watermarking/dec_48b.pth
    and whitened TorchScript
    https://dl.fbaipublicfiles.com/ssl_watermarking/dec_48b_whit.torchscript.pt
    (plus `other_dec_48b*` blur/rotation-robust variant). Sizes not stated
    on the README; extractor is a small CNN (expect tens of MB — estimate,
    verify with a HEAD request before download).
  - Watermarked SD2 latent-decoder weights linked from README
    (dl.fbaipublicfiles.com; key in `decoding.ipynb`).
  - Full SD checkpoint still required for generation (see §4: ~5.21 GB for
    SD2.1-base ema-pruned alone; HF mirrors may be gated).
  - Perceptual-loss weights from SteffenCzolbe/PerceptualSimilarity repo
    (only needed for finetuning).
- Data: COCO for decoder finetuning (~500 images >256×256 suffice per
  README) — but finetuning itself is GPU-scale training.
- Licence: majority **CC-BY-NC** (non-commercial); `src/ldm` and
  `src/taming` MIT. SD weights under Stability AI terms.
- CPU feasibility:
  - **Extractor-only inference: feasible** once torch is installed — run the
    48-bit extractor + statistical test on existing watermarked/unmarked
    images (this is also exactly the `run_evals.py` bit-accuracy path).
    Caveat: meaningful only on images actually carrying a Stable Signature
    (or to measure false-positive bit agreement on non-carriers); it cannot
    detect watermarks from other schemes.
  - Generation with watermarked decoder / decoder finetuning: infeasible
    practically on this CPU (SD sampling per image; finetuning training).
- Verdict: **official extractor inference = feasible** (small download,
  CPU-cheap); exact end-to-end reproduction (generate → attack → decode at
  paper scale) = infeasible. If no Stable-Signature-carrying images are
  available without SD generation, the honest comparison is extractor
  false-positive behaviour + cited published robustness, not a head-to-head.

## 6. ImageDetectBench (Guo et al., arXiv 2411.13553)

- Paper: https://export.arxiv.org/abs/2411.13553 ; OpenReview
  https://openreview.net/forum?id=Z4DEN2xL2g
- Official repo: https://github.com/moyangkuo/ImageDetectBench.git
  (now mileskuo42/ImageDetectBench). Reality check: README is a single
  line ("This is the official implementation of paper ImageDetectBench"),
  4 commits, **no licence file**, no data, no run instructions. Contents:
  `defake/`, `freqdetect/`, `univclip/` directories plus submodules
  `StegaStamp`, `stable_signature`, `tree-ring-watermark`.
- Data: paper claims code **and data** public, but the repo contains no
  dataset or download link. Benchmark = 4 datasets × (11,000 real + 11,000
  generated): MSCOCO+SD2.1, Google CC+DALL-E 3, Flickr30k+DeepFloyd IF,
  TextCaps+Hunyuan-DiT; 5 passive + 4 watermark detectors; 8 common + 3
  adversarial perturbations. Regenerating the DALL-E 3 portion needs paid
  API access (excluded); Google CC/Flickr/TextCaps portions carry their own
  licences; total image volume is 88k images (tens of GB, estimate).
- CPU feasibility: full benchmark infeasible (data absent, detectors include
  CLIP/caption models and diffusion-inversion watermarking, adversarial
  attacks, 88k images × 11 perturbations). Even one passive detector on one
  subset would be a partial reimplementation, not ImageDetectBench.
- Verdict: **blocked as a benchmark** (availability failure despite the
  paper's claim). Feasible: cite its findings (watermark > passive on
  accuracy/robustness/efficiency) as prior-work context; optionally run an
  *analogue* passive-vs-watermark comparison on existing project data with
  the same metric family (FNR/FPR/ACC, runtime). Do not label analogue
  numbers as ImageDetectBench results.

## 7. WAVES — full attack suite (An et al., ICML 2024)

- Paper: arXiv 2401.08573, https://arxiv.org/html/2401.08573v3 ;
  project page https://wavesbench.github.io/
- Official code: https://github.com/umd-huang-lab/WAVES (2 commits).
  README states MIT licence, but GitHub detects **no licence file** —
  treat reuse as MIT-intended but note the ambiguity; vendored
  `guided_diffusion/`, `ldm/`, `tree_ring/` are external code with their
  own terms. Includes ONNX decoders for Stable Signature and StegaStamp
  (`decoders/`), distortion implementations, regeneration and adversarial
  (embedding grey/black-box, surrogate-detector) attack code, metrics
  (LPIPS, clean-FID, aesthetics), and a CLI (`cli.py`).
- Scale/protocol: 26 attacks (distortion single/combined, regeneration
  single/rinsing, adversarial embedding/classifier), 3 watermark methods
  (Tree-Ring, Stable Signature, StegaStamp), 5,000 real images
  (DiffusionDB/MS-COCO subsets), headline metric TPR@0.1%FPR — which by
  construction needs thousands of negatives to estimate.
- Dependencies: `requirements_all.txt` pins torch 2.1.0+cu118 and
  xformers cu118 builds (CUDA-oriented), diffusers 0.23.1, gradio, etc.;
  a public GitHub issue documents install conflicts, missing env-var docs
  (DATA_DIR, MODEL_DIR, TORCH_HOME, HF_HOME…), and missing per-directory
  READMEs (https://github.com/umd-huang-lab/WAVES/issues/4). Regeneration
  attacks need SD/VAE models (multi-GB); adversarial embedding needs
  CLIP/VAE/ResNet feature extractors; surrogate attacks need training
  surrogate detectors. Model/data download sizes are not documented in the
  README.
- CPU feasibility by attack family:
  - **Distortions (rotation, crop, erase, brightness, contrast, blur,
    noise, JPEG + combinations): feasible** — pure image ops, CPU-cheap,
    can be applied exactly as implemented to existing watermarked images
    and scored with existing detectors/probes.
  - **Regeneration (diffusion/VAE/KL-VAE, rinsing 2×/4×): infeasible** at
    scale on CPU (diffusion sampling per image per strength level).
  - **Adversarial embedding / surrogate classifier: infeasible** at paper
    scale (gradient optimisation through CLIP/VAE + surrogate training);
    a tiny-N, few-step version would be an analogue, not WAVES.
  - Full protocol (26 attacks × multiple strengths × 5,000 images ×
    TPR@0.1%FPR): infeasible on compute and on negative-sample count.
- Verdict: **full WAVES = infeasible/blocked on this machine**; distortion
  subset = feasible and can be run with official implementations
  (label as "WAVES distortion attacks", not "WAVES benchmark"). Cite the
  published leaderboard (wavesbench.github.io) for regeneration/adversarial
  context.

---

## Cross-cutting blockers and recommendations

1. **No torch + old pins.** Tree-Ring (torch 1.13/diffusers 0.11.1), Stable
   Signature (torch 1.12/CUDA 11.3, Python 3.8), WAVES (torch 2.1+cu118),
   B-Free (current PyTorch) cannot share one environment, and several pins
   predate Python 3.12. Budget for one modern CPU-torch env and adapt
   inference code minimally, recording every deviation; do not attempt to
   resurrect CUDA-pinned envs on this box.
2. **RAM ceiling.** ~7.8 GiB total, ~1 GiB free under current load.
   SD-scale fp32 models (5.21 GB checkpoint before activations) are
   effectively excluded; ViT-B 504×504 five-crop inference must be
   batch-1 with incremental score checkpointing.
3. **Download discipline.** Avoid: B-Free 360k training set (tens of GB,
   estimate), SD checkpoints (5.21 GB each), ImageDetectBench-scale data
   (absent anyway), Kaggle DeepFakeBuster data (account + ~2 GB).
   Acceptable small downloads if approved: B-Free weights zip (verify size
   first), Stable Signature extractor TorchScript (verify size first),
   WAVES/B-Free/Tree-Ring/Stable-Signature code repos (small).
4. **Licence/ToS.** Non-commercial/nonprofit restrictions: Stable Signature
   CC-BY-NC, B-Free GRIP-UNINA nonprofit, AdvMark non-commercial academic.
   All fit nonprofit research use; none should be redistributed. No
   account-gated (Kaggle, gated HF), paid (DALL-E 3 regeneration), or
   agreement-gated face-data routes were used or are recommended.
5. **Recommended feasible package** (in priority order):
   a. B-Free official-model inference on existing test images (matched
      operating points, per PROTOCOL.md) — real prior-work detector number.
   b. WAVES distortion-family attacks (official implementations) applied to
      existing watermarked images, scored by existing probes/detectors.
   c. Stable Signature extractor inference (false-positive/bit-agreement
      behaviour; true-positive only if carrier images exist).
   d. Analogues, explicitly labelled: DeepFakeBuster-style calibrated
      ensemble fusion; Guillaro-style matched-vs-unmatched training of a
      small head; Wu-style watermark-interference direction test.
   e. Cite-only (blocked/infeasible exact): Tree-Ring end-to-end, Wu
      conditional watermarking, ImageDetectBench benchmark, WAVES
      regeneration/adversarial families, all retraining-scale items.
6. **Reporting rule.** Every number produced from (a)–(d) must carry its
   category label (official model inference / official attack subset /
   analogue baseline). None of the seven items can be claimed as an exact
   reproduction on this machine.
