"""Summarise a rolled sheet's Stage D / integrity / QA / hill-cap / fjord-review reports for the F55 row.
usage: python sheet_report.py <slug> <tag>   (run from v3_new_world/modeling)"""
import json, sys, os, glob
slug, tag = sys.argv[1], sys.argv[2]
R = "intermediates/rf1/"
L = lambda p: json.load(open(p, encoding="utf-8"))
rep = L(R + f"mountain_lem_{tag}_{slug}/report.json")
print("== GATES:", rep["gates"], "all_green:", rep["all_green"])
print("domain_px", rep["domain_px"], "groups", rep["groups"], "tiles", rep["tiles"], "steps", rep["steps"], "seconds", rep["seconds"], "step_km", rep.get("step_km"))
ac = rep["at_ceiling"]; tot = sum(c["px"] for c in ac); w = sum(c["px"] * c["at_ceiling_share"] for c in ac) / max(tot, 1)
print("at_ceiling weighted", round(w, 4), "comps>5%:", [(c["comp"], c["px"], c["at_ceiling_share"]) for c in ac if c["at_ceiling_share"] > 0.05])
rs = [c for c in rep["rescale"] if c.get("scale") is not None]; sc = [c["scale"] for c in rs]
print("rescale n", len(rs), "min/p50/max", min(sc), sorted(sc)[len(sc) // 2], max(sc), "at floor", sum(1 for s in sc if s <= 0.2001))
print("hill_at_cap_share", rep.get("hill_at_cap_share"), "range_mean", rep.get("range_mean_m"), "margin_rescale", rep.get("margin_rescale"))
lp = rep.get("lone_prominence_v19", {}); print("lones", lp.get("lones"), "prom_fail", lp.get("prominence_fail"), "acted", lp.get("shape_fail_acted"), "untouched", lp.get("shape_fail_untouched"))
ps = rep.get("pass_saddles_v19", {}); print("passes summary", ps.get("summary"))
bad = [c for c in ps.get("complexes", []) if c.get("mode") == "two_sided" and not (c.get("ok_route") and c.get("ok_shape") and c.get("ok_usable"))]
print("unproven two-sided:", [(c["id"], c["px"], c.get("ok_route"), c.get("ok_usable"), (c.get("route") or {}).get("counter_climb_m"), c.get("bbox")) for c in bad])
print("ramp:", [(x["id"], x["after"]["ok"]) for x in rep.get("pass_ramp_v24", {}).get("complexes", [])])
print("plateau_lone_lowered_v23", rep.get("plateau_lone_lowered_v23"))
fb = rep.get("family_bands_vs_earth", {})
print("family bands:", {k: (v["2-6km"]["lem_over_earth"], v["6-15km"]["lem_over_earth"], v["15-40km"]["lem_over_earth"], v["px"]) for k, v in fb.items()})
rk = rep.get("region_kinds_v25", {})
print("regions:", [(r["region"], r["kind"], r["q0"], r["T_myr"], r["px"], r["final"]["cells"]["mean_rel_err"], r["final"]["cells"]["within5_ceiling"], r["final"]["hills"]["within5_ceiling"]) for r in rk.get("regions", [])])
f30 = rep.get("upland_fit_v30", {}); print("v30 groups:", [(g["group"], g["px"], g["r_g"], g["fallback"], g.get("s"), g.get("e99_lift"), g.get("rel_err_after")) for g in f30.get("groups", [])])
uh = rep.get("upland_u_headroom_v21", {}); print("headroom groups:", [(g["group"], g["px"], g["headroom_m_p50"], g["mult_p50"]) for g in uh.get("groups", [])])
pf = rep.get("upland_peak_fit_v21", {}).get("final", {}); print("peak fit final:", {k: (v.get("within5_ceiling"), v.get("mean_rel_err"), v.get("e99"), v.get("px")) for k, v in pf.items() if k != "groups"})
fd = rep.get("fjord_detail_v28", {}); print("fjord detail final:", json.dumps(fd.get("final")), "px", fd.get("px"))
isl = rep.get("island_peak_fit_v27", {}); print("island peak fit: groups", len(isl.get("groups", [])), "px", isl.get("px"))
hc = L(R + f"hill_cap_check_v3_{tag}_{slug}/hill_cap_check.json")
print("hill cap: plateau at_lifted_cap_share", hc["plateau_hills"]["at_lifted_cap_share"], "px", hc["plateau_hills"]["px"], "at_lifted_cap", hc["plateau_hills"]["at_lifted_cap"], "| all hills", hc["all_hills"]["at_lifted_cap_share"], "smooth", hc["all_hills"]["smooth_share_lt_10m"], "relief_5cell", hc["all_hills"]["relief_5cell"])
ig = L(R + f"drainage_integrity_{tag}_{slug}/integrity.json")
print("integrity after:", {k: ig["after"][k] for k in ig["after"] if k != "worst"}, "| worst:", [(w["area_km2"], w["max_depth_m"], w["y"], w["x"]) for w in ig["after"]["worst"][:3]], "| cut max", ig["cut"]["max"], "gorges>150", len(ig.get("gorges_gt_150m", [])), "sanctioned", ig["sanctioned"]["riftlands_subbasins"], ig["sanctioned"]["endorheic_basins"])
qa = L(R + f"routing_qa_{tag}_{slug}/routing_qa.json")
print("QA:", {"river_in_valley": qa["agreement"]["river"]["in_valley_share"], "large": qa["agreement"]["large_river"]["in_valley_share"], "density": qa["density"]["overall_km_per_km2"], "grid_index": qa["grid_alignment"]["index"], "axis_share": qa["grid_alignment"]["raster_axis_share"], "seams": qa["seams"], "cell_km": qa["cell_km"], "unresolved_km2": qa["conditioning"]["by_kind"]["unresolved_km2"]})
fr = glob.glob(R + f"fjord_regions_{tag}_{slug}/fjord_regions.json")
if fr:
    d = L(fr[0]); print("fjord regions:", [(r["region"], r["px"], r["area_km2"], r["length_km"], r["axis_bearing_deg"]) for r in d["regions"]])
fv = glob.glob(R + f"plates_fjord_review_{tag}_{slug}/fjord_review.json")
if fv:
    d = L(fv[0]); pr = d.get("profiles", {})
    for k in ("Stage D", "final"):
        if k in pr:
            m = [v for v in pr[k]["mean"] if v is not None]; p = [v for v in pr[k]["p99"] if v is not None]
            print(f"fjord review {k}: mean min/max {min(m):.0f}/{max(m):.0f}  p99 min/max {min(p):.0f}/{max(p):.0f}")
    for k in d:
        if k not in ("profiles", "inputs", "producer", "slug", "origin", "shape", "km_px"):
            print("  ", k, ":", json.dumps(d[k], default=str)[:400])
ut = L(R + f"uplift_field_{tag}_{slug}/{slug}_uplift_table.json")
ic = ut["uplands_v9"].get("island_contract_v18", {}); print("island contract:", {k: ic[k] for k in ic if k in ("contract_bodies", "inventory_rows")}, "plain kept", {k: ic.get("plain_kept", {}).get(k) for k in ("target", "count", "share_kept", "pool")})
print("regions_v16:", [(r["region"], r["kind"], r["cells"], r.get("mean_rise_m_p10_50_90"), r.get("peak_rise_m_p10_50_90_max"), r.get("target_mean_m")) for r in ut["uplands_v9"]["regions_v16"]["regions"]])
print("fjord upland (stage C):", ut["uplands_v9"]["fjord"])
rv = L(R + f"plates_review_{tag}_{slug}/review.json"); print("crops:", [c.split("|")[0] for c in rv["crops"]])
