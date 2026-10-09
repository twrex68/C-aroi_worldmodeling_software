"""Agent M scratch: a re-run tile checkpoint against the candidate's: the differing cells by inventory body.
usage: python cmp_tile.py <slug> <partition> <candidate tile npz> <new tile npz>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, part, fa, fb = sys.argv[1:5]
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake_id = P["cls"], P["lake_id"]
land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
lab, n = ndimage.label(land, np.ones((3, 3), bool))
with np.load(fa) as A, np.load(fb) as B:
    za, zb = A["z"], B["z"]; ba, bb = [int(v) for v in A["bbox"]], [int(v) for v in B["bbox"]]
    ma, mb = json.loads(str(A["meta"])), json.loads(str(B["meta"]))
print("bbox", ba, bb, "equal" if ba == bb else "DIFFER", "| own px", ma["own_px"], mb["own_px"], "| steps", ma["steps"], mb["steps"], "| seconds", ma["seconds"], mb["seconds"])
print("sig equal:", ma["sig"] == mb["sig"])
y0, y1, x0, x1 = ba
d = za != zb
L = lab[y0:y1, x0:x1]
u, c = np.unique(L[d], return_counts=True)
print(f"z cells differing: {int(d.sum())} of {d.size}; by inventory body: {dict(zip([int(v) for v in u], [int(v) for v in c]))}")
if d.any():
    dv = zb[d].astype(np.float64) - za[d].astype(np.float64)
    print(f"  delta min/max {dv.min():.4g}/{dv.max():.4g}")
