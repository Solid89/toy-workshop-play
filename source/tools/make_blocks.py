#!/usr/bin/env python3
"""Make the studded brick art in app/ui/blocks/ from the three pictures in design-assets/bricks/.
Run from source/:  python3 tools/make_blocks.py
- red_block_1024.png: one transparent red single brick. Every solid colour and every shape except the corner turns of wood/rainbow is made from it:
  it is cut in the gap between its studs, lengthened with plain plate (bars, square), corners are the square with one quarter taken away and the
  exposed edges copied from the bars; then recoloured to the palette below (hue, saturation and brightness of the whole brick matched to the hex).
- wood_sheet.png / rainbow_sheet.png: Kelly's own bricks, one of every shape on a sheet; cut apart by their transparency, no recolouring.
Prints a report: stud count and stud spacing for every brick, edge checks, and how far each solid colour is from its palette hex."""
import sys, colorsys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from sliceart import pieces

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "design-assets/bricks"
OUT = ROOT / "app/ui/blocks"
CELL = 192                      # pixels per cell for the solid colours (sheet bricks keep the size they came in)
PALETTE = {"red":"D52F29", "yellow":"F2CB22", "green":"2A954A", "blue":"1B6BAF", "purple":"7D3E90", "white":"EBE6DF", "black":"2B2E35"}
SPREAD = {"white":.55, "black":.35}      # how much of the shading is kept for the pale and the dark brick
SHAPES = {"o":["X"], "h2":["XX"], "v2":["X","X"], "h3":["XXX"], "v3":["X","X","X"], "q":["XX","XX"], "a":["X.","XX"], "b":[".X","XX"], "c":["XX","X."], "d":["XX",".X"], "x":[".X.","XXX",".X."], "t":["XXX",".X."], "i":[".X.","XXX"], "z":["XX.",".XX"], "s":[".XX","XX."]}
A_, B_ = .088, .912            # plate just after a cell's studs / just before them, as a share of one cell (the cut points)

def rgb_to_hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; mx = rgb.max(-1); mn = rgb.min(-1); d = mx-mn; m = d > 1e-9; dd = np.where(m, d, 1)
    h = np.where(mx == r, (g-b)/dd % 6, np.where(mx == g, (b-r)/dd+2, (r-g)/dd+4))/6 % 1
    return np.dstack([np.where(m, h, 0), np.where(mx > 0, d/np.where(mx > 0, mx, 1), 0), mx])
def hsv_to_rgb(hsv):
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; i = np.floor(h*6).astype(int) % 6; f = h*6-np.floor(h*6); p = v*(1-s); q = v*(1-f*s); t = v*(1-(1-f)*s)
    return np.dstack([np.choose(i, [v, q, p, p, t, v]), np.choose(i, [t, v, v, q, p, p]), np.choose(i, [p, p, t, v, v, q])])

def crop_body(im):
    a = np.array(im)[:, :, 3]; ys, xs = np.where(a > 128); return im.crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1))
def along(arr, n, axis):
    """Lengthen a one-cell brick to n cells along an axis: cut in the gap between its studs, keep the stud ends, join with plate that fades between the two."""
    if n == 1: return arr
    arr = np.moveaxis(arr, axis, 0); L = arr.shape[0]; f = lambda x: int(round(x*L)); half = f(.5); fill = f(1-(B_-A_)); parts = []
    for k in range(n):
        parts.append(arr[0:half] if k == 0 else arr[f(A_):half]); parts.append(arr[half:L] if k == n-1 else arr[half:f(B_)])
        if k < n-1:
            left = arr[f(B_)-3:f(B_)].mean(axis=0); right = arr[f(A_):f(A_)+3].mean(axis=0); t = np.linspace(0, 1, fill)[:, None, None]; parts.append(left[None]*(1-t)+right[None]*t)
    return np.moveaxis(np.concatenate(parts, axis=0), 0, axis)
