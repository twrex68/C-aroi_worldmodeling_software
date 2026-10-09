"""agent C (second version: c1_rough_regions_v2, land-land jumps): verify the all-sheet bindings on EVERY sheet -- (1) the province recompute (c1_rough_provinces_v1) against the
sheet's ledger km2 (threshold 0.5%, as v16 refuses above it: l3_uplift_field_v16.py:877); (2) every bound id exists,
no province is bound twice (c1_rough_regions_v1.load_bindings refuses it); (3) every region's membership builds: core,
support and full km2, no membership on water, exact max over provinces, the largest neighbour jump, time.

    python verify_bindings_all.py [slug ...]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v2 as RR  # noqa: E402   (v1 cannot hold KE-2: 81.1 GiB; v2 = v1 on ET and LP, test_regions_v2_equals_v1)
from scipy import ndimage  # noqa: E402

AC = Path(__file__).resolve().parent
BF = AC / "rough_region_bindings_all_v1.json"
B = json.loads(BF.read_text(encoding="utf-8"))
slugs = sys.argv[1:] or sorted({r["sheet"] for r in B["regions"].values()})
out = {}
for slug in slugs:
    t0 = time.perf_counter()
    PV = RP.recompute(slug)
    rb = RR.load_bindings(BF, slug)
    P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
    water = np.isin(cls, (0, 1, 2, 3)) | lake
    worst = max(PV["check"], key=lambda c: c["rel_err"])
    rep = dict(partition=PV["partition"], shape=list(cls.shape), cell_km=[round(PV["dy"], 4), round(PV["dx"], 4)], ledger_provinces=len(PV["check"]),
               max_rel_err=PV["max_rel_err"], worst=worst, same_method=PV["same_method"], recompute_s=round(time.perf_counter() - t0, 1), regions={})
    for reg in rb["regions"]:
        t1 = time.perf_counter()
        missing = [p for p in reg["provinces"] if p not in PV["patches"]]
        if missing:
            rep["regions"][reg["id"]] = dict(missing=missing); continue
        R = RR.membership(slug, PV, reg, water, lake, rb["kinds"], return_parts="max")
        y0, y1, x0, x1 = R["bbox"]
        m = R["m"].astype(np.float64); wat = water[y0:y1, x0:x1]
        mx = R["parts_max"]
        lk_ = lake[y0:y1, x0:x1]
        near_lake = (ndimage.distance_transform_edt(~lk_, sampling=(PV["dy"], PV["dx"])) < RR.LAKE_KM) if lk_.any() else np.zeros_like(wat)
        ok_ = ~wat & ~near_lake   # land-land pairs outside the lake tapers (a coast is a jump to water, not a wall)
        jy_ = np.abs(np.diff(m, axis=0))[ok_[:-1] & ok_[1:]]; jx_ = np.abs(np.diff(m, axis=1))[ok_[:, :-1] & ok_[:, 1:]]
        jump = max(float(jy_.max()) if jy_.size else 0.0, float(jx_.max()) if jx_.size else 0.0)
        rep["regions"][reg["id"]] = dict(provinces=len(reg["provinces"]), kind=reg["kind"], tilt=reg["tilt"], core_km2=R["stats"]["core_km2"],
                                         support_km2=R["stats"]["support_km2"], full_km2=R["stats"]["full_km2"], lake_taper_px=R["stats"]["lake_taper_px"],
                                         m_on_water_px=int((R["m"][wat] > 0).sum()), max_diff_vs_max_of_provinces=float(np.abs(R["m"] - mx).max()),
                                         max_land_neighbour_jump=round(jump, 4), cells_sum_of_provinces_gt_1=int((R['parts_sum'] > 1.0 + 1e-6).sum()), seconds=round(time.perf_counter() - t1, 1))
        del R, m, mx
    out[slug] = rep
    print(slug, {k: v for k, v in rep.items() if k != "regions"}, flush=True)
    for k, v in rep["regions"].items():
        print("   ", k, v, flush=True)
    del PV
fn = AC / ("verify_bindings_all.json" if not sys.argv[1:] else f"verify_bindings_{'_'.join(slugs)}.json")
fn.write_text(json.dumps(out, indent=1), encoding="utf-8")
print("wrote", fn)
