#!/usr/bin/env python3
"""The block carts' end knobs were rendered white; they read as stray white dots on the map. Repaints each small round white
blob (keeping its shading) in the brass of the cart's rails. Reads/writes app/cars/car{2..5}.webp. Run once from source/:  python3 tools/brass_knobs.py"""
import numpy as np, cv2
from pathlib import Path
from PIL import Image
CARS = Path(__file__).resolve().parent.parent / "app/cars"
HI, LO = np.array([238, 192, 96], np.float32), np.array([112, 74, 22], np.float32)

def brass(im):
    a = np.array(im.convert("RGBA")); rgb = a[..., :3].astype(np.float32); sat = rgb.max(-1) - rgb.min(-1)
    m = ((rgb.min(-1) >= 215) & (sat <= 30) & (a[..., 3] > 200)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); keep = np.zeros_like(m)
    for i in range(1, k):
        x, y, w, h, n = st[i]
        if 12 <= n <= 300 and .55 <= w / h <= 1.8 and n / (w * h) > .5: keep[lab == i] = 1
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) & ((rgb.min(-1) >= 120) & (sat <= 70)).astype(np.uint8)    # the soft edge of the blob too
    lum = (rgb.mean(-1) / 255)[..., None] ** 3.0
    new = LO * (1 - lum) + HI * lum
    f = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .7)[..., None]
    a[..., :3] = np.clip(rgb * (1 - f) + new * f, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA"), int(keep.sum())

if __name__ == "__main__":
    for n in ("car2", "car3", "car4", "car5"):
        o, c = brass(Image.open(CARS / f"{n}.webp")); o.save(CARS / f"{n}.webp", "WEBP", quality=92, method=6); print(n, c)
