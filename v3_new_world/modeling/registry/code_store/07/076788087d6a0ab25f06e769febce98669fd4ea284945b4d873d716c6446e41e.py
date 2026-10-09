"""agent C unit test of c1_rough_regions_v1 on Ela Tarem: (1) the region membership equals the MAX over its provinces'
memberships exactly (never a sum); (2) no membership on water; (3) no walls in the membership itself -- the largest
jump between 4-neighbour land cells and the gradient per km (p99, max), outside the lake tapers; timing."""
import json
import sys
import time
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
dy, dx = PV["dy"], PV["dx"]
rep = dict(constants=RR.constants())
for reg in RB["regions"]:
    t0 = time.perf_counter()
    R = RR.membership(slug, PV, reg, water, lake, RB["kinds"], return_parts=True)
    y0, y1, x0, x1 = R["bbox"]
    st = np.stack(list(R["parts"].values()))
    mx = st.max(axis=0); sm = st.sum(axis=0)
    m = R["m"].astype(np.float64); wat = water[y0:y1, x0:x1]
    # 4-neighbour jumps between land cells (lake tapers excluded: cells within LAKE_KM of a lake)
    from scipy import ndimage
    near_lake = ndimage.distance_transform_edt(~lake[y0:y1, x0:x1], sampling=(dy, dx)) < RR.LAKE_KM if lake[y0:y1, x0:x1].any() else np.zeros_like(wat)
    ok = ~wat & ~near_lake
    jy = np.abs(np.diff(m, axis=0))[ok[:-1] & ok[1:]]; jx = np.abs(np.diff(m, axis=1))[ok[:, :-1] & ok[:, 1:]]
    gy = np.abs(np.diff(m, axis=0)) / dy; gx = np.abs(np.diff(m, axis=1)) / dx
    g = np.concatenate([gy[ok[:-1] & ok[1:]], gx[ok[:, :-1] & ok[:, 1:]]])
    g = g[g > 0]
    rep[reg["id"]] = dict(seconds=round(time.perf_counter() - t0, 1), max_abs_diff_region_vs_max_parts=float(np.abs(R["m"] - mx).max()),
                          cells_where_sum_of_parts_gt_1=int((sm > 1.0 + 1e-6).sum()), m_on_water_px=int((R["m"][wat] > 0).sum()),
                          max_neighbour_jump=round(float(max(jy.max(), jx.max())), 4),
                          grad_per_km_p50_p99_max=[round(float(np.percentile(g, 50)), 5), round(float(np.percentile(g, 99)), 5), round(float(g.max()), 5)],
                          unwarped_fade_max_grad_per_km_at_min_width=round(1.5 / (0.75 * RR.FADE_KM), 5),
                          support_km2=R["stats"]["support_km2"], full_km2=R["stats"]["full_km2"], core_km2=R["stats"]["core_km2"],
                          geodesic_iterations=R["stats"]["geodesic_iterations"])
    print(reg["id"], rep[reg["id"]], flush=True)
json.dump(rep, open(OUT / "test_max_exact.json", "w"), indent=1)
