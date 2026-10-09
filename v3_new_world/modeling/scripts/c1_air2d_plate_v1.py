#!/usr/bin/env python3
"""c1_air2d_plate_v1.py -- review plate for l4_air2d_20260922_v2: annual, coldest-phase
and warmest-phase surface air, and the temperature-only Koppen split (A/C/D/E; B needs
L6 precipitation and is NOT shown). PIL only (R15)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = PROJECT / "Review/overlays and ai output/l4_air2d_v2_plate.png"
z = np.load(RF / "l4_air2d_20260922_v2/air2d_v1.npz")
land, lat = z["land"], z["lat"]
rows = np.where(np.abs(lat) <= 84.4)[0]
TEMP = [(40, 40, 120), (60, 110, 200), (120, 190, 230), (230, 240, 200),
        (250, 190, 90), (220, 80, 40), (140, 20, 20)]


def ramp(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    xs = np.linspace(0, 1, len(TEMP)); st = np.array(TEMP, float)
    return np.stack([np.interp(t, xs, st[:, k]) for k in range(3)], -1)


try:
    FNT = ImageFont.truetype("arial.ttf", 20)
except OSError:
    FNT = ImageFont.load_default()


def panel(rgb, title):
    im = Image.fromarray(rgb[rows].astype(np.uint8))
    can = Image.new("RGB", (im.width, im.height + 30), "white"); can.paste(im, (0, 30))
    ImageDraw.Draw(can).text((8, 5), title, fill="black", font=FNT)
    return can


def field(f, lo, hi, title):
    rgb = ramp(f, lo, hi); rgb[~land] = (215, 225, 235)
    return panel(rgb, title)


c, w = z["T_coldest"], z["T_warmest"]
k = np.zeros(land.shape + (3,))
k[land & (c >= 18)] = (0, 110, 50)                      # A
k[land & (c > -3) & (c < 18) & (w >= 10)] = (240, 200, 60)  # C
k[land & (c <= -3) & (w >= 10)] = (120, 70, 160)        # D
k[land & (w < 10)] = (170, 220, 240)                    # E
k[~land] = (255, 255, 255)
ps = [field(z["T_annual"], -20, 30, "Annual surface air (-20..30 C; lapse applied)"),
      field(c, -35, 25, "Coldest 38.75-Ed phase (-35..25 C)"),
      field(w, -5, 35, "Warmest phase (-5..35 C)"),
      panel(k, "Temperature-only Koppen: A green | C yellow | D purple | E pale blue  (B not separable: needs L6)")]
H = sum(p.height for p in ps) + 40
can = Image.new("RGB", (ps[0].width, H), "white"); y = 0
for p in ps:
    can.paste(p, (0, y)); y += p.height
ImageDraw.Draw(can).text((8, y + 8), "l4_air2d_20260922_v2: C_land 6.0e7 (Earth-benchmarked), lambda_air 10 m/s / 900 km, "
                         "16 phases, D_mid 0.80, B_SEA 15. Equirectangular, 84.4S-84.4N.", fill="black", font=FNT)
OUT.parent.mkdir(parents=True, exist_ok=True); can.save(OUT); print(OUT)
