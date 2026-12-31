#!/usr/bin/env python3
"""Clear the opaque white/grey matte left between and around the shapes of a piece cut from a white sheet.
Run from source/:  python3 tools/unwhite.py app/ui/popup/set_icon_music.webp ...   (rewrites each file losslessly)
Only near-grey, bright pixels that lie within 7 px of fully transparent ones go; the rest of the piece is untouched."""
import sys
import numpy as np
from PIL import Image, ImageFilter

def unwhite(im, reach=7, low=165, spread=34):
    pad = 12; im = im.convert("RGBA"); c = Image.new("RGBA", (im.width+2*pad, im.height+2*pad), (0,0,0,0)); c.paste(im, (pad, pad))
    a = np.asarray(c).astype(np.int16); rgb = a[..., :3]
    pale = (rgb.min(axis=2) > low) & (rgb.max(axis=2)-rgb.min(axis=2) < spread) & (a[..., 3] > 0)
    clear = Image.fromarray(((a[..., 3] < 20)*255).astype(np.uint8))
    near = np.asarray(clear.filter(ImageFilter.MaxFilter(2*reach+1))) > 0
    kill = pale & near
    # grow a little so the anti-aliased edge of the matte goes too
    k = Image.fromarray((kill*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)); kill = (np.asarray(k) > 0) & (rgb.min(axis=2) > low-35) & (rgb.max(axis=2)-rgb.min(axis=2) < spread+20)
    out = a.copy().astype(np.uint8); out[kill, 3] = 0
    al = Image.fromarray(out[..., 3]).filter(ImageFilter.GaussianBlur(.6)); out[..., 3] = np.minimum(np.asarray(al), np.where(kill, 0, 255)).astype(np.uint8) if False else np.asarray(al)
    r = Image.fromarray(out, "RGBA"); return r.crop((pad, pad, pad+im.width, pad+im.height))

if __name__ == "__main__":
    for p in sys.argv[1:]: unwhite(Image.open(p)).save(p, lossless=True)
