#!/usr/bin/env python3
"""Builds the full studded block set (every game shape x every colour) from the few studded pieces in the art.
Run from source/ after tools/slice_ui.py:  python3 tools/studs.py   ->  app/ui/blocks/<colour>_<shape>.webp
Method: the studs repeat every ~46 px, so a brick can be made one stud-row longer or shorter by repeating or
dropping one period of its flat middle (found where the picture matches itself shifted by a period, so no seam shows).
Shapes o, h2, v2, h3, v3, q come from the red 2x1 and 1x2 bricks; the four L turns come from the red L (a, and b = its mirror)
and the yellow L with the candy cane painted out (c, and d = its mirror). Colours are the red/yellow masters re-tinted
to match the colour of each native brick in the art (blue, green, yellow, purple)."""
import colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "app/ui/gameplay"
OUT = ROOT / "app/ui/blocks"

PITCH = 46   # stud spacing in the art: the 4-stud brick is 183 px, the 6-stud one 274 px

def load(n): return Image.open(G / f"{n}.webp").convert("RGBA")

def period(img, axis, lo=40, hi=54):
    """Stud period along an axis: the shift that makes the brick's middle match itself best."""
    a = np.asarray(img.convert("L")).astype(np.float32)
    if axis == 0: a = a.T                          # work along columns
    h, w = a.shape; mid = a[int(h * .25):int(h * .75)]
    e = max(8, int(w * .12)); best = None
    for p in range(lo, hi + 1):
        x0, x1 = e + 2, w - e - 2 - p
        if x1 <= x0: continue
        d = np.abs(mid[:, x0:x1] - mid[:, x0 + p:x1 + p]).mean()
        if best is None or d < best[0]: best = (d, p)
    return best[1]

def phase(img, axis, p):
    """Where to cut: the start of a band of one period whose two ends look alike."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    if axis == 0: a = a.transpose(1, 0, 2)
    h, w, _ = a.shape; e = max(8, int(w * .12)); best = None
    rows = slice(0, h)   # the whole cross-section, so the side bevels join up too
    for x0 in range(e + 2, w - e - p - 2):
        d = np.abs(a[rows, x0] - a[rows, x0 + p]).mean()
        if best is None or d < best[0]: best = (d, x0)
    return best[1]

def resize_studs(img, axis, k):
    """k stud periods longer (k > 0) or shorter (k < 0) along axis (1 = width, 0 = height)."""
    if k == 0: return img
    p = PITCH; x0 = phase(img, 1 if axis == 1 else 0, p)
    a = np.asarray(img)
    if axis == 0: a = a.transpose(1, 0, 2)
    band = a[:, x0:x0 + p]
    out = np.concatenate([a[:, :x0 + p]] + [band] * k + [a[:, x0 + p:]], axis=1) if k > 0 else np.concatenate([a[:, :x0], a[:, x0 + p * -k:]], axis=1)
    # soften each join: a 7 px stripe is mixed with its own 2-px shifts, which hides the grain change without blurring the studs
    seams = [x0 + p + i * p for i in range(k)] + [x0 + p * k] if k > 0 else [x0]
    o = out.astype(np.float32)
    for sx in seams:
        lo, hi = max(sx - 3, 2), min(sx + 4, o.shape[1] - 2)
        o[:, lo:hi] = 0.5 * o[:, lo:hi] + 0.25 * o[:, lo - 2:hi - 2] + 0.25 * o[:, lo + 2:hi + 2]
    out = np.clip(o, 0, 255).astype(np.uint8)
    if axis == 0: out = out.transpose(1, 0, 2)
    return Image.fromarray(np.ascontiguousarray(out), "RGBA")

def clean(img, shadow_lift=False):
    """Edge clean-up: the art's outer 2 px carry a pale (pink after tinting) fringe on top edges and a dark rim below, so the
    outline is pulled in by 2 px and softened. `shadow_lift` brightens the red L's heavy notch shadow."""
    a = np.asarray(img).astype(np.float32); al = Image.fromarray((a[..., 3] > 128).astype(np.uint8) * 255)
    inner = al.filter(ImageFilter.MinFilter(5)); soft = inner.filter(ImageFilter.GaussianBlur(.7))
    if shadow_lift:
        hole = Image.fromarray((a[..., 3] < 128).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(14))
        k = np.clip(np.asarray(hole).astype(np.float32) / 255 * 2.4, 0, 1)[..., None]
        a[..., :3] = np.clip(a[..., :3] * (1 + .7 * k), 0, 255)
    if shadow_lift:   # the red L's bevel has a white rim on its top and left: pale pixels near the outline become plain plastic
        ring = (np.asarray(al.filter(ImageFilter.MinFilter(13))) == 0) & (a[..., 3] > 0)
        hsv = np.asarray(Image.fromarray(a[..., :3].astype(np.uint8)).convert("HSV")).astype(np.float32) / 255
        pale = ring & (hsv[..., 1] < .55)
        a[..., :3] = np.where(pale[..., None], np.array([226, 66, 70], np.float32) * (.82 + .3 * hsv[..., 2:3]), a[..., :3])
    a[..., 3] = np.asarray(soft)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def paint_out_cane(candy, plain):
    """The candy L's cane sits on its top-left studs: copy those studs from the plain yellow L (same corner)."""
    c = candy.copy(); c.paste(plain.crop((6, 6, 80, 98)), (6, 6)); return c

