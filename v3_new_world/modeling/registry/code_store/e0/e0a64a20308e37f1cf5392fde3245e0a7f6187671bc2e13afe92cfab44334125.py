#!/usr/bin/env python3
"""c1_overflow_plate_v1.py -- step 7b plate: northern annual SST, core vs overflow
(B_SEA 3.1 / 15), and the overflow's added warming, 45-85 N. PIL only (R15)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = PROJECT / "Review/overlays and ai output/l4_overflow_v2_north_sst_plate.png"
core = np.load(RF / "l4_thermal_core_20260922_v2/thermal_core_v1.npz")
b03 = np.load(RF / "l4_overflow_20260922_v2_bsea03/overflow_v1.npz")
b15 = np.load(RF / "l4_overflow_20260922_v2_bsea15/overflow_v1.npz")
lat = core["lat"]; land = np.load(RF / "l4_ocean_20260922_v6_base/psi_annual.npz")["land"]
rows = np.where((lat >= 45) & (lat <= 85))[0]
def ramp(x, lo, hi, stops):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    xs = np.linspace(0, 1, len(stops)); st = np.array(stops, float)
    return np.stack([np.interp(t, xs, st[:, k]) for k in range(3)], -1)
TEMP = [(40,40,120),(60,110,200),(120,190,230),(230,240,200),(250,190,90),(220,80,40),(140,20,20)]
DIFF = [(250,250,250),(250,220,150),(240,150,60),(200,60,30),(120,10,10)]
def panel(field, lo, hi, stops, title):
    f = field[rows]; l = land[rows]
    rgb = ramp(f, lo, hi, stops); rgb[l] = (150, 150, 150)
    ice = (~l) & (f <= -1.89) if "SST" in title else np.zeros_like(l)
    rgb[ice] = (235, 245, 255)
    im = Image.fromarray(rgb.astype(np.uint8)).resize((1312, len(rows) * 2), Image.NEAREST)
    can = Image.new("RGB", (1312, im.height + 34), "white"); can.paste(im, (0, 34))
    d = ImageDraw.Draw(can)
    try: fnt = ImageFont.truetype("arial.ttf", 20)
    except OSError: fnt = ImageFont.load_default()
    d.text((8, 6), title, fill="black", font=fnt)
    for la in (56, 75):
        y = 34 + int((rows[0] - np.argmin(np.abs(lat - la))) * -2)
        d.line([(0, y), (1312, y)], fill=(0, 0, 0), width=1)
    for lo_ in (160.0, 272.1, 359.6):
        x = int(lo_ / 360 * 1312)
        y0 = 34 + 2 * int(np.argmin(np.abs(lat - 75)) - rows[0]); y1 = 34 + 2 * int(np.argmin(np.abs(lat - 56)) - rows[0])
        d.line([(x, y0), (x, y1)], fill=(0, 0, 0), width=2)
    return can
ps = [panel(core["SST"], -2, 14, TEMP, "Thermal core v2, NO overflow -- annual SST (-2..14 C; pale = sea ice floor)"),
      panel(b15["SST_absolute"], -2, 14, TEMP, "WITH overflow, B_SEA 15 (budget closes 0.96) -- annual SST, absolute"),
      panel(b03["SST_absolute"], -2, 14, TEMP, "WITH overflow, B_SEA 3.1 (budget closes 0.50) -- annual SST, absolute"),
      panel(b15["SST_absolute"] - core["SST"], 0, 6, DIFF, "Added by the overflow, B_SEA 15 (0..6 C)"),]
H = sum(p.height for p in ps) + 60
can = Image.new("RGB", (1312, H), "white"); y = 0
for p in ps: can.paste(p, (0, y)); y += p.height
d = ImageDraw.Draw(can)
try: fnt = ImageFont.truetype("arial.ttf", 18)
except OSError: fnt = ImageFont.load_default()
d.text((8, y + 8), "45-85 N, equirectangular, 0-360 E. Lines: Sea Walls at 56/75 N and the bed v7 meridional ridges 160.0 / 272.1 / 359.6 E.", fill="black", font=fnt)
d.text((8, y + 32), "Canon target (from legacy v15, marked 'superseded -- inflated'): 9.5-11.3 C at the northern coasts.", fill="black", font=fnt)
OUT.parent.mkdir(parents=True, exist_ok=True); can.save(OUT); print(OUT)
