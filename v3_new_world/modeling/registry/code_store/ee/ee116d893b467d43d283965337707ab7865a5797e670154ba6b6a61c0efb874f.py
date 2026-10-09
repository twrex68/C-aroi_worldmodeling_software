"""agent C: what the two R103 changes do to the LP Stage C field, against the tracked rf1/uplift_field_20260926_v5_lp.
 Fields: new = fjord v2 (LP-3 extension) + regions v2 (LP-8 drop 0.3); fjordonly = fjord v2 + regions v1 (tracked);
 bindonly = fjord v1 + regions v2. Per array: the cells that differ from v5, split into (a) the extension footprint,
 (b) LP-8's region cells (either field), (c) elsewhere -- with every 'elsewhere' cell described (class, types before
 and after, group before and after, distance to the footprint / LP-8). LP-3: its footprint cells by upl_type now, the
 LP-3 region's cells (should be none), upl_mean / upl_peak p10/50/90 on the footprint and on its w = 1 core, the rise.
 LP-8: rise p10/50/90 before / after, tilt factor. The Stage C report blocks (fjord, islands, regions, passes) before /
 after.   python lp_field_changes.py <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AC = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug = "lp"
F = {k: np.load(p / f"{slug}_uplift_field.npz") for k, p in (("v5", RF / "uplift_field_20260926_v5_lp"), ("new", AC / "stageC_v17_lp_new"),
                                                             ("fjordonly", AC / "stageC_v17_lp_fjordonly"), ("bindonly", AC / "stageC_v17_lp_bindonly"))}
T = {k: json.loads(((RF / "uplift_field_20260926_v5_lp") if k == "v5" else (AC / f"stageC_v17_lp_{k}")).joinpath(f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
     for k in F}
E = np.load(AC / "fjord_regions_v2_ext_lp" / "lp_fjord_regions.npz")["extension"]
fw = np.load(AC / "fjord_regions_v2_ext_lp" / "lp_fjord_regions.npz")["w"]
P = np.load(RF / "partition_20260924_v17d_lp" / f"{slug}_partition.npz"); cls = P["cls"]
zr = np.load(RF / "partition_20260924_v17d_lp" / f"{slug}_elev_feathered.npy").astype(np.float32)
names = [r["region"] for r in T["new"]["uplands_v9"]["regions_v16"]["regions"]]
i8 = names.index("LP-8") + 1; i3 = names.index("LP-3") + 1
L8 = ((F["v5"]["upl_group"] == 40000 + i8) | (F["new"]["upl_group"] == 40000 + i8))
dE = ndimage.distance_transform_edt(~E, sampling=(2.2462, 1.843)) if E.any() else None
dL8 = ndimage.distance_transform_edt(~L8, sampling=(2.2462, 1.843))
rep = dict(extension_px=int(E.sum()), lp8_cells_either=int(L8.sum()), arrays={})
for k in ("new", "fjordonly", "bindonly"):
    rep["arrays"][k] = {}
    for key in F["v5"].files:
        a, b = F["v5"][key], F[k][key]
        d = (a != b) if a.dtype != np.float32 else ~((a == b) | (np.isnan(a) & np.isnan(b)))
        if key == "ceiling":
            d = ~((a == b) | (np.isinf(a) & np.isinf(b)))
        el = d & ~E & ~L8
        r = dict(diff=int(d.sum()), in_extension=int((d & E).sum()), in_lp8=int((d & L8 & ~E).sum()), elsewhere=int(el.sum()))
        if el.any():
            ys, xs = np.nonzero(el)
            r["elsewhere_classes"] = {int(c): int((el & (cls == c)).sum()) for c in np.unique(cls[el])}
            r["elsewhere_km_to_extension_min_max"] = [round(float(dE[el].min()), 1), round(float(dE[el].max()), 1)]
            r["elsewhere_km_to_lp8_min_max"] = [round(float(dL8[el].min()), 1), round(float(dL8[el].max()), 1)]
            r["elsewhere_types_v5_to_new"] = sorted({(int(u), int(v)) for u, v in zip(F["v5"]["upl_type"][el], F[k]["upl_type"][el])})[:10]
            r["elsewhere_bbox"] = [int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())]
        rep["arrays"][k][key] = r
    print(k, {kk: (v["diff"], v["in_extension"], v["in_lp8"], v["elsewhere"]) for kk, v in rep["arrays"][k].items() if v["diff"]}, flush=True)
N = F["new"]; V = F["v5"]
t_new, t_v5 = N["upl_type"], V["upl_type"]
rep["lp3"] = dict(
    footprint_types_new={int(t): int((E & (t_new == t)).sum()) for t in np.unique(t_new[E])},
    footprint_types_v5={int(t): int((E & (t_v5 == t)).sum()) for t in np.unique(t_v5[E])},
    lp3_region_cells_new=int((N["upl_group"] == 40000 + i3).sum()), lp3_region_cells_v5=int((V["upl_group"] == 40000 + i3).sum()),
    fjord_groups_in_footprint=sorted(set(np.unique(N["upl_group"][E & (t_new == 1)]).tolist())),
    island_groups_in_footprint=sorted(set(np.unique(N["upl_group"][E & (t_new == 3)]).tolist()))[:20])
fj = E & (t_new == 1); core = fj & (fw >= 0.999)
for nm, m in (("fjord_footprint", fj), ("fjord_core_w1", core)):
    if m.any():
        rep["lp3"][nm] = dict(px=int(m.sum()), upl_mean_p10_50_90=[round(float(v), 1) for v in np.percentile(N["upl_mean"][m], (10, 50, 90))],
                              upl_peak_p10_50_90=[round(float(v), 1) for v in np.percentile(N["upl_peak"][m], (10, 50, 90))],
                              record_p10_50_90=[round(float(v), 1) for v in np.percentile(zr[m], (10, 50, 90))],
                              mean_rise_p10_50_90=[round(float(v), 1) for v in np.percentile((N["upl_mean"] - zr)[m], (10, 50, 90))],
                              v5_upl_mean_p10_50_90=[round(float(v), 1) for v in np.percentile(V["upl_mean"][m], (10, 50, 90))] if (m & (t_v5 > 0)).any() else None,
                              upl_mean_below_record_px=int((N["upl_mean"][m] < zr[m] - 0.01).sum()))
# the east-end band group the tail joins: its coast cells and its tail cells
g_tail = rep["lp3"]["fjord_groups_in_footprint"]
rep["lp3"]["tail_fit_groups"] = {}
for g in g_tail:
    mg = (N["upl_group"] == g) & (t_new == 1)
    rep["lp3"]["tail_fit_groups"][int(g)] = dict(cells=int(mg.sum()), tail_cells=int((mg & E).sum()), coast_cells=int((mg & ~E).sum()),
                                                  tail_mean_target=round(float(N["upl_mean"][mg & E].mean()), 1) if (mg & E).any() else None,
                                                  coast_mean_target=round(float(N["upl_mean"][mg & ~E].mean()), 1) if (mg & ~E).any() else None,
                                                  coast_cols=[int(np.nonzero(mg & ~E)[1].min()), int(np.nonzero(mg & ~E)[1].max())] if (mg & ~E).any() else None)
m8 = (N["upl_group"] == 40000 + i8); m8v = (V["upl_group"] == 40000 + i8)
rep["lp8"] = dict(cells_new=int(m8.sum()), cells_v5=int(m8v.sum()), same_cells=bool(np.array_equal(m8, m8v)),
                  mean_rise_v5_p10_50_90=[round(float(v), 1) for v in np.percentile((V["upl_mean"] - zr)[m8v], (10, 50, 90))],
                  mean_rise_new_p10_50_90=[round(float(v), 1) for v in np.percentile((N["upl_mean"] - zr)[m8], (10, 50, 90))],
                  peak_rise_v5_p10_50_90=[round(float(v), 1) for v in np.percentile((V["upl_peak"] - zr)[m8v], (10, 50, 90))],
                  peak_rise_new_p10_50_90=[round(float(v), 1) for v in np.percentile((N["upl_peak"] - zr)[m8], (10, 50, 90))],
                  target_mean_v5=round(float(V["upl_mean"][m8v].mean()), 1), target_mean_new=round(float(N["upl_mean"][m8].mean()), 1),
                  mean_change_where_both=dict(p50=round(float(np.median((N["upl_mean"] - V["upl_mean"])[m8 & m8v])), 1), max=round(float((N["upl_mean"] - V["upl_mean"])[m8 & m8v].max()), 1),
                                              min=round(float((N["upl_mean"] - V["upl_mean"])[m8 & m8v].min()), 1)))
for k in ("v5", "new"):
    rr = T[k]["uplands_v9"]["regions_v16"]
    rep[f"report_{k}"] = dict(fjord={kk: vv for kk, vv in T[k]["uplands_v9"]["fjord"].items() if kk != "profile"},
                              islands=dict(n=T[k]["uplands_v9"]["islands"]["n"], by_character=T[k]["uplands_v9"]["islands"]["by_character"]),
                              lone_cluster=T[k]["uplands_v9"]["lone_cluster"], passes=T[k]["uplands_v9"].get("passes_released_as_cols"), upland_px=T[k]["uplands_v9"]["upland_px"],
                              regions=dict(cells=rr["cells"], v15_taken=rr["v15_lone_cluster_cells_taken"], v15_kept=rr["v15_lone_cluster_cells_kept"],
                                           lones=rr["lones_R100_5"], lp8_tilt=next(r for r in rr["regions"] if r["region"] == "LP-8")["tilt"],
                                           lp3=next(({kk: r.get(kk) for kk in ("cells", "support_km2", "mean_rise_m_p10_50_90")} for r in rr["regions"] if r["region"] == "LP-3"), None)))
Path(sys.argv[1]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in rep.items() if k != "arrays"}, indent=1)[:9000])
