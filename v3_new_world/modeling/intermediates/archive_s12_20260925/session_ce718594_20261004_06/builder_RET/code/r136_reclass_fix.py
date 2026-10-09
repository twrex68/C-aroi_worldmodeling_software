"""Fix the reclassification bug: (1) lake_draining is an AUTHORED-ONLY concept -- remove the tag from the 9
GENERATED features it was wrongly applied to (their water-crossing is handled purely by the separate generation
water-fix, trim/drop, no shoreline-address credit); (2) tag all 5 AUTHORED lp_lake_flags entries as lake_draining
(the 4 that were already trimmed lost their lake-touching endpoint and so were missed by the naive re-derivation)."""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control_path = RET / "controls" / "control_LPF-b1_full.json"
control = robust_load(control_path)
by_id = {f["id"]: f for f in control["features"]}

n_removed = 0
for f in control["features"]:
    if f.get("lake_draining") and f.get("tier") != "authored_stroke":
        f.pop("lake_draining", None); f.pop("lake_id", None); f.pop("lake_name", None); f.pop("draining_note", None)
        f["r136_note_generated_not_lake_draining"] = ("Generated feature; lake_draining is authored-only. Its "
                                                        "water crossing is handled by r136_generation_waterfix "
                                                        "(trim/drop), not this designation.")
        n_removed += 1

n_added = 0
authored_flag_ids = [fl["id"] for fl in control.get("lp_lake_flags", [])
                     if by_id.get(fl["id"], {}).get("tier") == "authored_stroke"]
for fid in authored_flag_ids:
    f = by_id[fid]
    if not f.get("lake_draining"):
        f["lake_draining"] = True
        f["lake_id"] = 1
        f["lake_name"] = "Carrand Sea system (Carrand/Wuran/Osul)"
        f["draining_note"] = ("[PROPOSED reclassification, R135/R136 follow-up] lake-draining valley: runs from "
                               "upland to the Carrand Sea system's shore (lake_id=1). Its original lp_lake_flags "
                               "entry is kept for audit, not treated as a defect.")
        n_added += 1

print(f"removed lake_draining tag from {n_removed} generated features; added/confirmed on {n_added} authored features")
n_total_tagged = sum(1 for f in control["features"] if f.get("lake_draining"))
print("total authored features now tagged lake_draining:", n_total_tagged)
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