def bar(a, w, h): return along(along(a, w, 1), h, 0)
def corner(a, mask):
    """An L: the 2x2 square with the missing quarter cleared; the two cells beside it get their exposed edge from a bar."""
    B = a.shape[0]; Q = bar(a, 2, 2); V = bar(a, 1, 2); H = bar(a, 2, 1); my, mx = [(y, x) for y in range(2) for x in range(2) if mask[y][x] == "."][0]
    h = B//2; Q[my*B:(my+1)*B, mx*B:(mx+1)*B] = 0
    cx, cy = 1-mx, my                                    # beside it, across: exposes the side that faces the hole
    if cx == 0: Q[cy*B:(cy+1)*B, h:B] = V[cy*B:(cy+1)*B, h:B]
    else: Q[cy*B:(cy+1)*B, B:B+h] = V[cy*B:(cy+1)*B, 0:h]
    cx, cy = mx, 1-my                                    # beside it, above or below
    if cy == 0: Q[h:B, cx*B:(cx+1)*B] = H[h:B, cx*B:(cx+1)*B]
    else: Q[B:B+h, cx*B:(cx+1)*B] = H[0:h, cx*B:(cx+1)*B]
    return Q
def plus(a):
    """The cross: the 3x3 square with its four corners cleared; each arm cell gets the brick's own edge (a half cell strip of the single) on every side that faces a cleared corner."""
    B = a.shape[0]; h = B//2; Q = bar(a, 3, 3); mask = SHAPES["x"]; has = lambda x, y: 0 <= x < 3 and 0 <= y < 3 and mask[y][x] == "X"
    for y in range(3):
        for x in range(3):
            if mask[y][x] == "X": continue
            Q[y*B:(y+1)*B, x*B:(x+1)*B] = 0
    e = int(.12*B)                                           # the single's own bevel at its ends must not be copied where the arm joins the centre
    for y in range(3):
        for x in range(3):
            if mask[y][x] != "X": continue
            y0, x0 = y*B, x*B; r0, r1 = (e if has(x, y-1) else 0), (e if has(x, y+1) else 0); c0, c1 = (e if has(x-1, y) else 0), (e if has(x+1, y) else 0)
            if not has(x-1, y): Q[y0+r0:y0+B-r1, x0:x0+h] = a[r0:B-r1, :h]
            if not has(x+1, y): Q[y0+r0:y0+B-r1, x0+B-h:x0+B] = a[r0:B-r1, B-h:]
            if not has(x, y-1): Q[y0:y0+h, x0+c0:x0+B-c1] = a[:h, c0:B-c1]
            if not has(x, y+1): Q[y0+B-h:y0+B, x0+c0:x0+B-c1] = a[B-h:, c0:B-c1]
    return Q
def carve(Q, mask, B, strip):
    """T, I, Z and S: a plain rectangle of cells with the missing cells cleared; every cell that now faces a cleared cell gets the brick's own edge there (strip(side, x, y, a, b) is a half-cell strip, trimmed by e = .12 B where it meets a neighbour so the single's bevel ends are not copied into the join)."""
    h = B//2; e = int(.12*B); rows, cols = len(mask), len(mask[0]); inside = lambda x, y: 0 <= x < cols and 0 <= y < rows; has = lambda x, y: inside(x, y) and mask[y][x] == "X"
    Q = Q.copy()
    for y in range(rows):
        for x in range(cols):
            if mask[y][x] != "X": Q[y*B:(y+1)*B, x*B:(x+1)*B] = 0
    for y in range(rows):
        for x in range(cols):
            if mask[y][x] != "X": continue
            y0, x0 = y*B, x*B; r0, r1 = (e if has(x, y-1) else 0), (e if has(x, y+1) else 0); c0, c1 = (e if has(x-1, y) else 0), (e if has(x+1, y) else 0)
            if inside(x-1, y) and not has(x-1, y): Q[y0+r0:y0+B-r1, x0:x0+h] = strip("left", x, y, r0, B-r1)
            if inside(x+1, y) and not has(x+1, y): Q[y0+r0:y0+B-r1, x0+B-h:x0+B] = strip("right", x, y, r0, B-r1)
            if inside(x, y-1) and not has(x, y-1): Q[y0:y0+h, x0+c0:x0+B-c1] = strip("top", x, y, c0, B-c1)
            if inside(x, y+1) and not has(x, y+1): Q[y0+B-h:y0+B, x0+c0:x0+B-c1] = strip("bottom", x, y, c0, B-c1)
    return Q
