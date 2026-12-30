#!/usr/bin/env python3
"""Bottom row of the main page: the clean tile of the side buttons (art/tile.webp, the one the daily gift sits on) with each
icon cut out of the old button pictures and set on it. Writes ui/main/btn_{daily,events,shop,achievements}_blank.webp
(no lettering; the game prints the words). Daily is the bare tile: its clipboard is the separate piece btn_daily_clip.
Run from source/:  python3 tools/bottom_buttons.py"""
import numpy as np, cv2
from pathlib import Path
from PIL import Image

APP = Path(__file__).resolve().parent.parent / "app"
SRC = APP.parent.parent / "design-assets/main-buttons-old"   # the old button pictures (tile + icon, lettering rubbed out), kept so this can be run again

def icon_cut(src):
    """The icon on a teal tile: pixels that differ from that row's plain tile colour, the biggest connected piece (plus what touches it)."""
    a = np.array(src.convert("RGBA")).astype(np.float32); h, w = a.shape[:2]; rgb = a[..., :3]
    ref = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        side = np.concatenate([rgb[y, int(w * .10):int(w * .17)], rgb[y, int(w * .83):int(w * .90)]]); ref[y] = np.median(side, axis=0)
    d = np.abs(rgb - ref).max(-1)
    m = ((d > 38) & (a[..., 3] > 200)).astype(np.uint8)
    m[:int(h * .06)] = 0; m[int(h * .79):] = 0;   # the lettering starts below this row
    m[:, :int(w * .09)] = 0; m[:, int(w * .91):] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); x0, y0, bw, bh = st[big, :4]
    keep = np.zeros_like(m)
    for i in range(1, n):                                    # the biggest piece and anything that sits inside or beside it (a window, a star)
        x, y, ww, hh, ar = st[i]
        if i == big or (ar >= 25 and x >= x0 - 6 and y >= y0 - 6 and x + ww <= x0 + bw + 6 and y + hh <= y0 + bh): keep[lab == i] = 1
    # fill enclosed holes (the green door)
    ff = np.pad(1 - keep, 1, constant_values=1).astype(np.uint8); msk = np.zeros((h + 4, w + 4), np.uint8); cv2.floodFill(ff, msk, (0, 0), 2)
    keep = (ff[1:-1, 1:-1] != 2).astype(np.uint8)
    keep = cv2.erode(keep, np.ones((3, 3), np.uint8), iterations=0)
    alpha = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .8)
    out = a.copy(); out[..., 3] = alpha * 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")

def main():
    tile = Image.open(APP / "art/tile.webp").convert("RGBA")
    for name in ("daily", "events", "shop", "achievements"):
        old = Image.open(SRC / f"btn_{name}.webp").convert("RGBA")
        base = tile.resize(old.size, Image.LANCZOS)
        if name != "daily":
            base.alpha_composite(icon_cut(old))
        base.save(APP / f"ui/main/btn_{name}_blank.webp", "WEBP", quality=92, method=6)
        print(name, old.size)

if __name__ == "__main__": main()
