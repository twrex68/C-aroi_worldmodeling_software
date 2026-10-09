"""agent C: the fjord-regions v3 proofs. (1) v3 without --extend == rf1 v1 (every array); (2) v3 --extend vs v1: equal
outside the v3 footprint; (3) v3 --extend vs the v2 --extend run: region (1 -> 2 on the whole v2 footprint; 0 where the
lake taper removed cells), t, w per cell class of change; w lowered only where the lake taper applies (within 30 km of a
lake), nowhere raised; (4) the lake-taper band (cells within 30 km of a lake, geodesic, from the v3 report) w stats.
    python fjord_compare_v3.py <v3 null dir> <v3 ext dir> <v2 ext dir> <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
v1 = np.load(RF / "fjord_regions_20260926_v1_lp" / "lp_fjord_regions.npz")
n3 = np.load(Path(sys.argv[1]) / "lp_fjord_regions.npz"); e3 = np.load(Path(sys.argv[2]) / "lp_fjord_regions.npz"); e2 = np.load(Path(sys.argv[3]) / "lp_fjord_regions.npz")
rep = {}
rep["null_equal_v1"] = {k: bool(np.array_equal(v1[k], n3[k]) and v1[k].dtype == n3[k].dtype) for k in v1.files}
rep["null_keys_equal"] = sorted(v1.files) == sorted(n3.files)
E3, E2 = e3["extension"], e2["extension"]
rep["v3_vs_v1_outside_v3_footprint_equal"] = {k: bool(np.array_equal(v1[k][~E3], e3[k][~E3])) for k in v1.files}
rep["footprints"] = dict(v2_px=int(E2.sum()), v3_px=int(E3.sum()), v3_subset_of_v2=bool(not (E3 & ~E2).any()), removed_px=int((E2 & ~E3).sum()))
rep["v3_vs_v2"] = {}
for k in ("region", "t", "w"):
    d = e2[k] != e3[k]
    rep["v3_vs_v2"][k] = dict(diff=int(d.sum()), outside_v2_footprint=int((d & ~E2).sum()), in_v3_footprint=int((d & E3).sum()), in_removed=int((d & E2 & ~E3).sum()))
rep["v3_vs_v2"]["region_values_v3_on_footprint"] = sorted(set(np.unique(e3["region"][E3]).tolist()))
rep["v3_vs_v2"]["region_values_v3_on_removed"] = sorted(set(np.unique(e3["region"][E2 & ~E3]).tolist()))
rep["v3_vs_v2"]["t_values_v3_on_footprint"] = sorted(set(np.unique(e3["t"][E3]).tolist()))
lw = E3 & (e3["w"] < e2["w"])
rep["v3_vs_v2"]["w_lowered_px"] = int(lw.sum()); rep["v3_vs_v2"]["w_raised_px"] = int((E3 & (e3["w"] > e2["w"])).sum())
rep["v3_vs_v2"]["w_equal_on_footprint_px"] = int((E3 & (e3["w"] == e2["w"])).sum())
rep["v3_vs_v2"]["w_lowered_by_p10_50_90"] = [round(float(v), 4) for v in np.percentile((e2["w"] - e3["w"])[lw], (10, 50, 90))] if lw.any() else None
rep["v3_report_lake_taper"] = json.loads((Path(sys.argv[2]) / "fjord_regions.json").read_text(encoding="utf-8"))["extension_v2"]["lake_taper_v3"]
Path(sys.argv[4]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps(rep, indent=1))