def from_single(a):
    B = a.shape[0]; h = B//2
    def strip(side, x, y, lo, hi):
        return {"left": a[lo:hi, :h], "right": a[lo:hi, B-h:], "top": a[:h, lo:hi], "bottom": a[B-h:, lo:hi]}[side]
    return strip
def from_bar(bar3):
    """For wood and rainbow: the strips come from Kelly's own 3 cell bar, from the cell in the same column."""
    B = bar3.shape[0]; h = B//2
    def strip(side, x, y, lo, hi):
        if side == "left": return bar3[lo:hi, :h]
        if side == "right": return bar3[lo:hi, 3*B-h:]
        c = bar3[:, x*B:(x+1)*B]; return c[:h, lo:hi] if side == "top" else c[B-h:, lo:hi]
    return strip
def rainbow_shapes():
    """Rainbow T, I, Z, S: Kelly's rainbow bands run along x+y (45 degrees); the colour at each x+y is read from her plus, and laid over the shading of the red brick of the same shape, so the bands carry on unbroken over the whole piece."""
    import colorsys
    plus_ = np.array(Image.open(OUT/"rainbow_x.webp").convert("RGBA")).astype(float); H, W = plus_.shape[:2]; rgb = plus_[..., :3]/255
    mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx-mn)/np.maximum(mx, 1e-3); ok = (plus_[..., 3] > 250) & (sat > .35) & (mx > .45)
    ys, xs = np.mgrid[0:H, 0:W]; u = (xs+ys)[ok]; col = plus_[..., :3][ok]; top = W+H
    table = np.full((top, 3), np.nan)
    for k in range(top):
        sel = np.abs(u-k) <= 2
        if sel.sum() > 6: table[k] = np.median(col[sel], axis=0)
    idx = np.arange(top); good = ~np.isnan(table[:, 0])
    for c in range(3): table[:, c] = np.interp(idx, idx[good], table[good, c])
    src = Image.open(SRC/"red_block_1024.png").convert("RGBA"); base = solid_shapes(src)
    for n in "tizs":
        mask = SHAPES[n]; img = shrink(to_img(base[n]), (len(mask[0]), len(mask))).resize((309, 206), Image.LANCZOS); a = np.array(img).astype(float)
        m = a[..., 3] > 250; v = a[..., :3].max(-1)/255; v = v/max(v[m].mean(), 1e-3)
        yy, xx = np.mgrid[0:206, 0:309]; lut = table[np.clip(xx+yy, 0, top-1)]
        out = np.dstack([np.clip(lut*v[..., None]**1.0, 0, 255), a[..., 3]]); to_img(out).save(OUT/f"rainbow_{n}.webp", "WEBP", quality=92, method=6)
def solid_shapes(src):
    a = np.array(crop_body(src)).astype(float); out = {}
    for n, mask in SHAPES.items():
        w, h = len(mask[0]), len(mask)
        out[n] = plus(a) if n == "x" else corner(a, mask) if n in "abcd" else carve(bar(a, w, h), mask, a.shape[0], from_single(a)) if n in "tizs" else bar(a, w, h)
    return out
