"""Agent K (v5, R112-3): a radial canyon island BEFORE (v2) | AFTER (v3 courses + field) beside Kauai and Reunion (ETOPO 2022
30", resampled to 1 km) at the SAME km per pixel, fixed light, with k66's metrics under each panel.
    python k71_radial_plate.py <out png> <title> <y0> <x0> <h> <w> <zoom> <metrics json> <before npy>[@wy,wx] <after npy>[@wy,wx] <labels...>
  the metrics json: k66 output holding the keys <labels...> (before, after, kauai, reunion in that order)."""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import c1_dem_anchors_v1 as DA  # noqa: E402

OUT, TITLE = sys.argv[1], sys.argv[2]
Y0, X0, H, W, ZM = (int(v) for v in sys.argv[3:8])
MJ = json.loads(Path(sys.argv[8]).read_text(encoding="utf-8"))
BEF, AFT = sys.argv[9], sys.argv[10]
LABS = sys.argv[11:15]
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"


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


def crop(spec):
    path, _, org = spec.partition("@")
    a = np.load(path, mmap_mode="r")
    oy, ox = (int(v) for v in org.split(",")) if org else (0, 0)
    return np.asarray(a[Y0 - oy:Y0 - oy + H, X0 - ox:X0 - ox + W], np.float64)


def ana(name):
    d = np.load(WIN / f"{name}.npz")
    return np.maximum(DA.resample(d["z"], float(np.mean(d["lat"])), 1.0), 0.0)


def short(m):
    if not m:
        return []
    return [f"valley sp. {m['valley_spacing_km']} km; uncut {m['uncut_share']}",
            f"junction angle p25/50/75 {m['junction_angle_deg_p25_p50_p75']} deg; 30-60: {m['junction_share_30_60']}; >=75: {m['junction_share_ge75']}",
            f"Strahler {m['strahler_counts']} (Rb {m['bifurcation_ratio']})",
            f"trunks {m['trunks']}: sinuosity p50/p90 {m['trunk_sinuosity_p50_p90']}; radial dev. sd {m['radial_deviation_deg_sd']} deg",
            f"parallelism rho p50 {m['parallel_rho_p50']} (1 radial, 0 parallel); share rho<1/3 {m['parallel_share_rho_lt_0p33']}; heads/mouth {m['heads_per_trunk_mouth']}"]


panels = [(LABS[0], render(crop(BEF))), (LABS[1], render(crop(AFT))), (LABS[2], render(ana("kauai"))), (LABS[3], render(ana("reunion")))]
ims = [(lab, Image.fromarray(im).resize((im.shape[1] * ZM, im.shape[0] * ZM), Image.NEAREST)) for lab, im in panels]
top_w = max(ims[0][1].width, 620) + max(ims[1][1].width, 620) + 30
bot_w = max(ims[2][1].width, 620) + max(ims[3][1].width, 620) + 30
Wt = max(top_w, bot_w, 1300)
txt_h = 6 * 16 + 10
Ht = 60 + ims[0][1].height + txt_h + 30 + max(ims[2][1].height, ims[3][1].height) + txt_h + 20
cv = Image.new("RGB", (Wt, Ht), (248, 246, 240)); d = ImageDraw.Draw(cv)
d.text((10, 6), TITLE, font=FB, fill=(0, 0, 0))
d.text((10, 26), f"1 km cells at {ZM} px/km (the analogues resampled to 1 km, the same scale); fixed light 315/45, no exaggeration; metrics: k66 (channels >= 10 km2)", font=F, fill=(40, 40, 40))
y = 46; x = 10
for i in (0, 1):
    lab, im = ims[i]
    cv.paste(im, (x, y)); d.text((x + 4, y + 2), lab, font=FB, fill=(255, 255, 255))
    for j, s in enumerate(short(MJ.get(lab))):
        d.text((x, y + im.height + 4 + 16 * j), s, font=F, fill=(0, 0, 0))
    x += max(im.width, 620) + 10
y += ims[0][1].height + txt_h + 20; x = 10
for i in (2, 3):
    lab, im = ims[i]
    cv.paste(im, (x, y)); d.text((x + 4, y + 2), lab, font=FB, fill=(255, 255, 255))
    for j, s in enumerate(short(MJ.get(lab))):
        d.text((x, y + im.height + 4 + 16 * j), s, font=F, fill=(0, 0, 0))
    x += max(im.width, 620) + 10          # the text column is wider than a small analogue
cv.save(OUT)
print(OUT, cv.size)
