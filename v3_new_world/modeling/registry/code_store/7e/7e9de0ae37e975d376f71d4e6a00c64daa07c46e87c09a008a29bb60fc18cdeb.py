"""agent_G: compact tables from the measure JSONs.   python table.py file.json [focus]"""
import json
import sys

d = json.loads(open(sys.argv[1], encoding="utf-8").read())
focus = sys.argv[2] if len(sys.argv) > 2 else None
cols = [("mean", "mean_z"), ("p99", "p99_z"), ("sm_nat", "smooth_share_native_5cell_lt10m"), ("sm_2k", "smooth_share_2km_5cell_lt10m"),
        ("r2.5", "relief_2.5km_p50"), ("r5", "relief_5km_p50"), ("r10", "relief_10km_p50"), ("r20", "relief_20km_p50"), ("r40", "relief_40km_p50"),
        ("r2.5p90", "relief_2.5km_p90"), ("r10p90", "relief_10km_p90"), ("r40p90", "relief_40km_p90"),
        ("b2-6", "band_2-6km_rms"), ("b6-15", "band_6-15km_rms"), ("b15-40", "band_15-40km_rms"), ("hull30", "hull30_mean"),
        ("coh_r", "coh_rough_p50"), ("coh_a", "coh_all_p50"), ("rough", "rough_share")]
print("| row | " + " | ".join(c for c, _ in cols) + " |")
print("|---|" + "---|" * len(cols))
for k, r in d["rows"].items():
    if focus and not k.endswith("| " + focus):
        continue
    print(f"| {k} | " + " | ".join("" if r.get(key) is None else (f"{r[key]:.3f}" if isinstance(r[key], float) and r[key] < 1.5 and key.startswith(("smooth", "coh", "rough")) else f"{r[key]:g}") for _, key in cols) + " |")
if "info" in d:
    print()
    for k, v in d["info"].items():
        fd = v.get("fjord_detail_v28") or {}
        pf = fd.get("peak_fit") or {}
        print(k, "R94 |rel diff| vs ref max>=2k px / px-wtd:", v["r94_group_mean_max_abs_rel_diff_vs_ref"], v.get("r94_group_mean_pxweighted_abs_rel_diff_vs_ref"), "vs target x1.1:", v.get("r94_group_mean_pxweighted_abs_rel_err_vs_target_x1p10"), "green:", v["all_green"], "T:", v.get("params_T"),
              "grow s:", (v.get("seconds") or {}).get("grow"), "upl rel_err p50/p95:", ((v.get("uplands_v10") or {}).get("fjord") or {}).get("rel_err_p50"), ((v.get("uplands_v10") or {}).get("fjord") or {}).get("rel_err_p95"))
