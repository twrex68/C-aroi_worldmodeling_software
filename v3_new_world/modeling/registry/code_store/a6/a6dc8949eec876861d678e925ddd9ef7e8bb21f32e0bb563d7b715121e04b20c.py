"""Scratch (agent_I): the full numbers of l3_seam_grade_v2 final runs, as text for NOTES.md and the report.
usage: python table_v2.py <run dir> ..."""
import json, sys
from collections import Counter
from pathlib import Path

for d in sys.argv[1:]:
    r = json.loads((Path(d) / "seam_grade_report.json").read_text(encoding="utf-8"))
    sh = r["sheet"]
    print(f"\n### {r['slug']} ({Path(d).name}); cells {r['cell_km']} km; G_nat {r['calibration']['G_natural_10_90']}, G {r['calibration']['G']}")
    print(f"sheet interior {sh['interior_seam_km']} km: extreme {sh['extreme_share_before']} -> {sh['extreme_share_after']}; graded classes {sh['extreme_share_before_graded_classes']} -> {sh['extreme_share_after_graded_classes']}")
    print(f"cells changed {sh['cells_changed']} (+{sh['cells_raised']} / -{sh['cells_lowered']}), change {sh['change_m_min_max']} m, |change| p50/p90 {sh['change_m_abs_p50_p90']} m")
    print("| class | before | after | kept | no room | graded w/ room | not graded | units | ramp w p10/50/90 km | drop p10/50/90 m |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for nm, v in r["per_class"].items():
        if v["measured_only"] or v["units_graded"] == 0:
            continue
        c = v.get("residual_after_by_cause") or {}
        print(f"| {nm} | {v['extreme_share_before']} | {v['extreme_share_after']} | {c.get('kept_sharp')} | {c.get('graded_no_room')} | {c.get('graded_with_room')} | {c.get('not_graded')} | {v['units_graded']} | {v.get('ramp_w_km_p10_p50_p90')} | {v.get('drop_m_p10_p50_p90')} |")
    print("measured, not graded:", json.dumps(r["measured_not_graded"]))
    print("not graded (below the keep budget):", json.dumps(r["not_graded_below_keep"]))
    print("change split:", json.dumps(r.get("change_split")))
    for x in r.get("largest_changes", []):
        print(f"   largest {x['kind']}: {x['change_m']} m at {x['yx']} ({x['z_in']} -> {x['z_out']}), {x['cell_class']}, by {x['made_by']} (unit {x['graded_unit']} {x['graded_unit_class']}), lift {x['ceiling_lift_m']}")
    cl = r["ceiling_lift"]
    print(f"ceiling lifts: {cl['cells']} cells, p50/p90/max {cl['lift_m_p50_p90_max']} m")
    for u in cl["per_graded_unit"][:8]:
        print(f"   unit {u['graded_unit']} {u['cls']} {u.get('name')}: {u['lifted_cells']} cells, p50/max {u['lift_m_p50_max']} m, in {u['lifted_classes']}")
    fr = r.get("foot_room") or {}
    print(f"foot room {fr.get('foot_room')}: capped {fr.get('limited_seam_cells')} of {fr.get('graded_seam_cells')} graded seam cells")
    isl = r["island_plateau_cover"]["islands"]
    ch = [i for i in isl if i.get("cells_changed_on_island", 0) > 0]
    print(f"islands: {len(isl)} contract islands, {len(ch)} touched; cover change min/max "
          f"{min((i['cover_change'] for i in ch), default=None)} / {max((i['cover_change'] for i in ch), default=None)}")
    for i in sorted(ch, key=lambda i: -abs(i["cover_change"]))[:12]:
        print(f"   {i['name'] or i['gazetteer_id']}: cover {i['cover_before']} -> {i['cover_after']} (target {i['cover_target']}, level {i['level_m']} m, {i['cells_changed_on_island']} cells)")
    wf = r["water_facing_R106_4"]
    pw = [p for p in wf["patches"]]
    cw = [p["width_km"] for p in pw if p["form"] == "canyon" and p.get("width_km")]
    gw = [p["gentle_w_km"] for p in pw if p["form"] == "gentle" and p.get("gentle_w_km")]
    print(f"water: cliffs {wf['cliffs_all']} ({wf['cliffs_ge_50km']} >= 50 km), graded {wf['graded_km']} km, forms {wf['patch_forms']}, cells {wf['cells_changed']}; "
          f"canyon widths {min(cw, default=None)}-{max(cw, default=None)} km, gentle w {min(gw, default=None)}-{max(gw, default=None)} km")
    for c in wf["cliffs"][:5]:
        fm = Counter(p["form"] for p in pw if p.get("cliff") == c.get("cliff"))
        print(f"   cliff {c.get('cliff')}: {c['length_km']} km -> graded {c['graded_km']} km ({c.get('graded_share')}), forms {dict(fm)}")
    dr = r["drainage_repair"]; ft = r["fill_test"]
    print(f"repair: passes {dr['passes']}, basins {dr['new_basins']}, breached {dr['breached']} (widened {dr.get('widened_px')} px), filled {dr['filled_basins']}, restored {dr['restored_basins']} ({dr['restored_px']} px); fill test {ft['new_closed_basins']} (largest {ft['largest_new_px']})")
    ln = r["lone_stamps_near_grade"]
    print(f"lones near the grade {ln['count']}, below 200 m {ln['prominence_fell_below_min']}, change min/p50 {ln['prominence_change_m_min_p50']}")
    print("gates:", json.dumps(r["gates"]))
    print("plates:", len(r.get("plates") or []))
