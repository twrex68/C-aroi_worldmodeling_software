#!/usr/bin/env python3
"""c1_koppen_plate_v1.py -- review plate for l7_koppen_20260922_v1 (and l6 annual rate).
Standard Koppen colours (Peel et al. 2007 palette). PIL only (R15)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
TAG = sys.argv[1] if len(sys.argv) > 1 else "l7_koppen_20260922_v1"
L6T = sys.argv[2] if len(sys.argv) > 2 else "l6_precip_20260922_v1"
OUT = PROJECT / f"Review/overlays and ai output/{TAG}_plate.png"
PAL = {"Af": (0, 0, 255), "Am": (0, 120, 255), "Aw": (70, 170, 250), "BWh": (255, 0, 0),
       "BWk": (255, 150, 150), "BSh": (245, 165, 0), "BSk": (255, 220, 100), "Csa": (255, 255, 0),
       "Csb": (200, 200, 0), "Csc": (150, 150, 0), "Cwa": (150, 255, 150), "Cwb": (100, 200, 100),
       "Cwc": (50, 150, 50), "Cfa": (200, 255, 80), "Cfb": (100, 255, 80), "Cfc": (50, 200, 0),
       "Dsa": (255, 0, 255), "Dsb": (200, 0, 200), "Dsc": (150, 50, 150), "Dsd": (150, 100, 150),
       "Dwa": (170, 175, 255), "Dwb": (90, 120, 220), "Dwc": (75, 80, 180), "Dwd": (50, 0, 135),
       "Dfa": (0, 255, 255), "Dfb": (55, 200, 255), "Dfc": (0, 125, 125), "Dfd": (0, 70, 95),
       "ET": (178, 178, 178), "EF": (102, 102, 102)}
k = np.load(RF / TAG / "l7_koppen_v1.npz")
l6 = np.load(RF / L6T / "l6_precip_v1.npz")
code, LEG, lat = k["code"], json.loads(str(k["legend"])), k["lat"]
land = l6["land"]
rows = np.where(np.abs(lat) <= 84.4)[0]
try:
    F = ImageFont.truetype("arial.ttf", 18); FB = ImageFont.truetype("arial.ttf", 22)
except OSError:
    F = FB = ImageFont.load_default()
rgb = np.full(code.shape + (3,), 255, np.uint8)
rgb[land] = (230, 230, 230)
for nm, v in LEG.items():
    rgb[code == v] = PAL.get(nm, (0, 0, 0))
koppen = Image.fromarray(rgb[rows])
P = l6["P_rate_annual"].astype(float)
t = np.clip(np.log10(np.maximum(P, 50)) / np.log10(4000), 0, 1)
st = np.array([(150, 90, 30), (230, 200, 120), (190, 230, 160), (60, 170, 120), (20, 90, 170), (40, 30, 120)], float)
xs = np.linspace(np.log10(50) / np.log10(4000), 1, len(st))
prgb = np.stack([np.interp(t, xs, st[:, c]) for c in range(3)], -1).astype(np.uint8)
prgb[~land] = (215, 225, 235)
pimg = Image.fromarray(prgb[rows])
W = koppen.width
legend_h = 230
can = Image.new("RGB", (W, 30 + koppen.height + 30 + pimg.height + legend_h), "white")
d = ImageDraw.Draw(can)
d.text((8, 4), f"Koppen (R51-2 calendar: 20 x 30 Ed + 20 Ed), {TAG}; freshwater excluded", fill="black", font=FB)
can.paste(koppen, (0, 30))
y = 30 + koppen.height
d.text((8, y + 4), f"Annual precipitation RATE, mm per 360 Ed (log, 50..4000), {L6T}; no old-canon rescale (F07 removed)", fill="black", font=FB)
can.paste(pimg, (0, y + 30))
y = y + 30 + pimg.height + 10
x0 = 10
for n, (nm, col) in enumerate(PAL.items()):
    if nm not in LEG:
        continue
    cx, cy = x0 + (n % 10) * 128, y + (n // 10) * 34
    d.rectangle([cx, cy, cx + 26, cy + 22], fill=col, outline="black")
    d.text((cx + 32, cy + 1), nm, fill="black", font=F)
d.text((10, y + 120), "rain scale: brown <100 | tan ~250 | pale green ~600 | green ~1200 | blue ~2500 mm", fill="black", font=F)
OUT.parent.mkdir(parents=True, exist_ok=True); can.save(OUT); print(OUT)
