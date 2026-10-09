"""agent_B2 scratch (D28 evidence): a 2x2 hillshade plate per window at 1:1 pixels -- record, v20, v21 (iii), v21 (iv) --
with ONE colour scale (hypsometric tint over the common p1-p99 range of the four) and ONE fixed light (315 deg, 45 deg,
vertical exaggeration EXAG, the same for all). The bound-region outline (upl_group >= 40000) is drawn in dark red.

    python plate.py <window name> <y0> <x0> <v20 run> <v21 iii run> <v21 iv run> [<out png>] [<v21 extra run> <label>]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
RUNS = SP / "runs"
SLUG = "ela_tarem"
EXAG = 4.0
STEP_KM = None


def hs(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / EXAG)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def tint(z, lo, hi):
    t = np.clip((z - lo) / max(hi - lo, 1.0), 0, 1)
    stops = np.array([[0.00, 70, 120, 60], [0.25, 140, 170, 90], [0.5, 210, 200, 130], [0.75, 180, 130, 80], [1.0, 245, 245, 245]])
    out = np.zeros(z.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(t, stops[:, 0], stops[:, c + 1])
    return out


wname, y0, x0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
r20, r3, r4 = sys.argv[4], sys.argv[5], sys.argv[6]
outp = Path(sys.argv[7]) if len(sys.argv) > 7 else SP / f"plate_{wname}_record_v20_v21iii_v21iv.png"
import json
rep = json.loads((RUNS / r20 / "report.json").read_text(encoding="utf-8"))
step = rep["step_km"]
s = (slice(y0, y0 + 450), slice(x0, x0 + 450))
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / f"{SLUG}_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_partition.npz")
cls = P["cls"][s]; ug = F["upl_group"][s]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
panels = [("record (partition v17e feathered)", zr)]
labs = {r20: "v20 + P4 flags (reference)", r3: "v21 (iii) --upland-peak-fit", r4: "v21 (iv) --upland-u-headroom --upland-peak-fit"}
for r in (r20, r3, r4):
    panels.append((labs[r], np.load(RUNS / r / f"{SLUG}_lem.npy").astype(np.float64)))
wat = np.isin(cls, (0, 1, 2))
allz = np.concatenate([p[1][~wat] for p in panels])
lo, hi = float(np.percentile(allz, 1)), float(np.percentile(allz, 99))
reg = ug >= 40000
edge = reg & ~ndimage.binary_erosion(reg)
G = 8; TOP = 34
cv = Image.new("RGB", (2 * 450 + G, 2 * (450 + TOP) + 26), (240, 240, 240))
d = ImageDraw.Draw(cv)
d.text((4, 2 * (450 + TOP) + 8), f"{wname} y{y0} x{x0} 450x450 (1:1 px, {step:.2f} km/px); tint {lo:.0f}-{hi:.0f} m (common p1-p99); light 315/45, exag x{EXAG:g}; red = region edge",
       fill=(10, 10, 10))
for k, (lab, z) in enumerate(panels):
    rgb = tint(z, lo, hi) * (0.35 + 0.65 * hs(z, step))[..., None]
    rgb[wat] = (150, 180, 210)
    rgb[edge] = (150, 20, 20)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    px, py = (k % 2) * (450 + G), (k // 2) * (450 + TOP)
    d.text((px + 4, py + 4), lab, fill=(10, 10, 10))
    d.text((px + 4, py + 18), f"mean {z[~wat].mean():.0f} m, p99 {np.percentile(z[~wat], 99):.0f} m", fill=(60, 60, 60))
    cv.paste(im, (px, py + TOP))
cv.save(outp)
print("wrote", outp, cv.size)
