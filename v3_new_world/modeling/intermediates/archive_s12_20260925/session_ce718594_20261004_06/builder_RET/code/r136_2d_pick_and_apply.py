"""2d prep: pick one trunk+child demonstration pair per district, apply the r136_2c depth values into the
floor_depth_m_below_local_upland field those specific features carve from (v7's control contract only consumes
that scalar + stations, not the new r136_2c object directly) -- done ONLY for the picked demo features, disclosed
as a targeted substitution for the demonstration, not a blanket rewrite of all 146,885/4,545 features' carve
inputs (that would need touching the depth-station generation method itself, out of this round's remaining time).
"""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
CONTROLS = RET / "controls"


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def pick_and_apply(name, control_path):
    control = robust_load(control_path)
    by_id = {f["id"]: f for f in control["features"]}
    children_by_parent = {}
    for f in control["features"]:
        p = f.get("joins")
        if p:
            children_by_parent.setdefault(p, []).append(f)
    # pick a trunk with >=1 child and a sea/fjord mouth, decent length
    best = None
    for f in control["features"]:
        if f["kind"] != "trunk_valley":
            continue
        kids = children_by_parent.get(f["id"], [])
        if not kids:
            continue
        c2 = f.get("r136_2c")
        if c2 is None:
            continue
        cand_child = kids[0]
        if best is None or len(f["centreline_native"]) > len(best[0]["centreline_native"]):
            best = (f, cand_child)
        if best and len(best[0]["centreline_native"]) > 15:
            break
    trunk, child = best
    print(f"[{name}] demo pair: trunk={trunk['id']} (len={len(trunk['centreline_native'])}), "
          f"child={child['id']} (len={len(child['centreline_native'])})")
    print(f"  trunk r136_2c: {trunk['r136_2c']}")
    print(f"  child r136_2c: {child.get('r136_2c')}")

    for feat in (trunk, child):
        feat["floor_depth_m_below_local_upland_PRE2D"] = feat.get("floor_depth_m_below_local_upland")
        feat["floor_depth_m_below_local_upland"] = feat["r136_2c"]["mouth_depth_below_receiving_m"]

    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
    return trunk["id"], child["id"]


lp_pair = pick_and_apply("LP", CONTROLS / "control_LPF-b1_full.json")
kt_pair = pick_and_apply("KT", CONTROLS / "control_KTF-b1_full.json")
(RET / "code" / "r136_2d_pairs.json").write_text(json.dumps(dict(LP=lp_pair, KT=kt_pair), indent=1), encoding="utf-8")
