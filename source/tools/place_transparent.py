#!/usr/bin/env python3
"""Kelly's background-removed Achievements pieces (Toy_Workshop_Transparent_Assets.zip) -> app/ui/popup/ach_*.webp.
Run from source/:  python3 tools/place_transparent.py DIR_WITH_THE_UNZIPPED_PNGS
Left-over white (the inside of the trophy handles, the gap under the horse) is cleared, the rim is defringed, and each piece is cropped tight."""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from defringe import defringe

MAP = {'bronze_star_medal': 'ach_medal_bronze_star', 'brown_quilt_tile': 'ach_tile_brown', 'cream_button': 'ach_bar_empty', 'cream_frame': 'ach_card_cream',
       'gold_button': 'ach_bar_gold', 'gold_pawn': 'ach_finial', 'gold_star': 'ach_star', 'gold_star_medal': 'ach_medal_gold_star', 'gold_trophy': 'ach_trophy',
       'green_check_badge': 'ach_check', 'laurel_wreath': 'ach_wreath', 'orange_button': 'ach_pill_orange', 'rocking_horse': 'ach_horse',
       'rocking_horse_medal': 'ach_medal_bronze_horse', 'stacking_rings': 'ach_ringstack', 'stitched_teal_button': 'ach_pill_dashed',
       'stopwatch_medal': 'ach_medal_gold_clock', 'teal_nameplate': 'ach_nameplate', 'teal_quilt_panel': 'ach_panel_teal', 'teal_quilt_tile': 'ach_tile_teal',
       'toy_drum': 'ach_drum', 'toy_soldier': 'ach_nutcracker', 'trophy_medal': 'ach_medal_bronze_cup', 'wooden_stage_sign': 'ach_cabinet'}
OUT = Path(__file__).resolve().parent.parent / "app/ui/popup"

def clear_whites(a):
    rgb = a[..., :3].astype(int); sat = rgb.max(-1) - rgb.min(-1)
    m = ((rgb.min(-1) >= 247) & (sat <= 6) & (a[..., 3] > 0)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    kill = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 25: kill[lab == i] = 1
    kill = cv2.dilate(kill, np.ones((3, 3), np.uint8))
    a = a.copy(); a[..., 3][kill > 0] = 0
    return a

def main(src):
    for k, v in MAP.items():
        # her cut of the rocking horse lost parts of the cream body and legs (see-through patches): use the earlier whole piece of it
        im = Image.open(Path(src) / ("ach_horse_intact.webp" if k == "rocking_horse" else f"{k}.png")).convert("RGBA")
        im = Image.fromarray(clear_whites(np.array(im)), "RGBA")
        im = defringe(im, pull=2, band=3)
        bb = im.getchannel("A").point(lambda x: 255 if x > 20 else 0).getbbox()
        im.crop(bb).save(OUT / f"{v}.webp", "WEBP", quality=92, method=6)
        print(v, im.crop(bb).size)

if __name__ == "__main__": main(sys.argv[1])
