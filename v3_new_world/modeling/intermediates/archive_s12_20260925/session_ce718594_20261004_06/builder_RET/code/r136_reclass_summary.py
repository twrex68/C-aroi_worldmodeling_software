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


d = robust_load(RET / "controls" / "control_LPF-b1_full.json")
by_id = {f["id"]: f for f in d["features"]}
flags = d.get("lp_lake_flags", [])
authored_flags = [fl for fl in flags if by_id.get(fl["id"], {}).get("tier") == "authored_stroke"]
generated_flags = [fl for fl in flags if by_id.get(fl["id"], {}).get("tier") != "authored_stroke"]
print("authored flagged/trimmed (original R135 pass):", len(authored_flags))
for fl in authored_flags:
    f = by_id.get(fl["id"])
    print(" ", fl, " -> lake_draining=", f.get("lake_draining") if f else "DROPPED", "lake_name=", f.get("lake_name") if f else None)
print("generated flagged/trimmed (original R135 pass, now superseded by the full-centreline fix):", len(generated_flags))
print("\nr136_generation_waterfix:", d.get("r136_generation_waterfix"))
n_tagged = sum(1 for f in d["features"] if f.get("lake_draining"))
print("\ntotal features tagged lake_draining=True:", n_tagged)
for f in d["features"]:
    if f.get("lake_draining"):
        print(" ", f["id"], f.get("tier"), f.get("lake_name"))
