"""agent C: c1_rough_regions_v2 (running minimum + the interpolation fix) against v1, cell by cell, on every region of the
given sheets: every cell where v1's distance is a clean bilinear/nearest value must be bit-identical in v2; the cells
that differ must be exactly v1's sentinel-contaminated ones (v1 distance >= 5e5 km); the membership change there
(pinholes filled), and whether fm / fp / tf / core / bbox / stats are unchanged. python ... <slug> [slug ...]"""
import json
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as R1  # noqa: E402
import c1_rough_regions_v2 as R2  # noqa: E402

AC = Path(__file__).resolve().parent
BF = AC / "rough_region_bindings_all_v1.json"
rep = {}
for slug in sys.argv[1:]:
    PV = RP.recompute(slug)
    rb = R1.load_bindings(BF, slug)
    P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
    water = np.isin(cls, (0, 1, 2, 3)) | lake
    for reg in rb["regions"]:
        if len(reg["provinces"]) > 80:
            rep[f"{slug}:{reg['id']}"] = "skipped: v1 cannot hold it"; continue
        a = R1.membership(slug, PV, reg, water, lake, rb["kinds"])
        b = R2.membership(slug, PV, reg, water, lake, rb["kinds"])
        da, db = a["dist_km"].astype(np.float64), b["dist_km"].astype(np.float64)
        diff = da != db
        contaminated = da >= 5e5
        dm = b["m"].astype(np.float64) - a["m"].astype(np.float64)
        r = dict(same_bbox=tuple(a["bbox"]) == tuple(b["bbox"]),
                 fm_fp_tf_core_equal=all(bool(np.array_equal(a[k], b[k])) for k in ("fm", "fp", "tf", "core")),
                 v1_contaminated_cells=int(contaminated.sum()), dist_diff_cells=int(diff.sum()),
                 dist_diff_only_at_contaminated=bool(not (diff & ~contaminated).any()),
                 membership_diff_cells=int((dm != 0).sum()), membership_raised_cells=int((dm > 0).sum()), membership_lowered_cells=int((dm < 0).sum()),
                 max_membership_gain=round(float(dm.max()), 4) if dm.size else 0.0,
                 support_gained_px=int(((b["m"] > R2.M_MIN) & ~(a["m"] > R2.M_MIN)).sum()), support_lost_px=int((~(b["m"] > R2.M_MIN) & (a["m"] > R2.M_MIN)).sum()),
                 v1_support_km2=a["stats"]["support_km2"], v2_support_km2=b["stats"]["support_km2"])
        rep[f"{slug}:{reg['id']}"] = r
        print(slug, reg["id"], r, flush=True)
        del a, b
out = AC / f"test_regions_v2_vs_v1_{'_'.join(sys.argv[1:])}.json"
out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("->", out)
