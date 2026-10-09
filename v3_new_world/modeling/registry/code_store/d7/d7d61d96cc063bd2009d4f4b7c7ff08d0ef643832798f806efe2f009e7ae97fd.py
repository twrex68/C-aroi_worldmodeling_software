"""agent C: per-sheet and per-region statistics of a Stage C v16 --regions field against its v15/v14 reference field:
region cells and km2, cells taken over from reference lone clusters (upl_type 2, groups 10000-19999), the reference
lone-cluster cells kept outside every region (per sheet), the mean-rise p10/50/90 (upl_mean - record), the R100-5 lones
raised (from the v16 table), released pass cols, the run time (from the log).

    python region_stats.py <slug> <v16 field dir> <reference field dir> <log> <out.json>
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, d16, dref, log, outp = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
F = np.load(d16 / f"{slug}_uplift_field.npz"); R = np.load(dref / f"{slug}_uplift_field.npz")
T = json.loads((d16 / f"{slug}_uplift_table.json").read_text(encoding="utf-8")); TR = json.loads((dref / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
part = T["inputs"]["partition"]
zr = np.load(RF / part / f"{slug}_elev_feathered.npy").astype(np.float32)
import cearoi_sheet_geom_v2 as SG  # noqa: E402
geom = SG.sheet_geom(slug)
H, W = zr.shape
ar = geom.area_km2(np.arange(H), np.full(H, W / 2.0)).astype(np.float64)       # per-row cell km2 (the locator's rule)
t16, g16, um16 = F["upl_type"], F["upl_group"], F["upl_mean"]
tR, gR = R["upl_type"], R["upl_group"]
lcR = (tR == 2) & (gR >= 10000) & (gR < 20000)
reg = (t16 == 2) & (g16 >= 40000)
rr = T["uplands_v9"]["regions_v16"]
lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
tt = [re.findall(r"(\d\d):(\d\d):(\d\d)", l_)[0] for l_ in lines if l_.startswith("== START") or l_.startswith("== END")]
secs = None
if len(tt) == 2:
    a_, b_ = [int(h) * 3600 + int(m) * 60 + int(s) for h, m, s in tt]; secs = b_ - a_
out = dict(sheet=slug, field=str(d16), reference=str(dref), run_seconds=secs, region_block_seconds=rr.get("seconds"),
           province_check_max_rel_err=rr["province_check"]["max_rel_err"],
           region_cells=int(reg.sum()), region_km2=round(float((reg * ar[:, None]).sum())),
           taken_from_reference_lone_clusters=int((reg & lcR).sum()), reference_lone_cluster_cells=int(lcR.sum()),
           reference_lone_cluster_cells_kept_outside_regions=int((lcR & ~reg).sum()),
           kept_cells_still_reference_groups=int(((t16 == 2) & (g16 >= 10000) & (g16 < 20000)).sum()),
           upland_px=dict(v16=int((t16 > 0).sum()), reference=int((tR > 0).sum())),
           pass_cols=dict(v16=T["uplands_v9"].get("passes_released_as_cols"), reference=TR["uplands_v9"].get("passes_released_as_cols")),
           lones_R100_5=rr.get("lones_R100_5"), regions={})
for r in rr["regions"]:
    m = reg & (g16 == r["upl_group"])
    rise = (um16 - zr)[m]
    out["regions"][r["region"]] = dict(group=r["upl_group"], kind=r["kind"], tilt=r.get("tilt"), cells=int(m.sum()), km2=round(float((m * ar[:, None]).sum())),
                                       taken_from_reference_lone_clusters=int((m & lcR).sum()), new_upland_cells=int((m & (tR == 0)).sum()),
                                       mean_rise_m_p10_50_90=[round(float(v), 1) for v in np.percentile(rise, (10, 50, 90))] if rise.size else None,
                                       lones_raised=[x for x in (rr.get("lones_R100_5") or {}).get("list", []) if x["region"] == [q["region"] for q in rr["regions"]].index(r["region"]) + 1],
                                       support_km2=r["support_km2"], core_km2=r["core_km2"])
outp.write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "regions"}, indent=0)[:2500])
for k, v in out["regions"].items():
    print(k, {kk: vv for kk, vv in v.items() if kk != "lones_raised"}, "lones raised", [(x["lone"], x["yx"], x["old_summit_m"], x["new_summit_m"]) for x in v["lones_raised"]])
