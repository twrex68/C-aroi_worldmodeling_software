"""agent C unit test: NO JOINS ACROSS WATER. For each ET region, the land cells that lie within 60 km of the region's cores
in a STRAIGHT line (Euclidean) but whose over-land (geodesic) distance is more than twice that or unreachable -- ground a
straight-line fade would have raised across a bay, strait or lake -- and the membership the v16 helper gives them."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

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
rep = {}
for reg in RB["regions"]:
    R = RR.membership(slug, PV, reg, water, lake, RB["kinds"])
    y0, y1, x0, x1 = R["bbox"]
    wat = water[y0:y1, x0:x1]
    de = ndimage.distance_transform_edt(~R["core"], sampling=(PV["dy"], PV["dx"]))
    dg = R["dist_km"].astype(np.float64); dg = np.where(dg < 0, np.inf, dg)
    across = ~wat & (de <= 60.0) & (dg > 2.0 * de + 20.0)
    rep[reg["id"]] = dict(land_within_60km_straight_px=int((~wat & (de <= 60.0)).sum()), across_water_px=int(across.sum()),
                          across_water_membership_max=round(float(R["m"][across].max()), 4) if across.any() else None,
                          across_water_membership_gt_0p05_px=int((R["m"][across] > 0.05).sum()) if across.any() else 0)
    print(reg["id"], rep[reg["id"]], flush=True)
json.dump(rep, open(OUT / "test_water_block.json", "w"), indent=1)
