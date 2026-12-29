"""Shared helpers for cutting the design sheets (art on white) into transparent pieces.
cutout(): white background -> transparent, keeping cream/white parts inside the art.
pieces(): finds the separate objects on a sheet, in reading order."""
import numpy as np
from PIL import Image, ImageFilter

def cutout(img, near=246, soft=18, shadow=False):
    """Flood the white that touches the edge, feather the edge, and un-mix the white fringe."""
    rgb = np.asarray(img.convert("RGB")).astype(np.int16)
    h, w, _ = rgb.shape
    white = rgb.min(axis=2) >= near - soft            # candidates for background
    if shadow:   # sheets with a soft grey drop shadow under each piece: light, colourless pixels are shadow too
        white |= (rgb.min(axis=2) >= 170) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 22)
    bg = np.zeros((h, w), bool)
    stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    while stack:
        y, x = stack.pop()
        if y < 0 or x < 0 or y >= h or x >= w or bg[y, x] or not white[y, x]:
            continue
        bg[y, x] = True
        stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    # alpha: 0 in background, ramps up with distance from white within 3 px of the edge
    edge = np.asarray(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    dist = 255 - rgb.min(axis=2)                       # how far from white
    alpha = np.where(bg, 0, 255).astype(np.float32)
    ramp = np.clip(dist / 40.0, 0, 1) * 255
    alpha = np.where(edge & ~bg, np.minimum(255, ramp + 90), alpha)
    out = np.dstack([rgb.astype(np.float32), alpha])
    a = np.maximum(alpha, 1) / 255.0
    for c in range(3):                                  # remove the white that bled into edge pixels
        mixed = (rgb[..., c] - 255 * (1 - a)) / a
        out[..., c] = np.where(edge & ~bg, np.clip(mixed, 0, 255), rgb[..., c])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

def pieces(rgba, min_area=900, gap=6):
    """Bounding boxes of separate objects (alpha > 40), reading order: rows of similar height, left to right."""
    a = np.asarray(rgba)[..., 3] > 40
    small = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(gap * 2 + 1))) > 0
    h, w = small.shape
    seen = np.zeros_like(small)
    boxes = []
    for y0 in range(0, h, 2):
        for x0 in range(0, w, 2):
            if not small[y0, x0] or seen[y0, x0]:
                continue
            stack, xs, ys = [(y0, x0)], [], []
            while stack:
                y, x = stack.pop()
                if y < 0 or x < 0 or y >= h or x >= w or seen[y, x] or not small[y, x]:
                    continue
                seen[y, x] = True; xs.append(x); ys.append(y)
                stack += [(y + 2, x), (y - 2, x), (y, x + 2), (y, x - 2)]
            if len(xs) * 4 >= min_area:
                boxes.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1))
    # reading order: group by the middle of each box
    boxes.sort(key=lambda b: ((b[1] + b[3]) // 2))
    rows, cur = [], []
    for b in boxes:
        if cur and (b[1] + b[3]) / 2 - sum((c[1] + c[3]) / 2 for c in cur) / len(cur) > 0.35 * (b[3] - b[1] + 40):
            rows.append(cur); cur = []
        cur.append(b)
    if cur: rows.append(cur)
    return [b for r in rows for b in sorted(r, key=lambda b: b[0])]

def crop_tight(rgba, box, pad=2):
    x0, y0, x1, y1 = box
    piece = rgba.crop((max(0, x0 - pad), max(0, y0 - pad), min(rgba.width, x1 + pad), min(rgba.height, y1 + pad)))
    bb = piece.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return piece.crop(bb) if bb else piece
