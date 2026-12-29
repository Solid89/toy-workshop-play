#!/usr/bin/env python3
"""Contact sheet of app/ui pieces on a chosen background: python3 tools/uipreview.py out.png group [group...] [--bg=r,g,b]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
bg = next((tuple(int(v) for v in a[5:].split(",")) for a in sys.argv if a.startswith("--bg=")), (30, 70, 75))
out, groups = args[0], args[1:]
files = [f for g in groups for f in sorted((ROOT / "app/ui" / g).glob("*.webp"))]
cols, cell = 6, 230
sheet = Image.new("RGB", (cols * cell, ((len(files) + cols - 1) // cols) * (cell + 16)), bg)
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGBA"); s = min((cell - 12) / im.width, (cell - 12) / im.height, 1.5)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    x, y = (i % cols) * cell, (i // cols) * (cell + 16)
    sheet.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2), im)
    d.text((x + 4, y + cell), f.stem[:32], fill=(255, 255, 255))
sheet.save(out)