# colour of each native brick (median of its body), used to tint the masters
def plastic(img):
    a = np.asarray(img).astype(np.float32); m = (a[..., 3] > 240) & ((a[..., :3].max(2) - a[..., :3].min(2)) > 70)
    return a[m][:, :3]
def circ_hue_mean(h): return (np.angle(np.exp(2j * np.pi * h).mean()) / (2 * np.pi)) % 1

def tint(img, src_rgb, dst_rgb):
    """Turn a brick from one colour to another, keeping its light and shadow (outline, shine and studs stay)."""
    sh, ss, sv = colorsys.rgb_to_hsv(*(np.array(src_rgb) / 255)); dh, ds, dv = colorsys.rgb_to_hsv(*(np.array(dst_rgb) / 255))
    rgba = np.asarray(img).astype(np.float32); hsv = np.asarray(img.convert("RGB").convert("HSV")).astype(np.float32) / 255
    plastic_px = hsv[..., 1] > 0.3
    hsv[..., 0] = np.where(plastic_px, (hsv[..., 0] + (dh - sh)) % 1, hsv[..., 0])
    hsv[..., 1] = np.where(plastic_px, np.clip(hsv[..., 1] * (ds / ss), 0, 1), hsv[..., 1])
    hsv[..., 2] = np.where(plastic_px, np.clip(hsv[..., 2] * (dv / sv), 0, 1), hsv[..., 2])
    rgb = np.asarray(Image.fromarray((hsv * 255).astype(np.uint8), "HSV").convert("RGB"))
    return Image.fromarray(np.dstack([rgb, rgba[..., 3].astype(np.uint8)]), "RGBA")

def median_rgb(img): return np.median(plastic(img), axis=0)

def main():
    red_h2, red_v2, red_l = load("red_horizontal_block"), load("red_vertical_block"), load("red_l_block")
    yel_l, yel_cl = load("yellow_l_block"), load("yellow_candy_l_block")
    masters = {}
    masters["v2"] = red_v2
    masters["h2"] = red_h2
    masters["o"] = resize_studs(red_v2, 0, -2)
    masters["h3"] = resize_studs(red_h2, 1, 2)
    masters["v3"] = resize_studs(red_v2, 0, 2)
    masters["q"] = resize_studs(red_v2, 1, 2)
    masters["a"] = red_l; masters["b"] = ImageOps.mirror(red_l)
    # c, d (the notch at the bottom) come from the yellow candy L, tinted back to red so every colour starts from one master
    cl = paint_out_cane(yel_cl, yel_l)
    red_rgb, yel_rgb = median_rgb(red_h2), median_rgb(load("yellow_vertical_block"))
    masters["c"] = tint(cl, yel_rgb, red_rgb); masters["d"] = ImageOps.mirror(masters["c"])
    masters = {k: clean(v, shadow_lift=k in ("a", "b")) for k, v in masters.items()}
    natives = {"red": red_h2, "blue": load("blue_vertical_block"), "green": load("green_horizontal_block"),
               "yellow": load("yellow_vertical_block"), "purple": load("purple_candy_block")}
    targets = {k: median_rgb(v) for k, v in natives.items()}
    targets["wood"] = np.array([196, 134, 72.0])            # the plain wooden brick: warm tan
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.webp"): old.unlink()
    n = 0
    for colour, rgb in targets.items():
        for shape, im in masters.items():
            out = im if colour == "red" else tint(im, red_rgb, rgb)
            out.save(OUT / f"{colour}_{shape}.webp", "WEBP", quality=92, method=6); n += 1
    # rainbow: the hue sweeps across the brick, diagonal, so it reads as a rainbow whatever its shape
    for shape, im in masters.items():
        a = np.asarray(im.convert("RGB").convert("HSV")).astype(np.float32) / 255; h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]; sweep = ((xx / max(w, 1) + yy / max(h, 1)) / 2 * 0.9) % 1
        plastic_px = a[..., 1] > 0.3
        a[..., 0] = np.where(plastic_px, sweep, a[..., 0]); a[..., 1] = np.where(plastic_px, np.clip(a[..., 1] * 1.0, 0, 1), a[..., 1])
        rgb = np.asarray(Image.fromarray((a * 255).astype(np.uint8), "HSV").convert("RGB"))
        Image.fromarray(np.dstack([rgb, np.asarray(im)[..., 3]]), "RGBA").save(OUT / f"rainbow_{shape}.webp", "WEBP", quality=92, method=6); n += 1
    # white and black: single squares only (the game never uses them any larger)
    one = masters["o"]
    a = np.asarray(one).astype(np.float32); lum = (a[..., :3] * [.30, .59, .11]).sum(2) / 255; live = a[..., 3] > 200
    lo, hi = np.percentile(lum[live], 4), np.percentile(lum[live], 97); k = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)[..., None]
    for name, base, lo_k, span in (("white", (242, 240, 232), .62, .38), ("black", (62, 64, 76), .45, 1.1)):
        rgb = np.clip(np.array(base, np.float32) * (lo_k + span * k), 0, 255)
        Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA").save(OUT / f"{name}_o.webp", "WEBP", quality=92, method=6); n += 1
    print(n, "blocks written to", OUT.relative_to(ROOT))
    for k, v in targets.items(): print(k, np.round(v).astype(int))

if __name__ == "__main__":
    main()
