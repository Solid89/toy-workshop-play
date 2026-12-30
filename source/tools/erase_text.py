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
PLATES = {"play": ((.14, .86), (.22, .80), (.135, .165)), "title_plaque": ((.122, .905), (.22, .80), (.108, .120)), "coin_pill": ((.38, .90), (.24, .78), (.375, .395))}

def erase(im, xs, ys, strip, thr=26, grow=4):
    a = np.array(im.convert("RGBA")); h, w = a.shape[:2]; rgb = a[..., :3].astype(np.int16)
    x0, x1, y0, y1 = int(xs[0] * w), int(xs[1] * w), int(ys[0] * h), int(ys[1] * h); s0, s1 = int(strip[0] * w), max(int(strip[1] * w), int(strip[0] * w) + 2)
    mask = np.zeros((h, w), np.uint8)
    refs = np.array([np.median(rgb[y, s0:s1], axis=0) for y in range(h)])
    refs = np.array([np.median(refs[max(0, y - 6):y + 7], axis=0) for y in range(h)])     # one odd row (a highlight) must not pass for the surface
    for y in range(y0, y1):
        ref = refs[y]
        mask[y, x0:x1] = (np.abs(rgb[y, x0:x1] - ref).max(-1) > thr) & (a[y, x0:x1, 3] > 200)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)), iterations=2)
    mask[:y0] = 0; mask[y1:] = 0
    # paint the letters over with the plate's own colour: for each lettered pixel, the median of the clean pixels in the same row
    # close by (so the highlight band and the lit ends of the plate carry through), feathered at the edge
    clean = (mask == 0) & ((rgb[..., 0] - rgb[..., 2]) < 70)   # brass (rivets, rim) never serves as the surface colour
    fill = rgb.astype(np.float32).copy(); R = 34
    for y in range(y0, y1):
        xs_ = np.nonzero(mask[y])[0]
        if xs_.size == 0: continue
        lo, hi = max(0, x0 - 2), min(w, x1 + 2)   # the rivets beside the plate stay out of it: their glint is not surface
        for x in xs_:
            pts = []
            for dy in (0, 2, -2, 4, -4, 6, -6, 9, -9, 12, -12):          # nearest rows until there are enough clean pixels beside it
                yy = y + dy
                if 0 <= yy < h: pts += [(yy, xx) for xx in np.nonzero(clean[yy, lo:hi])[0] + lo if abs(xx - x) <= R]
                if len(pts) >= 8 and dy >= 2: break
            if len(pts) < 8:                                             # a wide letter: the nearest clean pixels of this row, however far
                for dy in (0, 2, -2, 4, -4, 6, -6):
                    yy = y + dy
                    if not (0 <= yy < h): continue
                    ok = np.nonzero(clean[yy, lo:hi])[0] + lo
                    if ok.size >= 8: pts = [(yy, xx) for xx in ok[np.argsort(np.abs(ok - x))[:12]]]; break
            if not pts:                                                  # a row with lettering from end to end: the plain strip beside the lettering
                pts = [(y, xx) for xx in range(s0, s1)]
            fill[y, x] = np.median(np.array([rgb[p] for p in pts]), axis=0)
    f = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6)[..., None]; f = np.clip(f * 1.5, 0, 1)
    a[..., :3] = np.clip(rgb * (1 - f) + fill * f, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA"), int(mask.sum())

def main():
    for name, (xs, ys, strip) in PLATES.items():
        o, n = erase(Image.open(MAIN / f"{name}.webp"), xs, ys, strip); o.save(MAIN / f"{name}_blank.webp", "WEBP", quality=92, method=6); print(name, n)

if __name__ == "__main__": main()
