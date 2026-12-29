#!/usr/bin/env python3
"""Cut the design sheets in design-assets/ into transparent WebP pieces under app/ui/.
Run from source/:  python3 tools/slice_ui.py
Sheets are art on white (ChatGPT sheets); the two zips from gameplay-and-perimeter are already transparent.
Uploaded files keep photo names, so each sheet is found by the first 8 characters of its name
(the commit descriptions in design-assets/ say which is which). Pieces are listed in reading order."""
import glob, shutil, sys, zipfile, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from sliceart import cutout, pieces, crop_tight

ROOT = Path(__file__).resolve().parent.parent
DA = ROOT.parent / "design-assets"
OUT = ROOT / "app/ui"
MAX = 512   # longest side kept for sheet pieces; the game draws them smaller than this

def sheet(folder, prefix):
    return glob.glob(str(DA / folder / (prefix + "*")))[0]

def save(img, group, name, cap=MAX):
    if max(img.size) > cap:
        s = cap / max(img.size)
        img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    p = OUT / group / f"{name}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p, "WEBP", quality=90, method=6)
    return p

def holes_clear(img):
    """Pure-white holes inside a piece (the winding key) become transparent."""
    a = np.asarray(img).copy().astype(np.int32)
    sat = a[..., :3].max(axis=2) - a[..., :3].min(axis=2)          # gold is strongly coloured, the hole is grey-white
    a[..., 3] = np.minimum(a[..., 3], np.clip((sat - 14) * 255 // 60, 0, 255))
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def whites_clear(img):
    """Grey-white gaps trapped between legs/arms (the flood from the edge cannot reach them) become transparent."""
    a = np.asarray(img).copy()
    rgb = a[..., :3].astype(np.int16)
    a[(rgb.min(axis=2) >= 236) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 14), 3] = 0
    return Image.fromarray(a, "RGBA")

def keep_largest(img):
    """Clear every separate speck or stray line: only the largest connected object (alpha > 40) stays."""
    from collections import deque
    a = np.asarray(img).copy(); m = a[..., 3] > 40; h, w = m.shape
    seen = np.zeros_like(m); best = []
    for y0 in range(h):
        for x0 in range(w):
            if not m[y0, x0] or seen[y0, x0]: continue
            comp, q = [], deque([(y0, x0)]); seen[y0, x0] = True
            while q:
                y, x = q.popleft(); comp.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not seen[yy, xx]:
                            seen[yy, xx] = True; q.append((yy, xx))
            if len(comp) > len(best): best = comp
    keep = np.zeros_like(m)
    for y, x in best: keep[y, x] = True
    keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0   # keep the soft rim too
    a[..., 3] = np.where(keep, a[..., 3], 0)
    out = Image.fromarray(a, "RGBA"); return out.crop(out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())

def cut(folder, prefix, names, gap=6, merge=(), clear_holes=False, white_gaps=False, one=False, shadow=False):
    rg = cutout(Image.open(sheet(folder, prefix)), shadow=shadow)
    bx = pieces(rg, 900, gap)
    for a, b in merge:                       # glue a stray bit (a snowy chimney) to its building
        bx[b] = (min(bx[a][0], bx[b][0]), min(bx[a][1], bx[b][1]), max(bx[a][2], bx[b][2]), max(bx[a][3], bx[b][3]))
    bx = [b for i, b in enumerate(bx) if i not in {m[0] for m in merge}]
    if len(bx) != len(names):
        sys.exit(f"{prefix}: expected {len(names)} pieces, found {len(bx)}")
    def one_piece(b):
        im = crop_tight(rg, b)
        if clear_holes: im = holes_clear(im)
        if white_gaps: im = whites_clear(im)
        return keep_largest(im) if one else im
    return {n: one_piece(b) for n, b in zip(names, bx)}

def blank(img, box, edge=0.08, thr=48, base_cols=None):
    """Erase baked-in lettering so code can draw live text. box = (x0, y0, x1, y1) as fractions of the piece.
    Each row's plain colour is read from the first and last `edge` of the box (where there is no lettering);
    any pixel in the row that differs from it (letters and their bevel shadow, grown by 3 px) is repainted with it."""
    from PIL import ImageFilter
    a = np.asarray(img).copy(); h, w = a.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    reg = a[y0:y1, x0:x1].astype(np.int16); rw = reg.shape[1]; k = max(3, int(rw * edge))
    live = reg[..., 3] > 200
    base = np.zeros((reg.shape[0], 3), np.int16); have = np.zeros(reg.shape[0], bool)
    for y in range(reg.shape[0]):
        if base_cols:    # read the row colour from a letter-free strip elsewhere in the piece
            c0, c1 = int(base_cols[0] * w), int(base_cols[1] * w)
            side = a[y0 + y, c0:c1][a[y0 + y, c0:c1, 3] > 200].astype(np.int16)
        else:
            side = np.concatenate([reg[y, :k][live[y, :k]], reg[y, rw - k:][live[y, rw - k:]]])
        if len(side) >= 4:
            base[y] = np.median(side[:, :3], axis=0); have[y] = True
        elif y and have[y - 1]:
            base[y] = base[y - 1]; have[y] = True
    diff = np.abs(reg[..., :3] - base[:, None, :]).sum(axis=2)
    m = (diff > thr) & live & have[:, None]
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    m &= live
    reg[..., :3] = np.where(m[..., None], base[:, None, :], reg[..., :3])
    a[y0:y1, x0:x1] = reg.astype(np.uint8)
    return Image.fromarray(a, "RGBA")

def plain_middle(img, left, right, src):
    """Pills and plaques: keep the two end caps, and repaint everything between them by repeating a thin
    letter-free strip (src = x range as fractions, mirrored back and forth so no seam shows)."""
    a = np.asarray(img).copy(); h, w = a.shape[:2]
    l, r, s0, s1 = int(left * w), int(right * w), int(src[0] * w), int(src[1] * w)
    strip = a[:, s0:s1]; n = strip.shape[1]
    for x in range(l, r):
        i = (x - l) % (2 * n); i = i if i < n else 2 * n - 1 - i
        a[:, x] = strip[:, i]
    return Image.fromarray(a, "RGBA")

def recolor(img, mode):
    """White or black plastic from any studded block: keep the shading, swap the colour."""
    a = np.asarray(img).astype(np.float32); lum = (a[..., :3] * [.30, .59, .11]).sum(2) / 255
    live = a[..., 3] > 200
    lo, hi = np.percentile(lum[live], 4), np.percentile(lum[live], 97)
    k = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    if mode == "white":
        out = np.array([240, 238, 230], np.float32) * (0.62 + 0.38 * k[..., None])
    else:
        out = np.array([44, 46, 56], np.float32) * (0.45 + 1.25 * k[..., None])
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), a[..., 3]]).astype(np.uint8), "RGBA")