def exact(im, mask):
    """Kelly's own bars come out a few pixels short of N:1. Cut between two studs and widen the plate there (a band of plain plate stretched) until the length is exactly N cells."""
    w, h = len(mask[0]), len(mask)
    if w*h < 2 or (w > 1 and h > 1): return im
    a = np.array(im); axis = 1 if w > 1 else 0; n = max(w, h); cell = a.shape[1-axis]; want = n*cell; have = a.shape[axis]
    if have >= want: return im
    a = np.moveaxis(a, axis, 0); cut = int(round(have/n))             # the boundary between the first two cells: plain plate, no stud
    lo, hi = cut-int(.07*cell), cut+int(.07*cell); band = Image.fromarray(np.moveaxis(a[lo:hi], 0, 0)).resize((a.shape[1], (hi-lo)+(want-have)), Image.LANCZOS) if False else None
    strip = np.array(Image.fromarray(a[lo:hi].swapaxes(0, 1) if False else a[lo:hi]).resize((a.shape[1], hi-lo+(want-have)), Image.LANCZOS))
    out = np.concatenate([a[:lo], strip, a[hi:]], axis=0)
    return Image.fromarray(np.moveaxis(out, 0, axis))
def to_img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def mean_rgb(arr): m = arr[..., 3] > 250; return arr[..., :3][m].mean(axis=0)/255
def recolor(a, hexv, spread=1.0):
    """Hue, saturation and brightness of the whole brick are moved to the hex; the shading and shine of the original are kept."""
    rgb = a[..., :3]/255; hsv = rgb_to_hsv(rgb); m = a[..., 3] > 250; tr, tg, tb = (int(hexv[i:i+2], 16)/255 for i in (0, 2, 4)); th, ts, tv = colorsys.rgb_to_hsv(tr, tg, tb)
    sm, vm = hsv[..., 1][m].mean(), hsv[..., 2][m].mean(); sk, vo = ts/max(sm, 1e-3), 0.0
    for _ in range(12):
        out = np.dstack([np.full_like(hsv[..., 0], th), np.clip(hsv[..., 1]*sk, 0, 1), np.clip(tv+vo+(hsv[..., 2]-vm)*spread, 0, 1)])
        got = colorsys.rgb_to_hsv(*mean_rgb(np.dstack([hsv_to_rgb(out)*255, a[..., 3]])))
        sk *= ts/max(got[1], 1e-3); vo += tv-got[2]
    res = np.dstack([hsv_to_rgb(out)*255, a[..., 3]])
    return res, mean_rgb(res)
def shrink(img, cells):
    """To CELL pixels a cell, in premultiplied alpha so the soft edge keeps no fringe."""
    k = CELL/(img.width/cells[0]); size = (round(img.width*k), round(img.height*k))
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")

def stud_check(img, mask):
    """Find the studs by template matching: the first stud of the brick (at its nominal place) is the template; every place it matches is a stud."""
    import cv2
    g = np.array(img.convert("RGBA")).astype(np.float32); lum = g[..., :3].mean(-1).astype(np.float32); cw = img.width/len(mask[0])
    cy, cx = [(y, x) for y, row in enumerate(mask) for x, c in enumerate(row) if c == "X"][0]; r = int(.17*cw)
    px, py = int((cx+.268)*cw), int((cy+.268)*cw); tpl = lum[py-r:py+r, px-r:px+r]
    res = cv2.matchTemplate(lum, tpl, cv2.TM_CCOEFF_NORMED); peaks = []
    while True:
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx < .6 or len(peaks) > 80: break
        x, y = loc; peaks.append((x+r, y+r)); res[max(0, y-int(r*.9)):y+int(r*.9)+1, max(0, x-int(r*.9)):x+int(r*.9)+1] = -1
    return peaks, cw
def expected(mask):
    return sum(2*2 for row in mask for c in row if c == "X")

