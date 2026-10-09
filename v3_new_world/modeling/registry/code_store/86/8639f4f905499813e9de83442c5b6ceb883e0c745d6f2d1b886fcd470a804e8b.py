"""Scratch (agent_I): the key numbers of l3_seam_grade_v2 runs. usage: python summ_v2.py <run dir> ..."""
import json, sys
from pathlib import Path

for d in sys.argv[1:]:
    p = Path(d) / "seam_grade_report.json"
    if not p.exists():
        print("==", d, "no report"); continue
    r = json.loads(p.read_text(encoding="utf-8"))
    sh = r["sheet"]
    print(f"== {Path(d).name}: sheet {sh['extreme_share_before']} -> {sh['extreme_share_after']}; graded classes {sh.get('extreme_share_before_graded_classes')} -> {sh.get('extreme_share_after_graded_classes')}; "
          f"cells {sh['cells_changed']} (+{sh['cells_raised']} / -{sh['cells_lowered']}), change {sh['change_m_min_max']}, |p50,p90| {sh['change_m_abs_p50_p90']}")
    for nm, v in r["per_class"].items():
        if v.get("measured_only") or v.get("units_graded", 0) == 0:
            continue
        print(f"   {nm:24s} {v['extreme_share_before']} -> {v['extreme_share_after']} (units {v['units_graded']}, kept {v.get('kept_sharp_share')}, no-room {v.get('graded_no_room_share')}) resid {v.get('residual_after_by_cause')}")
    g = r["gates"]
    print("   gates false:", [k for k, v in g.items() if v is False], "| graded classes:", g.get("graded_classes"))
    fr = r.get("foot_room")
    if fr:
        print(f"   foot room {fr['foot_room']}: limited {fr['limited_seam_cells']} of {fr['graded_seam_cells']}")
    cl = r.get("ceiling_lift") or {}
    print(f"   lifts {cl.get('cells')} cells {cl.get('lift_m_p50_p90_max')}; fill {r['fill_test']['new_closed_basins']} (largest {r['fill_test']['largest_new_px']}); repair passes {r['drainage_repair']['passes']}")
    wf = r["water_facing_R106_4"]
    print(f"   water: forms {wf.get('patch_forms')}, graded {wf['graded_km']} km, cells {wf['cells_changed']}")
    for isl in r["island_plateau_cover"]["islands"]:
        if isl.get("cells_changed_on_island", 0) > 0 and abs(isl.get("cover_change") or 0) >= 0.005:
            print(f"   island {isl['name'] or isl['gazetteer_id']}: cover {isl['cover_before']} -> {isl['cover_after']} (target {isl['cover_target']})")
