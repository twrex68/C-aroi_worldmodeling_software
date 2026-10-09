"""agent C: v2 of plate_sheet_overview.py (any sheet, whole sheet at 1/F): v16 membership with region boundaries and ids,
upland cells (reference lone clusters vs v16 regions), reference and v16 target peak rise.
    python plate_sheet_overview_v2.py <slug> <part> <ref field dir> <v16 field dir> <F> <out.png> <ref label>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, part, dref, d16, F, outp, refl = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


s = (slice(0, None, F), slice(0, None, F))
P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"][s]; wat = np.isin(cls, (0, 1, 2)) | (P["lake_id"][s] > 0)
zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
FR = np.load(dref / f"{slug}_uplift_field.npz"); F16 = np.load(d16 / f"{slug}_uplift_field.npz")
T = json.loads((d16 / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
names = [r["region"] for r in T["uplands_v9"]["regions_v16"]["regions"]]
m = F16["region_m"][s]; rid = F16["region_id"][s]
a = ramp(m, 0, 1); a[wat] = (120, 160, 205); a[cls == 5] = (0, 0, 0); a[cls == 4] = (70, 70, 70)
bnd = ((rid != np.roll(rid, 1, 0)) | (rid != np.roll(rid, 1, 1))) & (m > 0.01); a[bnd] = (255, 255, 255)
tR, gR = FR["upl_type"][s], FR["upl_group"][s]; t16, g16 = F16["upl_type"][s], F16["upl_group"][s]
up15 = tR == 2; r16 = (t16 == 2) & (g16 >= 40000)
b = np.full(a.shape, 240, np.uint8)
b[tR == 1] = (170, 210, 170); b[tR == 3] = (200, 190, 150)
b[up15 & ~r16] = (120, 150, 230); b[r16 & ~up15] = (240, 150, 60); b[r16 & up15] = (150, 90, 150)
b[cls == 4] = (90, 90, 90); b[cls == 5] = (0, 0, 0); b[wat] = (120, 160, 205)
c = ramp(np.where(tR == 2, FR["upl_peak"][s].astype(np.float64) - zr, 0.0), 0, 2500); c[wat] = (120, 160, 205); c[cls == 5] = (0, 0, 0); c[cls == 4] = (70, 70, 70)
d = ramp(np.where(t16 == 2, F16["upl_peak"][s].astype(np.float64) - zr, 0.0), 0, 2500); d[wat] = (120, 160, 205); d[cls == 5] = (0, 0, 0); d[cls == 4] = (70, 70, 70)
panels = [("v16 membership 0..1 (region boundaries white; ranges grey, lones black)", a),
          (f"uplands: {refl} lone clusters only blue, v16 regions only orange, both purple; fjord green, island tan", b),
          (f"{refl} target peak rise (type 2), 0..2500 m", c), ("v16 target peak rise (type 2), 0..2500 m", d)]
h, w = a.shape[:2]
cv = Image.new("RGB", (2 * (w + 8) + 8, 2 * (h + 26) + 40), (250, 250, 250)); dr = ImageDraw.Draw(cv)
dr.text((8, 6), f"{slug} Stage C, whole sheet at 1/{F} (native aspect), {refl} vs v16 --regions (all-sheet bindings, regional envelope 60 km)", font=f14, fill=(0, 0, 0))
for i, (lab, im) in enumerate(panels):
    r_, c_ = divmod(i, 2); X, Y = 8 + c_ * (w + 8), 30 + r_ * (h + 26)
    pim = Image.fromarray(im); d2 = ImageDraw.Draw(pim)
    if i == 0:
        for k, nm in enumerate(names, 1):
            ys, xs = np.nonzero((rid == k) & (m > 0.5))
            if ys.size:
                d2.text((float(np.median(xs)), float(np.median(ys))), nm, font=f14, fill=(255, 255, 255))
    cv.paste(pim, (X, Y + 18)); dr.text((X, Y), lab, font=f14, fill=(0, 0, 0))
cv.save(outp)
print("wrote", outp, cv.size)
