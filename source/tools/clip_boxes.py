"""The Daily clipboard: app/ui/main/btn_daily_clip.webp has three green ticks painted in. This writes btn_daily_clip_empty.webp with the same
three boxes empty (paper colour, brown outline); the game lays the ticked boxes from the original back on, one at a time, as each task is done.
Prints the three box rectangles for app/map.js."""
from PIL import Image, ImageDraw
import numpy as np, sys
A = 'app/ui/main/'
im = Image.open(A + 'btn_daily_clip.webp').convert('RGBA'); a = np.array(im).astype(int)
green = (a[..., 1] > a[..., 0] + 35) & (a[..., 1] > a[..., 2] + 20) & (a[..., 3] > 200)
rows = np.where(green.any(1))[0]; groups = np.split(rows, np.where(np.diff(rows) > 3)[0] + 1)
boxes = []
for g in groups:
    cols = np.where(green[g[0]:g[-1] + 1].any(0))[0]; boxes.append((int(cols[0]) - 1, int(g[0]) - 1, int(cols[-1]) + 2, int(g[-1]) + 2))
print('boxes (x0,y0,x1,y1):', boxes)
x0, y0, x1, y1 = boxes[0]; paper = tuple(int(v) for v in np.median(a[y0 + 2:y0 + 8, x1 + 10:x1 + 14].reshape(-1, 4), axis=0)[:3]); print('paper', paper)
S = 8; big = im.resize((im.width * S, im.height * S), Image.LANCZOS); d = ImageDraw.Draw(big)
for (x0, y0, x1, y1) in boxes:
    d.rectangle([(x0 - 1) * S, (y0 - 1) * S, (x1 + 1) * S, (y1 + 4) * S], fill=paper + (255,))   # also wipes the faint shadow under each tick
    d.rounded_rectangle([x0 * S + S, y0 * S + S, x1 * S - S, y1 * S - S], radius=4 * S, outline=(176, 112, 52, 255), width=int(1.6 * S))
big.resize(im.size, Image.LANCZOS).save('app/art/btn_daily_clip_empty.webp', quality=95, method=6)

# the ticked boxes alone, on a clear ground, so a tick can be laid over the empty box without a paler patch showing
from PIL import ImageFilter
m = Image.fromarray((green * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
ticks = im.copy(); ticks.putalpha(m); ticks.save('app/art/btn_daily_ticks.webp', quality=95, method=6, exact=True)
