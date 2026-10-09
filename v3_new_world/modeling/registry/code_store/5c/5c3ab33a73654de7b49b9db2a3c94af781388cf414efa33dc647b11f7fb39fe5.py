"""agent_B2 scratch (D28 evidence, untracked): measures of the Stage D window runs over the bound-region cells.

    python measure.py <window name> <y0> <x0> <run name> [<run name> ...]      (runs under agent_B2/runs/)
Writes runs/measures_<window>.json and prints a table. Region cells = the run's domain & upl_group >= 40000; region hills =
those with cls == 6. Within 5 m = z >= target - 5 (above included). e99 = p99 of (z - upl_mean) / (upl_peak - upl_mean) over
the cells above upl_mean. Relief = 5x5 max - min (the window array).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
RUNS = SP / "runs"
SLUG = "ela_tarem"

wname, y0, x0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
names = sys.argv[4:]
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / f"{SLUG}_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_partition.npz")
H = W = 450
s = (slice(y0, y0 + H), slice(x0, x0 + W))
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]
ut = F["upl_type"][s]
cls = P["cls"][s]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)


def rel5(z):
    return ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)


def stats(z, m, pre=""):
    z = z.astype(np.float64)
    mg = np.maximum(tp - tm, 1e-3)
    ab = m & (z > tm)
    r5 = rel5(z)
    mi = m & (mg >= 25.0)
    out = {
        pre + "within5_field_peak": round(float((z[m] >= tp[m] - 5.0).mean()), 4),
        pre + "band5_field_peak": round(float((np.abs(z[m] - tp[m]) <= 5.0).mean()), 4),
        pre + "within5_field_peak_margin_ge25": round(float((z[mi] >= tp[mi] - 5.0).mean()), 4) if mi.any() else None,
        pre + "band5_field_peak_margin_ge25": round(float((np.abs(z[mi] - tp[mi]) <= 5.0).mean()), 4) if mi.any() else None,
        pre + "margin_lt10_share": round(float((mg[m] < 10.0).mean()), 4),
        pre + "mean_rel_err": round(abs(float(z[m].mean()) - float(tm[m].mean())) / float(tm[m].mean()), 4),
        pre + "e99": round(float(np.percentile(((z - tm) / mg)[ab], 99)), 3) if ab.any() else None,
        pre + "relief5_p10_p50_p90": [round(float(np.percentile(r5[m], q)), 1) for q in (10, 50, 90)],
        pre + "above_peak_share": round(float((z[m] > tp[m] + 0.01).mean()), 4),
        pre + "minus_record_p50_p90": [round(float(np.percentile((z - zr)[m], q)), 1) for q in (50, 90)],
    }
    return out


res = dict(window=[y0, x0, H, W], runs={})
dom0 = None
lem = {}
for nm in names:
    d = RUNS / nm
    z = np.load(d / f"{SLUG}_lem.npy"); lem[nm] = z
    raw = np.load(d / f"{SLUG}_lem_raw.npy")
    dom = np.load(d / f"{SLUG}_lem_domain.npy")
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    reg = dom & (ug >= 40000)
    rh = reg & (cls == 6)
    t2 = dom & (ut == 2)
    row = dict(seconds=rep["seconds"], region_px=int(reg.sum()), region_hill_px=int(rh.sum()), type2_px=int(t2.sum()))
    for lab, m in (("region", reg), ("region_hills", rh), ("type2", t2)):
        row[lab] = stats(z, m)
        row[lab].update(stats(raw, m, "raw_"))
    row["record_vs_field"] = {lab: stats(zr, m) for lab, m in (("region", reg), ("region_hills", rh), ("type2", t2))}
    row["record_type2_relief5_p10_p50_p90"] = [round(float(np.percentile(rel5(zr)[t2], q)), 1) for q in (10, 50, 90)]
    row["record_region_hills_relief5_p10_p50_p90"] = [round(float(np.percentile(rel5(zr)[rh], q)), 1) for q in (10, 50, 90)]
    row["record_region_relief5_p10_p50_p90"] = [round(float(np.percentile(rel5(zr)[reg], q)), 1) for q in (10, 50, 90)]
    upf = rep.get("upland_peak_fit_v21")
    if upf and upf.get("final"):
        fin = upf["final"]
        row["driver_within5_ceiling"] = {k: fin[k]["within5_ceiling"] for k in ("regions", "region_hills", "lone_cluster") if k in fin}
        row["driver_final"] = {k: v for k, v in fin.items() if k != "groups"}
        row["driver_groups_final"] = fin.get("groups")
        row["peak_fit"] = {k: v for k, v in upf.items() if k != "final"}
    uh = rep.get("upland_u_headroom_v21")
    if uh:
        row["u_headroom"] = uh
    row["uplands_v10"] = rep.get("uplands_v10")
    row["gates"] = rep.get("gates"); row["all_green"] = rep.get("all_green")
    row["steps"] = rep.get("steps")
    res["runs"][nm] = row
# the null path
base = [n for n in names if n.endswith("_v20")]
if base:
    for nm in names:
        if "null" in nm:
            res["runs"][nm]["bit_exact_vs_v20"] = bool(np.array_equal(lem[base[0]], lem[nm]))
(RUNS / f"measures_{wname}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(f"== {wname} window {y0},{x0} 450x450")
for nm, r in res["runs"].items():
    print(nm, "sec", r["seconds"], "bit-exact" if r.get("bit_exact_vs_v20") else "", "all_green", r["all_green"])
    for lab in ("region", "region_hills", "type2"):
        q = r[lab]
        if lab == "type2" and r["type2_px"] == r["region_px"]:
            continue
        pxl = {"region": r["region_px"], "region_hills": r["region_hill_px"], "type2": r["type2_px"]}[lab]
        wck = {"region": "regions", "region_hills": "region_hills", "type2": "lone_cluster"}[lab]
        print(f"  {lab:13s} px {pxl:7d} w5peak {q['within5_field_peak']:.4f} "
              f"w5ceil {r.get('driver_within5_ceiling', {}).get(wck)} relerr {q['mean_rel_err']:.4f} e99 {q['e99']} "
              f"rel5 {q['relief5_p10_p50_p90']} rec {r[{'region': 'record_region_relief5_p10_p50_p90', 'region_hills': 'record_region_hills_relief5_p10_p50_p90', 'type2': 'record_type2_relief5_p10_p50_p90'}[lab]]} "
              f"raw rel5 {q['raw_relief5_p10_p50_p90']} raw-rec {q['raw_minus_record_p50_p90']} fin-rec {q['minus_record_p50_p90']} >peak {q['above_peak_share']}")
        print(f"  {'':13s} band5 {q['band5_field_peak']} | margin>=25: w5 {q['within5_field_peak_margin_ge25']} band5 {q['band5_field_peak_margin_ge25']} | "
              f"margin<10 share {q['margin_lt10_share']} | record: w5 {r['record_vs_field'][lab]['within5_field_peak']} band5 {r['record_vs_field'][lab]['band5_field_peak']}")
