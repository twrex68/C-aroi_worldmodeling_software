"""agent C diagnostic: which province's membership makes the vertical cut at (3147, 3565-3567) in ET-1?"""
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as RR  # noqa: E402

OUT = Path(__file__).resolve().parent
slug = "ela_tarem"
RB = RR.load_bindings(OUT / "rough_region_bindings_et_v1.json", slug)
PV = RP.recompute(slug)
P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2, 3)) | lake
reg = RB["regions"][0]
R = RR.membership(slug, PV, reg, water, lake, RB["kinds"], return_parts=True)
y0, y1, x0, x1 = R["bbox"]
yy, xx = 3147 - y0, np.arange(3560, 3572) - x0
print("region m", np.round(R["m"][yy, xx], 3))
print("dist", np.round(R["dist_km"][yy, xx], 1))
for pid, mp in R["parts"].items():
    print(pid, np.round(mp[yy, xx], 3))
Q = PV["Q"]
for pid in reg["provinces"]:
    lb = PV["patches"][pid]["label"]
    cq = PV["coreq"] & (PV["labq"] == lb)
    ys, xs = np.nonzero(cq)
    print(pid, "core q bbox", ys.min(), ys.max(), xs.min(), xs.max(), "native x", xs.min() * Q, xs.max() * Q)
print("region q box", y0 // Q, y1 // Q, x0 // Q, x1 // Q)
