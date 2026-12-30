#!/usr/bin/env python3
"""Plates with their lettering rubbed out, for the game to print live text on: the PLAY button, the world plaque, the coin pill.
Only the letters (and their bevel shadow) are painted over, from the plate's own surface around them (inpainting), so no flat
patch is left and the plate's ends keep their own light. Reads the lettered pieces, writes *_blank.webp.
Run from source/:  python3 tools/erase_text.py"""
import numpy as np, cv2
from pathlib import Path
from PIL import Image

MAIN = Path(__file__).resolve().parent.parent / "app/ui/main"
# name: (x range of the lettering, y range, x range of plain surface to compare against), as fractions of the piece
PLATES = {"play": ((.14, .86), (.22, .80), (.135, .165)), "title_plaque": ((.125, .875), (.22, .80), (.115, .125)), "coin_pill": ((.38, .915), (.18, .82), (.375, .395))}

def erase(im, xs, ys, strip, thr=34, grow=3):
    a = np.array(im.convert("RGBA")); h, w = a.shape[:2]; rgb = a[..., :3].astype(np.int16)
    x0, x1, y0, y1 = int(xs[0] * w), int(xs[1] * w), int(ys[0] * h), int(ys[1] * h); s0, s1 = int(strip[0] * w), max(int(strip[1] * w), int(strip[0] * w) + 2)
    mask = np.zeros((h, w), np.uint8)
    for y in range(y0, y1):
        ref = np.median(rgb[y, s0:s1], axis=0)
        mask[y, x0:x1] = (np.abs(rgb[y, x0:x1] - ref).max(-1) > thr) & (a[y, x0:x1, 3] > 200)
    mask[(rgb[..., 0] - rgb[..., 2]) > 110] = 0          # brass rivets and rim are not lettering
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)), iterations=2)
    mask[:y0] = 0; mask[y1:] = 0
    # paint the letters over with the plate's own colour: for each lettered pixel, the median of the clean pixels in the same row
    # close by (so the highlight band and the lit ends of the plate carry through), feathered at the edge
    clean = (mask == 0); fill = rgb.astype(np.float32).copy(); R = 34
    for y in range(y0, y1):
        xs_ = np.nonzero(mask[y])[0]
        if xs_.size == 0: continue
        ok = np.nonzero(clean[y, max(0, x0 - 3 * R):min(w, x1 + 3 * R)])[0] + max(0, x0 - 3 * R)
        for x in xs_:
            near = ok[np.abs(ok - x) <= R]
            if near.size < 6: near = ok[np.argsort(np.abs(ok - x))[:12]]
            fill[y, x] = np.median(rgb[y, near], axis=0)
    f = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6)[..., None]; f = np.clip(f * 1.5, 0, 1)
    a[..., :3] = np.clip(rgb * (1 - f) + fill * f, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA"), int(mask.sum())

def main():
    for name, (xs, ys, strip) in PLATES.items():
        o, n = erase(Image.open(MAIN / f"{name}.webp"), xs, ys, strip); o.save(MAIN / f"{name}_blank.webp", "WEBP", quality=92, method=6); print(name, n)

if __name__ == "__main__": main()