def main():
    OUT.mkdir(parents=True, exist_ok=True); report = []
    src = Image.open(SRC/"red_block_1024.png").convert("RGBA"); base = solid_shapes(src)
    for color, hexv in PALETTE.items():
        for n, a in base.items():
            if color in ("white", "black") and n != "o": continue
            res, got = recolor(a, hexv, SPREAD.get(color, 1.0)); mask = SHAPES[n]; img = shrink(to_img(res), (len(mask[0]), len(mask)))
            img.save(OUT/f"{color}_{n}.webp", "WEBP", quality=92, method=6, lossless=False)
        report.append(f"{color}: palette #{hexv}, brick average #{''.join('%02X' % round(v*255) for v in got)}")
    for name in ("wood", "rainbow"):
        sheet = Image.open(SRC/f"{name}_sheet.png").convert("RGBA"); bx = pieces(sheet, 900, 6); ids = ["o", "h2", "h3", "q", "v2", "v3", "x", "c", "d", "a", "b"]
        assert len(bx) == 11, (name, len(bx))
        for i, b in zip(ids, bx):
            im = sheet.crop(b)
            im = exact(crop_body(im), SHAPES[i]); mask = SHAPES[i]; cells = (len(mask[0]), len(mask))
            ar = im.width/im.height; want = cells[0]/cells[1]
            if abs(ar/want-1) > .05: report.append(f"FAIL {name}_{i}: shape {im.size} is not {cells[0]}x{cells[1]} cells")
            if i in "abcdx":
                a = np.array(im)[..., 3]; ch, cw_ = a.shape[0]/len(mask), a.shape[1]/len(mask[0])
                q = [["X" if a[int((y+.5)*ch), int((x+.5)*cw_)] > 128 else "." for x in range(len(mask[0]))] for y in range(len(mask))]
                if q != [list(r) for r in mask]: report.append(f"FAIL {name}_{i}: outline does not match the {mask} shape")
            if i == "x": im = im.resize((309, 309), Image.LANCZOS)      # the sheet plus is 2-3% short of 3x3 cells; no clean place to cut it, so it is stretched that little
            im.save(OUT/f"{name}_{i}.webp", "WEBP", quality=92, method=6)
    for name in ("wood", "rainbow"):          # T, I, Z and S: Kelly's own 3 cell bar stacked into 3x2 cells, the missing cells cleared and given the bar's own edges
        h3 = np.array(Image.open(OUT/f"{name}_h3.webp").convert("RGBA")).astype(float); B = h3.shape[0]
        Q = np.concatenate([h3, along(h3.swapaxes(0, 1), 1, 0).swapaxes(0, 1)], axis=0) if False else np.concatenate([h3, h3], axis=0)
        for n in "tizs":
            mask = SHAPES[n]; res = carve(Q, mask, B, from_bar(h3)); to_img(res).save(OUT/f"{name}_{n}.webp", "WEBP", quality=92, method=6)
    for color in list(PALETTE)+["wood", "rainbow"]:
        for n, mask in SHAPES.items():
            p = OUT/f"{color}_{n}.webp"
            if not p.exists(): continue
            im = Image.open(p).convert("RGBA"); cells = (len(mask[0]), len(mask)); peaks, cw = stud_check(im, mask); want = expected(mask)
            # spacing: every stud should sit on its nominal place within the cell (.268 / .732 along both ways, from the brick's own corner)
            dev = 0
            nom = [((cx+t)*cw, (cy+u)*cw) for cy, row in enumerate(mask) for cx, c in enumerate(row) if c == "X" for t in (.268, .732) for u in (.268, .732)]
            for (x, y) in peaks: dev = max(dev, min(np.hypot(x-nx, y-ny) for nx, ny in nom))
            a = np.array(im)[..., 3]; edge = ((a > 0) & (a < 255)).sum()/max(1, (a > 0).sum())
            flag = "" if len(peaks) == want and dev < .08*cw else "  <-- CHECK"
            report.append(f"{color}_{n}: {im.size[0]}x{im.size[1]}, studs {len(peaks)}/{want}, furthest stud {dev/cw:.3f} cell off its place, soft edge {edge:.3f}{flag}")
    print("\n".join(report))
if __name__ == "__main__":
    import sys
    rainbow_shapes() if sys.argv[1:] == ["rainbow"] else (main(), rainbow_shapes())
