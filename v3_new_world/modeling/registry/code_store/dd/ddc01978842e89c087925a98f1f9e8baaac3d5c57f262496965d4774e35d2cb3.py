"""Agent K (v5): side-by-side CROPS of surfaces (fixed light 315/45, no exaggeration, the k44 tint), the same frame window
for every surface; a full-frame array or a window run's array (its window given) is accepted.
    python k65_crops.py <out png> <title> <y0> <x0> <h> <w> <zoom> <label>=<npy>[@<wy0>,<wx0>] ...
  @wy0,wx0: the array is a window run's (its own origin in the frame)."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, TITLE = sys.argv[1], sys.argv[2]
Y0, X0, H, W, ZM = (int(v) for v in sys.argv[3:8])
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15)


def hs_fixed(z):
    gy, gx = np.gradient(z.astype(np.float64), 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def render(z):
    hs = hs_fixed(z)
    stops = np.array([0, 300, 800, 1500, 2500, 4000, 6500.0])
    cols = np.array([(118, 160, 96), (168, 186, 116), (206, 196, 140), (196, 160, 118), (170, 132, 110), (200, 196, 196), (250, 250, 250)], float)
    t = np.clip(z, 0, 6500)
    rgb = np.stack([np.interp(t, stops, cols[:, i]) for i in range(3)], -1) * (0.35 + 0.75 * hs[..., None])
    rgb[z <= 0] = (150, 180, 210)
    return np.clip(rgb, 0, 255).astype(np.uint8)


ims = []
for spec in sys.argv[8:]:
    lab, rest = spec.split("=", 1)
    path, _, org = rest.partition("@")
    a = np.load(path, mmap_mode="r")
    oy, ox = (int(v) for v in org.split(",")) if org else (0, 0)
    z = np.asarray(a[Y0 - oy:Y0 - oy + H, X0 - ox:X0 - ox + W], np.float64)
    ims.append((lab, Image.fromarray(render(z)).resize((W * ZM, H * ZM), Image.NEAREST)))
Wt = sum(i.width for _, i in ims) + 10 * (len(ims) + 1)
cv = Image.new("RGB", (max(Wt, 900), ims[0][1].height + 64), (248, 246, 240))
d = ImageDraw.Draw(cv)
d.text((10, 6), TITLE, font=FB, fill=(0, 0, 0))
d.text((10, 26), f"frame rows {Y0}-{Y0 + H}, cols {X0}-{X0 + W}; 1 km cells at {ZM} px/km; fixed light 315/45, no exaggeration", font=F, fill=(40, 40, 40))
x = 10
for lab, im in ims:
    cv.paste(im, (x, 48)); d.text((x + 4, 50), lab, font=FB, fill=(255, 255, 255)); x += im.width + 10
cv.save(OUT)
print(OUT, cv.size)
