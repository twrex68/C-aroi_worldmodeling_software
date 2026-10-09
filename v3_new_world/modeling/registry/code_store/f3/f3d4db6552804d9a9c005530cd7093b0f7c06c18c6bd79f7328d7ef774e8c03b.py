"""Agent M scratch: the changes of a rebuilt Stage D lem OUTSIDE the rebuilt island -- size distribution and the field's
upland type / group of the changed cells.
usage: python spread.py <slug> <partition> <body> <field dir> <ref lem dir> <test lem dir>"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, part, body = sys.argv[1], sys.argv[2], int(sys.argv[3])
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake_id = P["cls"], P["lake_id"]
land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
lab, n = ndimage.label(land, np.ones((3, 3), bool))
F = np.load(Path(sys.argv[4]) / f"{slug}_uplift_field.npz")
ut, ug = F["upl_type"], F["upl_group"]
A = np.load(Path(sys.argv[5]) / f"{slug}_lem.npy"); B = np.load(Path(sys.argv[6]) / f"{slug}_lem.npy")
isl = lab == body
d = (A != B) & ~isl
dv = np.abs(B[d].astype(np.float64) - A[d].astype(np.float64))
print(f"outside body {body}: {int(d.sum())} cells changed; |delta| p50 {np.median(dv):.4g}, p99 {np.percentile(dv, 99):.4g}, max {dv.max():.4g} m")
for t in (0.001, 0.01, 0.1, 1.0, 10.0):
    print(f"   > {t} m: {int((dv > t).sum())}")
u, c = np.unique(ut[d], return_counts=True); print("   by upl_type:", dict(zip(u.tolist(), c.tolist())))
u, c = np.unique(ug[d], return_counts=True); o = np.argsort(-c)[:10]; print("   by upl_group (top 10):", dict(zip(u[o].tolist(), c[o].tolist())))
gi = np.unique(ug[isl]); print(f"   the island's own upl_groups: {gi.tolist()}; island cells by type {dict(zip(*[v.tolist() for v in np.unique(ut[isl], return_counts=True)]))}")
big = d & (np.abs(B.astype(np.float64) - A.astype(np.float64)) > 1.0)
if big.any():
    ys, xs = np.nonzero(big); print(f"   cells > 1 m: bbox y {ys.min()}..{ys.max()} x {xs.min()}..{xs.max()}; types {dict(zip(*[v.tolist() for v in np.unique(ut[big], return_counts=True)]))}; groups {dict(zip(*[v.tolist() for v in np.unique(ug[big], return_counts=True)]))}")
