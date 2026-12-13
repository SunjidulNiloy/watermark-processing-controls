# Licence and provenance notes

- **Defactify / MS-COCOAI** (HF `wx0111/Defactify_Image_Dataset`, pinned
  revision in `src/aiwstudy/q1/config.py`): dataset card states no clear
  licence; licence queries directed to the authors. Real images are
  MS-COCO (own terms). Research use only; do NOT redistribute downloaded
  images. Confirm licence before releasing derived data. Only scores,
  manifests and hashes are preserved/exported.
- **UniversalFakeDetect** (Ojha et al., CVPR 2023): official repo, MIT;
  `fc_weights.pth` pinned by commit, size-checked (4,083 bytes) and hashed
  at download. Backbone: OpenAI CLIP ViT-L/14 weights via open_clip;
  preprocessing is open_clip's (documented deviation from the original
  `clip` package).
- **TrustMark** (Adobe/CAI): MIT; official `trustmark` PyPI package,
  variant Q, BCH_5. Model files fetched by the package on first use.
- **This code**: authors must choose a licence before public release
  (none assigned yet). Third-party terms above continue to apply.
- **Deleted original data**: the original experiment images/scores were
  deleted (confirmed 13 Dec 2026, co-authors hold no copy). Draft headline
  numbers from that experiment are untraceable and must not be reported;
  this package is a fresh rebuild whose numbers replace them. The original
  psi-gamma gate closed form is missing; gate v2 is a labelled replacement
  (see `src/aiwstudy/q1/models.py`).
