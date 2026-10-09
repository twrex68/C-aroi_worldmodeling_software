"""agent C: c1_rough_regions_v2.membership against v1 on every region of the given sheets (all-sheet bindings):
every returned array (m, core, fm, fp, tf, dist_km) np.array_equal, the stats equal, and with return_parts=True the
per-province memberships equal; v2's running parts_max equals v1's max over the parts. python ... <slug> [slug ...]"""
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
        a = R1.membership(slug, PV, reg, water, lake, rb["kinds"], return_parts=True)
        b = R2.membership(slug, PV, reg, water, lake, rb["kinds"], return_parts=True)
        eq = {k: bool(np.array_equal(a[k], b[k])) for k in ("m", "core", "fm", "fp", "tf", "dist_km")}
        eq["bbox"] = tuple(a["bbox"]) == tuple(b["bbox"])
        eq["stats"] = json.dumps(a["stats"], sort_keys=True) == json.dumps(b["stats"], sort_keys=True)
        eq["parts"] = set(a["parts"]) == set(b["parts"]) and all(np.array_equal(a["parts"][p], b["parts"][p]) for p in a["parts"])
        eq["parts_max_vs_v1_max"] = bool(np.array_equal(np.max(np.stack(list(a["parts"].values())), axis=0), b["parts_max"]))
        rep[f"{slug}:{reg['id']}"] = dict(all_equal=all(eq.values()), **eq)
        print(slug, reg["id"], rep[f"{slug}:{reg['id']}"], flush=True)
        del a, b
out = AC / f"test_regions_v2_equals_v1_{'_'.join(sys.argv[1:])}.json"
out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("ALL_EQUAL", all(v["all_equal"] for v in rep.values()), "->", out)
