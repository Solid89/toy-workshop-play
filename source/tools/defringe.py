#!/usr/bin/env python3
"""Remove the pale halo left on the rim of a piece that was cut from a white sheet.
Run from source/:  python3 tools/defringe.py app/ui/main/btn_daily.webp ...   (rewrites each file)
The alpha is pulled in ~2 px; the colour of the rim is repainted from the dark/gold pixels just inside it."""
import sys
import numpy as np
from PIL import Image, ImageFilter

def defringe(im, pull=2, band=3):
    pad = 12                                  # the pieces are cropped tight: give the filters empty room at the border
    im = im.convert("RGBA"); canvas = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); canvas.paste(im, (pad, pad)); im = canvas
    out = _defringe(im, pull, band)
    return out.crop((pad, pad, pad + out.width - 2 * pad, pad + out.height - 2 * pad))

def _defringe(im, pull, band):
    a = np.asarray(im.convert("RGBA")).astype(np.float32); al = Image.fromarray(a[..., 3].astype(np.uint8))
    solid = al.point(lambda v: 255 if v > 200 else 0)
    inner = np.asarray(solid.filter(ImageFilter.MinFilter(2 * (pull + band) + 1))) > 0      # well inside the piece: trusted colour
    w = inner.astype(np.float32); r = band + 2
    wb = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    out = a.copy()
    near = ~inner
    for c in range(3):
        ch = Image.fromarray((a[..., c] * w).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
        fill = np.asarray(ch).astype(np.float32) / np.maximum(wb, 1e-3)
        out[..., c] = np.where(near & (wb > 0.02), np.clip(fill, 0, 255), a[..., c])
    new_al = Image.fromarray(a[..., 3].astype(np.uint8)).filter(ImageFilter.MinFilter(2 * pull + 1)).filter(ImageFilter.GaussianBlur(0.7))
    out[..., 3] = np.asarray(new_al)
    return Image.fromarray(out.astype(np.uint8), "RGBA")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        defringe(Image.open(p)).save(p, "WEBP", quality=92, method=6)
