"""agent C: the Stage C v17 LP field with fjord regions v3 against the field with v2 (stageC_v17_lp_new): per array the
differing cells inside / outside the union of the v2 and v3 footprints; LP-3's fjord cells now, their fit groups and each
group's composition (footprint vs anything else); upl_mean / upl_peak p10/50/90 in the w = 1 core and in the lake band
(the footprint cells whose w the lake taper lowered, = the cells within 30 km of a lake); group 95 now; the Stage C
fjord report (regions, lones raised).   python lp3_v3_analysis.py <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np

AC = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
n3 = np.load(AC / "stageC_v17_lp_v3" / "lp_uplift_field.npz"); n2 = np.load(AC / "stageC_v17_lp_new" / "lp_uplift_field.npz")
T3 = json.loads((AC / "stageC_v17_lp_v3" / "lp_uplift_table.json").read_text(encoding="utf-8"))
T2 = json.loads((AC / "stageC_v17_lp_new" / "lp_uplift_table.json").read_text(encoding="utf-8"))
e2 = np.load(AC / "fjord_regions_v2_ext_lp" / "lp_fjord_regions.npz"); e3 = np.load(AC / "fjord_regions_v3_ext_lp" / "lp_fjord_regions.npz")
E2, E3 = e2["extension"], e3["extension"]; U = E2 | E3
zr = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy").astype(np.float32)
rep = dict(arrays={})
for k in n2.files:
    a, b = n2[k], n3[k]
    d = ~((a == b) | (np.isinf(a) & np.isinf(b))) if a.dtype.kind == "f" else (a != b)
    rep["arrays"][k] = dict(diff=int(d.sum()), in_footprints=int((d & U).sum()), outside=int((d & ~U).sum()))
t3 = n3["upl_type"]; g3 = n3["upl_group"]
fj = E3 & (t3 == 1)
groups = sorted(set(np.unique(g3[fj]).tolist()))
rep["lp3"] = dict(fjord_cells=int(fj.sum()), footprint_types={int(t): int((E3 & (t3 == t)).sum()) for t in np.unique(t3[E3])},
                  removed_by_lake_taper_types_now={int(t): int(((E2 & ~E3) & (t3 == t)).sum()) for t in np.unique(t3[E2 & ~E3])},
                  fit_groups={int(g): dict(cells=int((g3 == g).sum()), in_footprint=int(((g3 == g) & E3).sum()), outside_footprint=int(((g3 == g) & ~E3).sum())) for g in groups},
                  lp3_region_cells=int((g3 == 40000 + 1 + [r["region"] for r in T3["uplands_v9"]["regions_v16"]["regions"]].index("LP-3")).sum()))
core = fj & (e3["w"] >= 0.999)
band = fj & (e3["w"] < e2["w"])
for nm, m in (("core_w1", core), ("lake_band_30km", band)):
    rep["lp3"][nm] = dict(px=int(m.sum()), upl_mean_p10_50_90=[round(float(v), 1) for v in np.percentile(n3["upl_mean"][m], (10, 50, 90))],
                          upl_peak_p10_50_90=[round(float(v), 1) for v in np.percentile(n3["upl_peak"][m], (10, 50, 90))],
                          mean_rise_p10_50_90=[round(float(v), 1) for v in np.percentile((n3["upl_mean"] - zr)[m], (10, 50, 90))],
                          w_p10_50_90=[round(float(v), 4) for v in np.percentile(e3["w"][m], (10, 50, 90))],
                          v2_upl_mean_p10_50_90=[round(float(v), 1) for v in np.percentile(n2["upl_mean"][m], (10, 50, 90))])
g95 = g3 == 95
rep["group95_now"] = dict(cells=int(g95.sum()), in_v2_footprint=int((g95 & E2).sum()), in_v3_footprint=int((g95 & E3).sum()),
                          cols=[int(np.nonzero(g95)[1].min()), int(np.nonzero(g95)[1].max())] if g95.any() else None)
rep["fjord_report"] = dict(v2=T2["uplands_v9"]["fjord"], v3=T3["uplands_v9"]["fjord"])
for k in ("v2", "v3"):
    rep["fjord_report"][k] = {kk: vv for kk, vv in rep["fjord_report"][k].items() if kk != "profile"}
rep["upland_px"] = dict(v2=T2["uplands_v9"]["upland_px"], v3=T3["uplands_v9"]["upland_px"])
rep["regions_lones"] = dict(v2={k: v for k, v in T2["uplands_v9"]["regions_v16"]["lones_R100_5"].items() if k != "list"},
                            v3={k: v for k, v in T3["uplands_v9"]["regions_v16"]["lones_R100_5"].items() if k != "list"})
rep["passes"] = dict(v2=T2["uplands_v9"].get("passes_released_as_cols", {}).get("px"), v3=T3["uplands_v9"].get("passes_released_as_cols", {}).get("px"))
Path(sys.argv[1]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps(rep, indent=1))
