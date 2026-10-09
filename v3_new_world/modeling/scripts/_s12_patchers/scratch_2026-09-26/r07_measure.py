"""Scratch (2026-09-26): measure and plate the ET-R07 combing tests (texture coherence vs the ETOPO ranges; physical-
proportion hillshade side by side).

    python r07_measure.py <out.png> <label=path[@y0,x0]> ...      (path: a heights .npy; @y0,x0 = its window origin)
"""
import sys
from pathlib import Path

import os

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scratch_2026-09-25"))
import texture_coherence_probe as T  # noqa: E402
from render_phys import phys, tint_shade  # noqa: E402

WY0, WX0, WH, WW = 6060, 3480, 380, 470          # the test window (native)
SITE = ("R07core", 6250, 3715)
SIZE = 300
KMPX = float(os.environ.get("R07_KMPX", "1.05"))

out = sys.argv[1]
panels = []
for spec in sys.argv[2:]:
    lab, rest = spec.split("=", 1)
    if "@" in rest:
        p, o = rest.split("@"); oy, ox = (int(v) for v in o.split(","))
    else:
        p, oy, ox = rest, 0, 0
    b, s = T.build_crops(p, "ela_tarem", [SITE], size=SIZE, origin=(oy, ox))
    st = b[SITE[0]]
    z = np.load(p, mmap_mode="r")
    zc = np.asarray(z[WY0 - oy:WY0 - oy + WH, WX0 - ox:WX0 - ox + WW], np.float64)
    zp, wp, inside = phys(zc, zc <= 0, "ela_tarem", WY0, WX0, KMPX)
    im = tint_shade(zp, wp, KMPX)
    im[~inside] = (230, 230, 230)
    pim = Image.fromarray(im)
    txt = f"{lab}: coherence p50 {st.get('coh_p50')} (Earth ranges 0.27-0.37), axis lock {st.get('axis_lock')}"
    ImageDraw.Draw(pim).rectangle((0, 0, 8 + 6 * len(txt), 16), fill=(255, 255, 255))
    ImageDraw.Draw(pim).text((4, 3), txt, fill=(0, 0, 0))
    panels.append(np.asarray(pim))
    print(lab, st)
h = max(p_.shape[0] for p_ in panels)
cols = 2
rows = (len(panels) + cols - 1) // cols
w = max(p_.shape[1] for p_ in panels)
cv = np.full((rows * (h + 6), cols * (w + 6), 3), 245, np.uint8)
for i, p_ in enumerate(panels):
    r, c = divmod(i, cols)
    cv[r * (h + 6):r * (h + 6) + p_.shape[0], c * (w + 6):c * (w + 6) + p_.shape[1]] = p_
Image.fromarray(cv).save(out)
print("wrote", out)
