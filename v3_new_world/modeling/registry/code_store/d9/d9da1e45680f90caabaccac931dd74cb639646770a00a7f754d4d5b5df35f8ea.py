"""agent C: the Stage C overview plate of Ela Tarem (rows 2,300-5,300, the ET-1 / ET-3 ground) -- v16 membership, the
upland cells of v15 and v16, and the target peak rise of v15 and of each v16 option, at 1/3 native (native aspect).

    python plate_sheet_overview.py <out.png> <label:v16 field dir> [<label:v16 field dir> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
Y0, Y1, X0, X1, F = 2300, 5300, 2750, 4300, 3
f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


s = (slice(Y0, Y1, F), slice(X0, X1, F))
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz"); cls = P["cls"][s]; wat = np.isin(cls, (0, 1, 2)) | (P["lake_id"][s] > 0)
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
F15 = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / "ela_tarem_uplift_field.npz")
panels = []
t15 = F15["upl_type"][s]; p15 = F15["upl_peak"][s].astype(np.float64)
first = True
for arg in sys.argv[2:]:
    lab, d = arg.split(":", 1)
    F16 = np.load(Path(d) / "ela_tarem_uplift_field.npz")
    if first:
        m = F16["region_m"][s]; rid = F16["region_id"][s]
        a = ramp(m, 0, 1); a[wat] = (120, 160, 205); a[cls == 5] = (0, 0, 0)
        bnd = ((rid != np.roll(rid, 1, 0)) | (rid != np.roll(rid, 1, 1))) & (m > 0.01)
        a[bnd] = (255, 255, 255)
        panels.append(("v16 membership 0..1 (region boundaries white; lones black)", a))
        t16 = F16["upl_type"][s]; g16 = F16["upl_group"][s]
        b = np.full(a.shape, 240, np.uint8)
        up15 = t15 == 2; r16 = (t16 == 2) & (g16 >= 40000)
        b[up15 & ~r16] = (120, 150, 230); b[r16 & ~up15] = (240, 150, 60); b[r16 & up15] = (150, 90, 150)
        b[(t16 == 2) & (g16 < 40000) & ~up15] = (60, 60, 60)
        b[cls == 4] = (90, 90, 90); b[cls == 5] = (0, 0, 0); b[wat] = (120, 160, 205)
        panels.append(("uplands: v15 lone-cluster only blue, v16 region only orange, both purple", b))
        c = ramp(np.where(t15 == 2, p15 - zr, 0.0), 0, 2500); c[wat] = (120, 160, 205); c[cls == 5] = (0, 0, 0)
        panels.append(("v15 target peak rise 0..2500 m", c))
        first = False
    t16 = F16["upl_type"][s]; p16 = F16["upl_peak"][s].astype(np.float64)
    c = ramp(np.where(t16 == 2, p16 - zr, 0.0), 0, 2500); c[wat] = (120, 160, 205); c[cls == 5] = (0, 0, 0)
    panels.append((f"v16 [{lab}] target peak rise 0..2500 m", c))
h, w = panels[0][1].shape[:2]
cv = Image.new("RGB", (len(panels) * (w + 8) + 8, h + 60), (250, 250, 250)); dr = ImageDraw.Draw(cv)
dr.text((8, 6), f"Ela Tarem Stage C, native rows {Y0}-{Y1}, cols {X0}-{X1} at 1/{F} (native aspect: 1 px = {1.934 * F:.1f} km N-S x {1.592 * F:.1f} km E-W)", font=f14, fill=(0, 0, 0))
for i, (lab, im) in enumerate(panels):
    cv.paste(Image.fromarray(im), (8 + i * (w + 8), 50)); dr.text((8 + i * (w + 8), 30), lab, font=f14, fill=(0, 0, 0))
cv.save(sys.argv[1])
print("wrote", sys.argv[1], cv.size)
