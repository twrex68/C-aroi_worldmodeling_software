"""agent C: zoom plate of the carved window runs (v15 | v16 local | v16 regional envelope) on a native crop, physical
proportions, fixed light, optional vertical exaggeration, plus the v16 membership contour (0.05 / 0.5 / 0.95).

    python zoom_plate_v2.py <cy0> <cx0> <ch> <cw> <kmpx> <exag> <out.png> <slug> <part> <wy0> <wx0> <v16 field dir> <ref label> <ref lem> <v16 lem>
(v2: any sheet)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

SC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SC)); sys.path.insert(0, str(SC / "_s12_patchers" / "scratch_2026-09-25"))
from render_phys import phys, tint_shade  # noqa: E402

AC = Path(__file__).resolve().parent
RF = SC.parent / "intermediates/rf1"
cy0, cx0, ch, cw = (int(v) for v in sys.argv[1:5]); kmpx = float(sys.argv[5]); exag = float(sys.argv[6]); outp = sys.argv[7]
slug, PART, WY0, WX0 = sys.argv[8], sys.argv[9], int(sys.argv[10]), int(sys.argv[11])
F16D, REFL, REFLEM, V16LEM = sys.argv[12], sys.argv[13], sys.argv[14], sys.argv[15]
P = np.load(RF / PART / f"{slug}_partition.npz")
sw = (slice(cy0, cy0 + ch), slice(cx0, cx0 + cw))
water = np.isin(P["cls"][sw], (0, 1, 2)) | (P["lake_id"][sw] > 0)
zr = np.load(RF / PART / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
m16 = np.load(AC / F16D / f"{slug}_uplift_field.npz")["region_m"][sw].astype(np.float64)
f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
ims = []
for lab, d in (("record (partition)", None), (f"{REFL} -> driver v18", REFLEM), ("v16 (regional envelope 60 km) -> driver v18", V16LEM)):
    if d is None:
        z = zr
    else:
        z = np.load(AC / d / f"{slug}_lem.npy")[cy0 - WY0:cy0 - WY0 + ch, cx0 - WX0:cx0 - WX0 + cw].astype(np.float64)
    zp, wp, inside = phys(z, water, slug, cy0, cx0, kmpx)
    im = tint_shade(zp, wp, kmpx, exag); im[~inside] = (230, 230, 230)
    mp, _, _ = phys(m16, water, slug, cy0, cx0, kmpx)
    for lev, col in ((0.05, (40, 40, 200)), (0.5, (230, 30, 200)), (0.95, (200, 30, 30))):
        e = (mp >= lev) & ~ndimage.binary_erosion(mp >= lev)
        im[e] = col
    ims.append((lab, Image.fromarray(im)))
Wp, Hp = ims[0][1].size
cv = Image.new("RGB", (2 * (Wp + 10) + 10, 2 * (Hp + 26) + 44), (250, 250, 250)); dr = ImageDraw.Draw(cv)
dr.text((10, 6), f"{slug} native crop {cy0},{cx0} {ch}x{cw}, {kmpx} km/px, exaggeration x{exag}; v16 membership contours 0.05 blue / 0.5 magenta / 0.95 red", font=f14, fill=(0, 0, 0))
for i, (lab, im) in enumerate(ims):
    r, c = divmod(i, 2); X, Y = 10 + c * (Wp + 10), 30 + r * (Hp + 26)
    dr.text((X, Y), lab, font=f14, fill=(0, 0, 0)); cv.paste(im, (X, Y + 18))
cv.save(outp)
print("wrote", outp, cv.size)
