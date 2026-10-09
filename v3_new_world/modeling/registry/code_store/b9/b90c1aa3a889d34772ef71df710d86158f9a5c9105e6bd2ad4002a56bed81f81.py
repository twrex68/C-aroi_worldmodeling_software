"""agent_A2 scratch: where is a lone's moat? The closed depressions of the check's region (footprint dilated by the ring),
with the class, domain and protection of each cell deeper than 1 m in the 2-cell ring.
usage: python moat_probe.py <run> <window lone id>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S8 = np.ones((3, 3), bool)


def fill_from_edge(zi, region):
    zi = np.asarray(zi, np.float64)
    inner = region & ndimage.binary_erosion(region, S8)
    mk = np.where(inner, float(zi.max()) + 1e4, zi)
    for _ in range(20000):
        nw = np.where(inner, np.maximum(ndimage.grey_erosion(mk, footprint=S8), zi), zi)
        if np.array_equal(nw, mk):
            break
        mk = nw
    return mk


run, li = Path(sys.argv[1]), int(sys.argv[2])
r = json.loads((run / "report.json").read_text(encoding="utf-8"))
y0, x0, h, w = r["window"]
slug = r["slug"]
cls = np.load(RF / r["partition"] / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
F = np.load(RF / r["field"] / f"{slug}_uplift_field.npz")
prot = F["protect"][y0:y0 + h, x0:x0 + w]
z = np.load(run / f"{slug}_lem.npy").astype(np.float64)
dom = np.load(run / f"{slug}_lem_domain.npy")
zs = np.load(run / f"{slug}_lem_start.npy")
lab = ndimage.label(cls == 5, S8)[0]
m = lab == li
rpx = (r["lone_prominence_v19"] or {"constants": {"ring_px": 3}})["constants"]["ring_px"]
reg = ndimage.binary_dilation(m, S8, rpx)
fz = fill_from_edge(z, reg)
dep = fz - z
inner = ndimage.binary_dilation(m, S8, 2) & ~m
ys, xs = np.nonzero(inner & (dep > 1.0))
print(f"lone {li}: px {int(m.sum())}, ring px {rpx}; moat cells > 1 m: {len(ys)}")
for y, x in zip(ys, xs):
    print(f"  ({y + y0},{x + x0}) cls {cls[y, x]} dom {bool(dom[y, x])} prot {bool(prot[y, x])} lab {lab[y, x]} z {z[y, x]:.1f} start {zs[y, x]:.1f} fill {fz[y, x]:.1f} depth {dep[y, x]:.1f}")
ys, xs = np.nonzero(reg & (dep > 1.0))
print("  the whole depression set in the region:", len(ys), "cells; classes", {int(c): int(n) for c, n in zip(*np.unique(cls[ys, xs], return_counts=True))},
      "dom", int(dom[ys, xs].sum()))