def grid_cut(folder, prefix, rows, per_row, gap=3):
    """A sheet laid out as rows x columns: returns pieces row-major regardless of piece height."""
    rg = cutout(Image.open(sheet(folder, prefix))); bx = pieces(rg, 900, gap)
    H = rg.height; bands = [[] for _ in range(rows)]
    for b in bx:
        bands[min(rows - 1, int((b[1] + b[3]) / 2 / H * rows))].append(b)
    ok = all(len(r) == per_row for r in bands)
    if not ok:
        sys.exit(f"{prefix}: row counts {[len(r) for r in bands]}, expected {per_row} each")
    return [[crop_tight(rg, b) for b in sorted(r, key=lambda b: b[0])] for r in bands]

def orange_glow(img):
    """Pale pixels in the outer 14 px of a piece (its glow, cut from a light page) become a soft orange, so no state looks whitish."""
    a = np.asarray(img.convert("RGBA")).copy(); inner = np.asarray(Image.fromarray(((a[..., 3] > 128) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(29))) > 0
    pale = (a[..., 3] > 0) & ~inner & (a[..., 2] > 100)
    a[..., 0][pale], a[..., 1][pale], a[..., 2][pale] = 255, 150, 40; a[..., 3][pale] = (a[..., 3][pale] * .55).astype(np.uint8)
    return Image.fromarray(a, "RGBA")

STORE_MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
def store_sheets():
    """The twelve store asset sheets: January is in screen-reimagining, the rest are in the two seasonal zips."""
    out = {"jan": sheet("screen-reimagining", "50B59259")}
    tmp = Path(tempfile.mkdtemp())
    for z in glob.glob(str(DA / "seasonal-stores" / "*.zip")):
        zipfile.ZipFile(z).extractall(tmp)
    for i, name in enumerate(["February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1):
        out[STORE_MONTHS[i]] = str(next(tmp.rglob(f"Toy_Workshop_{name}_Asset_Sheet.png")))
    return out

def store_month(path):
    """What changes from month to month on the store sheets (every sheet has the same rows): the nameplate, the robot at the counter, the featured display,
    the round token, and the colour of the quilted tile. The rest of the layout is the same every month."""
    rg = cutout(Image.open(path), shadow=False); W, H = rg.size
    def band(y0, y1, expect):
        part = rg.crop((0, int(H*y0), W, int(H*y1)))
        for gap in (3, 2, 1, 0):                      # pieces that touch are told apart by a closer look
            bx = pieces(part, 900, gap); top = max((b[2]-b[0])*(b[3]-b[1]) for b in bx)
            bx = sorted((b for b in bx if (b[2]-b[0])*(b[3]-b[1]) > top*.12), key=lambda b: b[0])
            if len(bx) >= expect: break
        return part, bx
    got = {}
    part, bx = band(.03, .17, 4); got["nameplate"] = crop_tight(part, bx[0])
    part, bx = band(.20, .36, 4); got["counter"] = crop_tight(part, bx[0]); got["display"] = crop_tight(part, bx[-1])
    part, bx = band(.40, .56, 4); got["token"] = crop_tight(part, bx[1])
    part, bx = band(.58, .72, 4); got["tile"] = crop_tight(part, bx[-1])
    return got

def main():
    count = 0
    def put(group, pieces_):
        nonlocal count
        for n, im in pieces_.items():
            save(im, group, n); count += 1

    # main page: bottom buttons, PLAY plates, top bar, progress tracks
    put("main", cut("main-page-redesign", "15401F4E", ["btn_daily", "btn_events", "btn_shop", "btn_achievements", "play_hard", "play"]))
    put("main", cut("main-page-redesign", "896C8692", ["profile_frame", "settings_round", "title_plaque", "coin_pill", "coin", "gift", "bar_progress", "bar_empty"]))
    # map: robot in cart, empty cart, station, standing robot, node states, hard badge
    put("map", cut("main-page-redesign", "8DB3985F", ["cart_robot", "cart_empty", "station_start", "robot_stand", "node_done", "node_locked", "node_hard_11", "badge_hard"], shadow=True))
    put("map", cut("final-fixes", "ADF52C64", ["node_0", "node_1", "node_2", "node_3", "node_current", "node_locked_round", "node_hard", "node_crown", "node_bonus"], gap=1, one=True, shadow=True))
    # the stations sheet has a stray chimney piece first; cut with it merged into the snowy station
    # the stations sheet has the snowy station's chimney top as a separate speck: cut it, then glue chimney (3) to snow (2)
    rg = cutout(Image.open(sheet("final-fixes", "618D3A09")), shadow=True); bx = pieces(rg, 900, 1)
    assert len(bx) == 7, len(bx)
    bx[2] = (min(bx[2][0], bx[3][0]), min(bx[2][1], bx[3][1]), max(bx[2][2], bx[3][2]), max(bx[2][3], bx[3][3])); del bx[3]
    snowy = crop_tight(cutout(Image.open(sheet("final-fixes", "618D3A09"))), bx[2])    # snow is white: cut it without the shadow rule
    st = {n: crop_tight(rg, b) for n, b in zip(["station_workshop", "station_candy", "station_snow", "station_harbor", "station_observatory", "station_steamworks"], bx)}
    st["station_snow"] = snowy
    put("map", st)
    put("placards", cut("final-fixes", "B33B34FC", ["normal", "hard", "super_hard", "bonus"], gap=1, shadow=True))
    # badges and states
    put("badges", cut("gap-assets", "21F691C4", ["check", "ribbon", "lock", "burst", "tag", "stopwatch", "heart_full", "heart_pair", "coin_one", "coin_stack", "coin_pile", "gem", "key", "ticket", "trophy_gold", "trophy_silver", "trophy_bronze", "medal_gold", "medal_silver", "medal_bronze", "laurel", "crown_seal", "flame", "snowflake"], gap=2))
    # robot rig (separate parts) and poses
    put("robot", cut("robot-animation", "C190BCD0", ["head_front", "head_tilt_l", "head_tilt_r", "torso", "arm_bent", "arm_fist"], white_gaps=True))
    put("robot", cut("robot-animation", "D60A9221", ["pose_idle", "pose_peek", "pose_cheer", "pose_fist", "pose_wave", "pose_dance", "pose_worried", "pose_scared", "pose_sad", "pose_point", "pose_climb", "pose_run"], white_gaps=True))
    put("robot", cut("robot-animation", "E3815E03", ["arm_bent2", "arm_fist2", "hand_open", "fist", "leg_a", "leg_b"], white_gaps=True))
    keys = cut("robot-animation", "EC2FC4C6", [f"key_{i}" for i in range(8)], gap=2, clear_holes=True)
    put("robot", keys)
    # block set: 6 colours x 8 shapes (stitched look), and the special blocks (ice, candy, star crate, icons)
    shapes = ["o", "h2", "v2", "a", "t", "q", "h3", "h4"]
    for colour, row in zip(["red", "blue", "green", "yellow", "purple", "orange"], grid_cut("gap-assets", "0D3A1CC3", 6, 8)):
        put("blocks_stitched", {f"{colour}_{sh}": im for sh, im in zip(shapes, row)})
    specials = ["ice_cube", "ice_shards", "ice_gem", "candy_red", "candy_green", "candy_pink", "crate_star",
                "heart", "gear", "gift", "stone", "bulb", "lock", "bomb", "rainbow"]
    sp = cut("gap-assets", "E5CACF3D", specials, gap=1)
    put("special", sp)
    # transparent zips: block art, HUD, gates, perimeter (iPad and iPhone)
    with tempfile.TemporaryDirectory() as tmp:
        for z, sub in (("E138A0E3", "hud"), ("2DA5EBDF", "perimeter")):
            zf = zipfile.ZipFile(sheet("gameplay-and-perimeter", z))
            zf.extractall(tmp)
        for f in sorted(Path(tmp).rglob("*.png")):
            if f.parent.name in ("iPad", "iPhone"):
                put("perimeter_" + f.parent.name.lower(), {f.stem: Image.open(f).convert("RGBA")})
            else:
                put("gameplay", {f.stem: Image.open(f).convert("RGBA")})
    # white and black plastic for the crowded boards, made from the studded art
    for src in ("yellow_vertical_block", "yellow_l_block", "red_horizontal_block", "red_vertical_block"):
        im = Image.open(OUT / "gameplay" / f"{src}.webp").convert("RGBA")
        for mode in ("white", "black"):
            save(recolor(im, mode), "gameplay_bw", f"{mode}_{src.split('_', 1)[1]}_from_{src.split('_')[0]}", 1024); count += 1
    # popups (assembly Batch 4): panels, plaques, cream cards, buttons, toggles, tray and item icons from the screen-reimagining sheets
    pop = {}
    pop.update({"set_" + n: im for n, im in cut("screen-reimagining", "9B4160D1", ["panel_scallop", "plaque_cloud", "gear", "card_cream", "icon_music", "icon_sound", "icon_haptics", "tile_teal", "toggle_on", "toggle_off", "knob", "pill_orange", "pill_green", "pill_dark", "check", "dash"]).items()})
    for n, im in cut("screen-reimagining", "437C163C", ["panel_quilt", "nameplate", "card_cream", "bar_dark", "bar_gold", "check_circle", "card_dashed", "icon_freeze", "icon_hammer", "icon_hourglass", "pill_orange", "icon_coins", "icon_trophy", "icon_star", "icon_noitems", "_a"]).items():
        if not n.startswith("_"): pop["day_" + n] = im
    pop.update({"gen_" + n: im for n, im in cut("screen-reimagining", "33211563", ["panel_big", "nameplate_dots", "tile_teal", "tile_check", "card_cream", "icon_coins", "icon_hammer", "icon_freeze", "icon_gift", "pill_orange", "bar_dark", "bar_gold"]).items()})
    pop.update({"out_" + n: im for n, im in cut("screen-reimagining", "0D4A534C", ["panel_scallop", "plaque_cloud", "gear", "lamp", "robot_worried", "key", "clock_frame", "plaque_small", "pill_orange", "icon_refresh", "pill_teal", "shelf", "bench", "jar", "horse", "box_gear"]).items()})
    for n in pop:
        if n.endswith(("gear", "key")): pop[n] = holes_clear(pop[n])      # the white hole in the middle of a gear or key
    for n, im in cut("screen-reimagining", "CAA3558E", ["cabinet", "trophy", "wreath", "nutcracker", "ringstack", "horse", "drum", "nameplate", "card_cream", "medal_gold_star", "medal_bronze_star", "medal_bronze_horse", "medal_gold_clock", "medal_bronze_cup", "tile_teal", "tile_brown", "check", "bar_empty", "bar_gold", "pill_dashed", "pill_orange", "panel_teal", "star", "finial"]).items():
        pop["ach_" + n] = im
    for n, im in cut("screen-reimagining", "BAD12B8E", ["nameplate", "horse", "nutcracker", "ringstack", "star", "card_cream", "frame_dashed", "tile_dot", "block_red", "block_blue", "arrow_r", "arrow_l", "exit_red", "exit_blue", "pill_orange", "panel_teal"], gap=2).items():
        pop["wel_" + n] = im
    put("popup", pop)
    for m, path in store_sheets().items():
        put("store", {f"{m}_{k}": im for k, im in store_month(path).items()})
        if m == "jan":                                # the hanging cream sign is the same every month
            rg = cutout(Image.open(path), shadow=False); part = rg.crop((0, 0, rg.width, int(rg.height*.17)))
            put("store", {"sign": crop_tight(part, sorted(pieces(part, 900, 3), key=lambda b: b[0])[-1])})
    # blank plates: lettering removed so the game can print live text (names, numbers, prices)
    for grp, name, caps, strip in (("main", "play", (.13, .87), (.135, .165)), ("main", "title_plaque", (.118, .882), (.113, .123)),
                                   ("main", "coin_pill", (.38, .84), (.375, .395))):
        im = Image.open(OUT / grp / f"{name}.webp").convert("RGBA")
        out = plain_middle(im, caps[0], caps[1], strip)
        if name == "coin_pill":      # the last digit spills into the right end: repaint just that bit
            out = blank(out, (.80, .22, .945, .78), thr=40, base_cols=strip)
        save(out, grp, f"{name}_blank"); count += 1
    for name in ("btn_daily", "btn_events", "btn_shop", "btn_achievements"):
        im = Image.open(OUT / "main" / f"{name}.webp").convert("RGBA")
        save(blank(im, (.02, .73, .98, .96)), "main", f"{name}_blank"); count += 1
    # the glowing "play this one" octagon: its soft outer glow was cut out pale; make it orange (no whitish wash anywhere)
    save(orange_glow(Image.open(OUT / "map" / "node_current.webp")), "map", "node_current")
    print(f"{count} pieces written to {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
