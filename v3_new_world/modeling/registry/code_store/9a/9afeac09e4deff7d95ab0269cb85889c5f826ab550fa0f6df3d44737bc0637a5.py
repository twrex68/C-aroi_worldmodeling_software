"""agent_B2 scratch (D28 evidence): the PINNED cells over a grey hillshade, 1:1 px, 2x2 (record, v20, v21 iii, v21 iv):
red = region cell within 5 m BELOW-OR-AT its ceiling (v20: the field's upl_peak; v21 with the peak fit: the lifted cap
upl_mean + K (upl_peak - upl_mean)); orange = above the field's upl_peak (allowed by the peak fit, under its cap);
record panel: red = record within 5 m of upl_peak. Optional zoom: crop (cy0 cx0 size) magnified x Z.

    python plate_pinned.py <window> <y0> <x0> <v20> <iii> <iv> <K> [<out png>] [--zoom cy cx size Z]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
EXAG = 4.0
args = sys.argv[1:]
zoom = None
if "--zoom" in args:
    i = args.index("--zoom"); zoom = [int(v) for v in args[i + 1:i + 5]]; args = args[:i] + args[i + 5:]
wname, y0, x0, r20, r3, r4, K = args[0], int(args[1]), int(args[2]), args[3], args[4], args[5], float(args[6])
outp = Path(args[7]) if len(args) > 7 else SP / f"plate_{wname}_pinned{'_zoom' if zoom else ''}.png"
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / "ela_tarem_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
cls = P["cls"][s]; ug = F["upl_group"][s]; tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64)
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
step = json.loads((SP / "runs" / r20 / "report.json").read_text(encoding="utf-8"))["step_km"]
capk = tm + K * (tp - tm)


def hs(z):
    gy, gx = np.gradient(z, step * 1000.0 / EXAG)
    a, h = np.radians(315.0), np.radians(45.0)
    v = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(v, 0, 1)


panels = [("record: red = within 5 m of upl_peak", zr, np.maximum(tp, 0), None)]
for r, lab, cap in ((r20, "v20: red = within 5 m of its ceiling (upl_peak)", tp), (r3, f"v21 (iii) peak fit: red = within 5 m of cap' (K {K:g})", capk),
                    (r4, f"v21 (iv) both: red = within 5 m of cap' (K {K:g})", capk)):
    panels.append((lab, np.load(SP / "runs" / r / "ela_tarem_lem.npy").astype(np.float64), cap, np.load(SP / "runs" / r / "ela_tarem_lem_domain.npy")))
reg = ug >= 40000
wat = np.isin(cls, (0, 1, 2))
Z = zoom[3] if zoom else 1
if zoom:
    cy, cxx, sz = zoom[0] - y0, zoom[1] - x0, zoom[2]
    cs = (slice(cy, cy + sz), slice(cxx, cxx + sz))
else:
    cs = (slice(0, 450), slice(0, 450))
n = (cs[0].stop - cs[0].start) * Z
G, TOP = 8, 20
cv = Image.new("RGB", (2 * n + G, 2 * (n + TOP) + 22), (240, 240, 240)); d = ImageDraw.Draw(cv)
d.text((4, 2 * (n + TOP) + 6), f"{wname} y{y0} x{x0}{' zoom ' + str(zoom) if zoom else ''} ({step:.2f} km/px, x{Z}); grey hillshade exag x{EXAG:g}; orange = above upl_peak", fill=(10, 10, 10))
for k, (lab, z, cap, dom) in enumerate(panels):
    g = 60 + 180 * hs(z)
    rgb = np.stack([g, g, g], -1)
    m = reg & (dom if dom is not None else True)
    pin = m & (z >= cap - 5.0) & (z <= cap + 0.01)
    above = m & (z > tp + 0.01) & ~pin
    rgb[pin] = 0.35 * rgb[pin] + 0.65 * np.array([220, 30, 30])
    rgb[above] = 0.5 * rgb[above] + 0.5 * np.array([255, 150, 0])
    rgb[wat] = (150, 180, 210)
    sub = np.clip(rgb[cs], 0, 255).astype(np.uint8)
    im = Image.fromarray(sub)
    if Z > 1:
        im = im.resize((sub.shape[1] * Z, sub.shape[0] * Z), Image.NEAREST)
    px, py = (k % 2) * (n + G), (k // 2) * (n + TOP)
    d.text((px + 4, py + 4), f"{lab}: {pin[cs].sum() / max(m[cs].sum(), 1):.3f} of region px", fill=(10, 10, 10))
    cv.paste(im, (px, py + TOP))
cv.save(outp)
print("wrote", outp, cv.size)
