"""agent C: pick the LP window's cross-sections from the data -- the centroid of the LP-RC51 / LP-RC14 overlap (the join),
the classes along that row (the LP-R03 range edge to the west, the plain to the east), and a column through the join."""
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as RR  # noqa: E402

AC = Path(__file__).resolve().parent
slug = "lp"; y0, x0, h, w = 3600, 2650, 500, 500
PV = RP.recompute(slug)
rb = RR.load_bindings(AC / "rough_region_bindings_all_v1.json", slug)
P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2, 3)) | lake
reg = next(r for r in rb["regions"] if r["id"] == "LP-7")
R = RR.membership(slug, PV, reg, water, lake, rb["kinds"], return_parts=True)
by0, by1, bx0, bx1 = R["bbox"]
cut = lambda a: a[y0 - by0:y0 - by0 + h, x0 - bx0:x0 - bx0 + w]  # noqa: E731
ma, mb = cut(R["parts"]["LP-RC51"]), cut(R["parts"]["LP-RC14"]); m = cut(R["m"])
o = (ma > 0.01) & (mb > 0.01)
ys, xs = np.nonzero(o)
cy, cx = int(ys.mean()) + y0, int(xs.mean()) + x0
print("overlap centroid", cy, cx, "px", int(o.sum()), "membership there", float(m[cy - y0, cx - x0]), "min m in overlap", float(m[o].min()))
row = cls[cy, x0:x0 + w]
print("row classes runs:", [(int(x0 + i), int(c)) for i, c in enumerate(row) if i == 0 or c != row[i - 1]][:40])
col = cls[y0:y0 + h, cx]
print("col classes runs:", [(int(y0 + i), int(c)) for i, c in enumerate(col) if i == 0 or c != col[i - 1]][:40])
print("row membership every 25 px:", [round(float(v), 2) for v in m[cy - y0, ::25]])
print("col membership every 25 px:", [round(float(v), 2) for v in m[::25, cx - x0]])
