"""agent C: count the cells hit by the c1_rough_regions_v1 interpolation defect -- a bilinear distance that mixed the
BIG sentinel (1e7) with a weight < 0.5 passes the 'dlin < 0.5 BIG' test (c1_rough_regions_v1.py:213-216) and gives a
finite distance of 1e5..5e6 km, so the membership there is 0 (a hole) where the neighbours carry membership. Per region:
cells with 1e4 < d < 5e6 km on land, and of those the cells whose nearest-neighbour distance (the fallback) would be
within reach (the membership lost). python count_big_interp.py <slug> [...]"""
import json
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as R1  # noqa: E402

AC = Path(__file__).resolve().parent
out = {}
for slug in sys.argv[1:]:
    PV = RP.recompute(slug)
    rb = R1.load_bindings(AC / "rough_region_bindings_all_v1.json", slug)
    P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
    water = np.isin(cls, (0, 1, 2, 3)) | lake
    for reg in rb["regions"]:
        if len(reg["provinces"]) > 80:
            out[f"{slug}:{reg['id']}"] = "skipped (v1 cannot hold it)"; continue
        R = R1.membership(slug, PV, reg, water, lake, rb["kinds"])
        y0, y1, x0, x1 = R["bbox"]
        d = R["dist_km"].astype(np.float64); wat = water[y0:y1, x0:x1]
        bad = ~wat & (d > 1e4)
        out[f"{slug}:{reg['id']}"] = dict(cells=int(bad.sum()), examples=[[int(a + y0), int(b + x0)] for a, b in np.argwhere(bad)[:3]])
        print(slug, reg["id"], out[f"{slug}:{reg['id']}"], flush=True)
(AC / f"count_big_interp_{'_'.join(sys.argv[1:])}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
