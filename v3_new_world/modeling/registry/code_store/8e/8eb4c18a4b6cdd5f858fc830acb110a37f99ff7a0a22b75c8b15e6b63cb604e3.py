"""l08: the integrity edits that differ far from the collapse (components with |dEdit| > 5 m): where, how big, how far from the nearest
collapsed cell (km, the sheet's mean step), cut vs fill on each side, the class. Then the same question asked of a CONTROL: the integrity
pass on the Stage F surface with ONE far inland cell lowered by 1 m (an unrelated change) -- if that alone flips large edits, the far
differences are the integrity pass's own order sensitivity (D29), not the collapse.
usage: python l08_farfield.py <run> <slug>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_L")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
TAG = dict(ela_tarem="20260929_r1", karas_guran="20260929_v1")
PART = dict(ela_tarem="partition_20260925_v17e_ela_tarem", karas_guran="partition_20260924_v17d_karas_guran")
run, slug = sys.argv[1], sys.argv[2]
alt = sys.argv[3] if len(sys.argv) > 3 else None          # an alternative "new" pair: <surface npy>,<integrity npy>
F = np.load(RF / f"heights_v17_{TAG[slug]}_{slug}" / f"{slug}_elev_v17.npy").astype(np.float64)
Ic = np.load(RF / f"drainage_integrity_{TAG[slug]}_{slug}" / f"{slug}_elev_integrity.npy").astype(np.float64)
if alt:
    a_, b_ = alt.split(",")
    C = np.load(a_).astype(np.float64)
    In = np.load(b_).astype(np.float64)
else:
    C = np.load(S / "runs" / run / f"collapse_{slug}" / f"{slug}_elev_collapsed.npy").astype(np.float64)
    In = np.load(S / "runs" / run / f"integrity_{slug}" / f"{slug}_elev_integrity.npy").astype(np.float64)
cls = np.load(RF / PART[slug] / f"{slug}_partition.npz")["cls"]
Z = C != F
N = ndimage.binary_dilation(Z, np.ones((3, 3), bool), iterations=4)
eC, eN = Ic - F, In - C
d = np.abs(eN - eC)
d[N] = 0
big = d > 5.0
lab, n = ndimage.label(d > 1e-3, np.ones((3, 3), bool))
idx = np.arange(1, n + 1)
mx = np.asarray(ndimage.maximum(d, lab, idx))
cnt = np.bincount(lab.ravel(), minlength=n + 1)[1:]
dZ = ndimage.distance_transform_edt(~Z) if Z.any() else np.full(Z.shape, np.inf)
rows = []
for j in np.argsort(-mx):
    if mx[j] <= 5.0:
        break
    sl = ndimage.find_objects(lab == j + 1)[0] if False else None
    m = lab == j + 1
    ys, xs = np.nonzero(m)
    k = int(np.argmax(d[ys, xs]))
    y, x = int(ys[k]), int(xs[k])
    rows.append(dict(y=y, x=x, cells=int(cnt[j]), max_diff_m=round(float(mx[j]), 1), cand_edit=round(float(eC[y, x]), 1), new_edit=round(float(eN[y, x]), 1),
                     cls=int(cls[y, x]), cells_from_collapse=round(float(dZ[y, x]), 0)))
print(json.dumps(dict(slug=slug, alt=alt, components_gt5m=len(rows), cells_gt5m=int(big.sum()), rows=rows[:25]), indent=1))
