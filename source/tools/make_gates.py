#!/usr/bin/env python3
"""The exits (gates) on the board edge, from Kelly's clean arched-doorway picture (app/ui/gameplay/blue_top_gate.webp).
One picture, tinted to every palette colour, turned so the outer bar is on the left and the length runs down: art/gate_<colour>.webp.
The game stretches the middle to fit an exit of any length. Run from source/:  python3 tools/make_gates.py"""
import numpy as np, colorsys
from pathlib import Path
from PIL import Image
APP = Path(__file__).resolve().parent.parent / "app"
PAINT = {"red": "#d52f29", "blue": "#1b6baf", "green": "#2a954a", "yellow": "#f2cb22", "orange": "#ee8024", "purple": "#7d3e90", "cyan": "#10aebd", "white": "#ebe6df", "black": "#2b2e35", "iron": "#4d585b"}
RAINBOW = ["#d52f29", "#ee8024", "#f2cb22", "#2a954a", "#1b6baf", "#7d3e90"]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def master():
    im = Image.open(APP / "ui/gameplay/blue_top_gate.webp").convert("RGBA"); a = np.array(im)
    ys, xs = np.nonzero(a[..., 3] > 200); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    a[..., 3] = np.where(a[..., 3] >= 240, 255, a[..., 3])
    return a

def tint(a, colour):
    """colour: one rgb, or a list (a sweep along the length) for rainbow."""
    px = a[..., :3].astype(np.float32); v = px.max(-1); m = a[..., 3] > 200; ref = np.median(v[m]); r = (v / ref)[..., None]
    h, w = a.shape[:2]
    base = np.broadcast_to(colour, (h, w, 3)) if isinstance(colour, np.ndarray) and colour.ndim == 1 else colour
    dark = 1 - base.max(-1, keepdims=True) / 255                                  # a dark colour needs its shading lifted, not multiplied
    out = base * np.minimum(r, 1.0) ** 1.15 + dark * np.maximum(r - 1, 0) * 90 + dark * (1 - np.minimum(r, 1.0)) * -0
    out = out + (255 - out) * np.clip((r - 1.12) * 1.1, 0, .85) * (1 - .35 * dark)   # the highlights go toward white
    out = np.where(r < 1, base * r ** 1.3 + dark * (1 - r) * 18, out)
    res = a.copy(); res[..., :3] = np.clip(out, 0, 255).astype(np.uint8); return res

def sweep(a):
    h, w = a.shape[:2]; stops = [rgb(c) for c in RAINBOW]; pos = np.linspace(0, len(stops) - 1, w)
    row = np.array([stops[int(p)] * (1 - (p - int(p))) + stops[min(int(p) + 1, len(stops) - 1)] * (p - int(p)) for p in pos], np.float32)
    return np.broadcast_to(row[None], (h, w, 3))

def main():
    a = master(); out = APP / "art"
    for name, hexa in PAINT.items():
        im = Image.fromarray(tint(a, rgb(hexa)), "RGBA").rotate(90, expand=True); im.save(out / f"gate_{name}.webp", "WEBP", quality=94, method=6)
    Image.fromarray(tint(a, sweep(a)), "RGBA").rotate(90, expand=True).save(out / "gate_rainbow.webp", "WEBP", quality=94, method=6)
    print(Image.open(out / "gate_red.webp").size, "x 11")

if __name__ == "__main__": main()
