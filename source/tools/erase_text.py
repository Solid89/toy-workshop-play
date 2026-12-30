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
PLATES = {"play": ((.14, .86), (.22, .80), (.135, .165)), "title_plaque": ((.122, .905), (.22, .80), (.108, .120), (.906, .914)), "coin_pill": ((.38, .90), (.24, .78), (.375, .395))}

def erase(im, xs, ys, strip, right=None, thr=26, grow=4, two_sided=True):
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
    # paint the letters over with the plate's own surface: a smooth blend, row by row, of the plain surface at the plate's two ends
    # (beside the lettering). A smooth fill cannot show as blotches the way pixels copied from around the letters do.
    rs = right or (1 - strip[1], 1 - strip[0])
    r0, r1 = int(rs[0] * w), max(int(rs[1] * w), int(rs[0] * w) + 2)
    both = two_sided
    def side(a0, a1):
        v = np.array([np.median(rgb[y, a0:a1], axis=0) for y in range(h)])
        return np.array([np.median(v[max(0, y - 6):y + 7], axis=0) for y in range(h)])
    left = side(s0, s1); right = side(r0, r1) if both else left
    fill = np.zeros((h, w, 3), np.float32)
    t = np.clip((np.arange(w) - s1) / max(1, (r0 - s1)), 0, 1)[None, :, None]
    t = t * t * (3 - 2 * t)                                              # eased
    fill = left[:, None, :] * (1 - t) + right[:, None, :] * t
    f = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6)[..., None]; f = np.clip(f * 1.5, 0, 1)
    a[..., :3] = np.clip(rgb * (1 - f) + fill * f, 0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA"), int(mask.sum())

def main():
    for name, (xs, ys, strip, *right) in PLATES.items():
        o, n = erase(Image.open(MAIN / f"{name}.webp"), xs, ys, strip, right[0] if right else None, two_sided=name != "coin_pill"); o.save(MAIN / f"{name}_blank.webp", "WEBP", quality=92, method=6); print(name, n)

if __name__ == "__main__": main()
