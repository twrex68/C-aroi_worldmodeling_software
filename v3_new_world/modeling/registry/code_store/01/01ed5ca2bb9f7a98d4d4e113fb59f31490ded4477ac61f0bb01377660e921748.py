"""Scratch (agent_I): the key numbers of l3_seam_grade_v3 runs. usage: python summ_v3.py <run dir> ..."""
import json, sys
from pathlib import Path

WATCH = ("Pantal Island", "Enidar Island", "Vanter Island", "Majoranas", "Grand Sol", "Odar Set")
for d in sys.argv[1:]:
    p = Path(d) / "seam_grade_report.json"
    if not p.exists():
        print("==", d, "no report"); continue
    r = json.loads(p.read_text(encoding="utf-8"))
    sh = r["sheet"]; g = r["gates"]
    print(f"== {Path(d).name}: sheet {sh['extreme_share_before']} -> {sh['extreme_share_after']}; cells {sh['cells_changed']}, change {sh['change_m_min_max']}; "
          f"fill {r['fill_test']['new_closed_basins']}; passes {r['drainage_repair']['passes']}; false gates {[k for k, v in g.items() if v is False]}")
    for nm, v in r["per_class"].items():
        if v.get("measured_only") or v.get("units_graded", 0) == 0:
            continue
        print(f"   {nm:22s} {v['extreme_share_before']} -> {v['extreme_share_after']} resid {v.get('residual_after_by_cause')}")
    pl = r.get("ramp_placement") or {}
    print(f"   placement km: in place {pl.get('km_in_place')}, room {pl.get('km_shifted_room')}, river {pl.get('km_shifted_river')}, narrowed {pl.get('km_narrowed')}; "
          f"shift {pl.get('shift_km_p50_p90_max')}; valleys {pl.get('valley_fill')}")
    for u in r["units_top"][:80]:
        if (u.get("name") or "") in WATCH and u.get("graded"):
            print(f"   unit {u['unit']} {u['name']}: {u['extreme_share_before']} -> {u['extreme_share_after']} (kept {u['kept_sharp_share']})")
    cl = r["ceiling_lift"]
    print(f"   lifts {cl['cells']} {cl['lift_m_p50_p90_max']}; lones below 200 m {r['lone_stamps_near_grade']['prominence_fell_below_min']}")
