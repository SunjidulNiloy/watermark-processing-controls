"""Matched edit views applied identically to real and synthetic images.

Views: identity, jpeg50 (JPEG quality 50), crop80 (centre 80% crop resized
back), lowres32 (32x32 round trip). The same view set is applied to every
arm (real / ai_unmarked / ai_marked) so edit effects are matched controls,
not confounds.
"""
from __future__ import annotations

import io

from .io_utils import die


def apply_view(im, view: str):
    from PIL import Image
    if view == "identity":
        return im.copy()
    if view == "jpeg50":
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=50)
        return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    if view == "crop80":
        w, h = im.size
        return im.crop((int(w * .1), int(h * .1), int(w * .9), int(h * .9))
                       ).resize((w, h), Image.BILINEAR)
    if view == "lowres32":
        return im.resize((32, 32), Image.BILINEAR).resize((256, 256), Image.BILINEAR)
    die(f"unknown view {view}")
