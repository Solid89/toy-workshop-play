#!/usr/bin/env python3
"""The pieces cut from white sheets carry their drop shadow as grey-to-white opaque pixels under and beside the object.
Over a dark panel that reads as a white smear. This turns exactly those pixels into a soft dark shadow (black, see-through
where the grey was lightest). Only grey, low-colour pixels that touch the outside of the piece are changed.
Run from source/:  python3 tools/whiteshadow.py app/ui/popup/x.webp ...   (rewrites each file; run once per piece)"""
import sys
import numpy as np, cv2
from PIL import Image

def whiteshadow(im, sat_max=24, lum_min=140, strength=.55, reach=12, lower=True):
    a = np.array(im.convert("RGBA")).astype(np.float32); h, w = a.shape[:2]
    rgb = a[..., :3]; sat = rgb.max(-1) - rgb.min(-1); lum = rgb.mean(-1)
    cand = ((a[..., 3] > 0) & (sat <= sat_max) & (lum >= lum_min)).astype(np.uint8)
    # reachable from the outside: seeds are candidates on the image border or next to a fully clear pixel
    clear = (a[..., 3] == 0).astype(np.uint8); nb = cv2.dilate(clear, np.ones((3, 3), np.uint8))
    seed = cand & ((nb > 0) | (np.pad(np.zeros((h - 2, w - 2), np.uint8), 1, constant_values=1) > 0))
    # grow inward from the outside through grey pixels for at most `reach` steps, and only in the lower part
    # (the shadows hang below): pale metal or glass in the picture itself is then left alone
    allowed = cand.copy()
    if lower: allowed[: int(h * .5)] = 0
    cur = (seed & allowed).astype(np.uint8); k3 = np.ones((3, 3), np.uint8)
    for _ in range(reach): cur = cv2.dilate(cur, k3) & allowed
    sh = cur > 0
    k = np.clip((238 - lum) / 98.0, 0, 1)                  # darker grey (next to the object) = stronger shadow
    out = a.copy()
    out[sh, 0] = 6; out[sh, 1] = 22; out[sh, 2] = 26
    out[sh, 3] = (a[..., 3] * k * strength)[sh]
    return Image.fromarray(out.astype(np.uint8), "RGBA"), int(sh.sum())

if __name__ == "__main__":
    for p in sys.argv[1:]:
        o, n = whiteshadow(Image.open(p)); o.save(p, "WEBP", quality=92, method=6)
