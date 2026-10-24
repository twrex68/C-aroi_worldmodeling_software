"""Scratch read-only view of three saved Stage D arrays; not a producer.

REUSE CHECK: the installed Stage D plate is 267x240 px and cannot show the
measured lone shape. Reuse its saved arrays and simple PIL rendering here.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[2]
saved = root / "intermediates/rf1/mountain_lem_20261024_lp_configured_g53_five_v50"
names = [("Start", "lp_lem_start.npy"), ("Raw, 5 steps", "lp_lem_raw.npy"),
         ("Fit, 5 steps", "lp_lem.npy")]
arrays = [(label, np.load(saved / name, mmap_mode="r")) for label, name in names]
y0, y1, x0, x1 = 66, 162, 0, 96
scale = 6
panel_w, panel_h = (x1-x0)*scale, (y1-y0)*scale
canvas = Image.new("RGB", (4*panel_w+50, panel_h+80), "white")
draw = ImageDraw.Draw(canvas)
for i, (label, arr) in enumerate(arrays):
    crop = np.asarray(arr[y0:y1, x0:x1], np.float64)
    gy, gx = np.gradient(crop)
    shade = np.clip(0.76 + (-gx-gy) / 300, 0.25, 1.0)
    elev = np.clip((crop - 500) / 5000, 0, 1)
    rgb = np.stack((130 + 110*elev, 145 + 95*elev, 115 + 125*elev), axis=-1)
    rgb = np.uint8(np.clip(rgb * shade[..., None], 0, 255))
    im = Image.fromarray(rgb, "RGB").resize((panel_w, panel_h), Image.Resampling.NEAREST)
    left = 10 + i*(panel_w+10)
    canvas.paste(im, (left, 40))
    draw.text((left, 12), label + "  |  %.0f–%.0f m" % (crop.min(), crop.max()), fill="black")
    # The saved summit at global (1650,4525) is local (114,45).
    cx, cy = left + (45-x0)*scale, 40 + (114-y0)*scale
    draw.ellipse((cx-6,cy-6,cx+6,cy+6), outline="red", width=2)
    for yy, xx, colour in ((1653-1536,4545-4480,"yellow"),(1657-1536,4550-4480,"magenta")):
        px, py = left+(xx-x0)*scale, 40+(yy-y0)*scale
        draw.rectangle((px-5,py-5,px+5,py+5), outline=colour, width=2)
domain = np.load(saved / "lp_lem_domain.npy", mmap_mode="r")[y0:y1, x0:x1]
left = 10 + 3*(panel_w+10)
rgb = np.where(domain[...,None], np.array([220,180,90]), np.array([65,130,160])).astype(np.uint8)
canvas.paste(Image.fromarray(rgb, "RGB").resize((panel_w,panel_h), Image.Resampling.NEAREST), (left,40))
draw.text((left,12), "Stage D domain: ochre active, blue held", fill="black")
cx, cy = left + (45-x0)*scale, 40 + (114-y0)*scale
draw.ellipse((cx-6,cy-6,cx+6,cy+6), outline="red", width=2)
draw.text((10, panel_h+49), "Exact Carry group 53; red summit, yellow final crater, magenta final moat; common elevation colours", fill="black")
out = root / "intermediates/rf1/h7_saved_relief_diagnostic_20261024.png"
canvas.save(out)
print(out)
