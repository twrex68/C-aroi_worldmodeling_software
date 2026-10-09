"""Scratch (agent_I): why a new closed basin survives the repair (debug)."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import cearoi_erosion_v6 as E5
RF = PROJ / "intermediates/rf1"
slug, lem, fld, part, outd = sys.argv[1:6]
ya, xa, yb, xb = [int(v) for v in sys.argv[6:10]]
zi = np.load(RF / lem / f"{slug}_lem.npy")[ya:yb, xa:xb].astype(np.float64)
zo = np.load(Path(outd) / f"{slug}_seam_graded.npy")[ya:yb, xa:xb].astype(np.float64)
P = np.load(RF / part / f"{slug}_partition.npz")
cls = P["cls"][ya:yb, xa:xb]; lake = P["lake_id"][ya:yb, xa:xb]
F = np.load(RF / fld / f"{slug}_uplift_field.npz")
ceil = F["ceiling"][ya:yb, xa:xb]; prot = F["protect"][ya:yb, xa:xb]
water = np.isin(cls, (0, 1, 2, 3)) | (lake > 0)
seeds = water.copy(); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
din = (E5.fill_epsilon(zi, seeds, 1e-4, np.ones(8), False).reshape(zi.shape) - zi) > 0.5
zfo = E5.fill_epsilon(zo, seeds, 1e-4, np.ones(8), False).reshape(zo.shape)
dout = (zfo - zo) > 0.5
lab, n = ndimage.label(dout, np.ones((3, 3), bool))
for j in range(1, n + 1):
    m = lab == j
    if (m & din).any() or m.sum() < 5:
        continue
    yy, xx = np.nonzero(m)
    print("basin", j, "px", m.sum(), "at", ya + yy.min(), xa + xx.min(), "spill", round(float(zfo[m].max()), 1))
    for y, x in list(zip(yy, xx))[:8]:
        print("  cell", ya + y, xa + x, "cls", cls[y, x], "zin", round(zi[y, x], 1), "zout", round(zo[y, x], 1), "ceil", round(float(ceil[y, x]), 1), "prot", prot[y, x])
    rim = ndimage.binary_dilation(m, np.ones((3, 3), bool)) & ~m
    ry, rx = np.nonzero(rim)
    k = np.argmin(zo[rim])
    print("  lowest rim", ya + ry[k], xa + rx[k], "cls", cls[ry[k], rx[k]], "zin", round(zi[ry[k], rx[k]], 1), "zout", round(zo[ry[k], rx[k]], 1), "changed", zi[ry[k], rx[k]] != zo[ry[k], rx[k]], "ceil", ceil[ry[k], rx[k]])
