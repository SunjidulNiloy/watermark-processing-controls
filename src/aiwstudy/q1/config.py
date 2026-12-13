"""Pinned configuration for the Q1 validation rebuild.

Every value that can change a number in the paper lives here (or in the JSON
config that overrides it) and is copied into ``run_record.json`` at run time.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

LICENCE_NOTES = """\
LICENCE / PROVENANCE NOTES (read before running):
- Defactify/MS-COCOAI: dataset card states no clear licence; licence queries
  directed to the authors. Real images are MS-COCO (own terms). Research use
  only here; do NOT redistribute downloaded images.
- UniversalFakeDetect: official repo (MIT); fc_weights.pth pinned by commit.
- CLIP ViT-L/14 backbone: OpenAI weights via open_clip (~890 MB download).
- TrustMark: MIT (Adobe/CAI); model files fetched by the package on first use.
"""


@dataclass(frozen=True)
class Q1Config:
    """Frozen protocol for the strong-detector validation rebuild."""

    seed: int = 20261213
    payload: str = "Q1WM2026"  # 8 ASCII chars, fits TrustMark BCH_5 payload
    views: tuple = ("identity", "jpeg50", "crop80", "lowres32")
    methods: tuple = ("ufd_only", "static_fusion", "tuned_confidence_union",
                      "complete_message_union", "gate_v2", "rescue")
    generators: dict = field(default_factory=lambda: {
        0: "real_coco", 1: "sd21", 2: "sdxl", 3: "sd3",
        4: "dalle3", 5: "midjourney"})
    # Pinned third-party artefacts (size caps abort the run if exceeded).
    defactify_revision: str = "f76c64e418c55491275679b92693760b66a1c265"
    defactify_files: tuple = (
        ("data/validation-00000-of-00002.parquet", 450_000_000),
        ("data/validation-00001-of-00002.parquet", 450_000_000),
    )
    ufd_commit: str = "030495aea3300a8b54c0ec37ec7fe1dd7e63c619"
    ufd_fc_size: int = 4083
    # Cohort quotas. The Defactify validation split contains 1,500 real
    # images; requesting more fails loudly (quota shortfall).
    n_real: int = 1500
    n_ai_per_gen: int = 300
    batch_size: int = 64
    bootstrap: int = 1000
    # Tuning grids (tune split only; never the lockbox test split).
    gate_deltas: tuple = (0.0, 0.05, 0.1, 0.2, 0.3)
    gate_gammas: tuple = (0.5, 1.0, 2.0, 4.0)
    bound_grid: tuple = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
    tune_fpr: float = 0.05
    calibration_fprs: tuple = (0.05, 0.01)

    @property
    def ufd_fc_url(self) -> str:
        return ("https://raw.githubusercontent.com/WisconsinAIVision/"
                f"UniversalFakeDetect/{self.ufd_commit}"
                "/pretrained_weights/fc_weights.pth")

    def defactify_url(self, rel: str) -> str:
        return ("https://huggingface.co/datasets/wx0111/Defactify_Image_Dataset"
                f"/resolve/{self.defactify_revision}/{rel}")

    def to_dict(self) -> dict:
        d = asdict(self)
        d["generators"] = {str(k): v for k, v in self.generators.items()}
        return d

    @classmethod
    def from_json(cls, path: str | Path) -> "Q1Config":
        raw = json.loads(Path(path).read_text())
        if "generators" in raw:
            raw["generators"] = {int(k): v for k, v in raw["generators"].items()}
        for key in ("views", "methods", "gate_deltas", "gate_gammas",
                    "bound_grid", "calibration_fprs"):
            if key in raw:
                raw[key] = tuple(raw[key])
        if "defactify_files" in raw:
            raw["defactify_files"] = tuple(tuple(x) for x in raw["defactify_files"])
        unknown = set(raw) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return cls(**raw)
