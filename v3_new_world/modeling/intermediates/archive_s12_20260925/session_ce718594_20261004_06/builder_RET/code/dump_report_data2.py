import json
import os
from pathlib import Path
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")

print("=== LP_merge_report.json ===")
mr = json.loads((RET/"code"/"LP_merge_report.json").read_text(encoding="utf-8")) if (RET/"code"/"LP_merge_report.json").exists() else None
if mr is None:
    # search
    for p in RET.rglob("LP_merge_report.json"):
        print("found at", p)
        mr = json.loads(p.read_text(encoding="utf-8"))
        break
print(json.dumps(mr, indent=1)[:3000] if mr else "NOT FOUND")

print("\n=== extraction_summary_v2.json ===")
for p in RET.rglob("extraction_summary_v2.json"):
    d = json.loads(p.read_text(encoding="utf-8"))
    print("found at", p)
    print(json.dumps(d, indent=1)[:4000])
    break

print("\n=== control_LPF-b1_full.json top-level keys + counts ===")
lp = json.loads((RET/"controls"/"control_LPF-b1_full.json").read_text(encoding="utf-8"))
print("keys:", list(lp.keys()))
print("n_features:", len(lp["features"]))
from collections import Counter
print("by tier:", Counter(f.get("tier") for f in lp["features"]))
print("by kind:", Counter(f.get("kind") for f in lp["features"]))
print("n lp_lake_flags:", len(lp.get("lp_lake_flags", [])))
print("lp_lake_n_trimmed:", lp.get("lp_lake_n_trimmed"))
print("clear_sea boxes:", len(lp.get("r135_clear_sea_boxes", [])))
print("clear_sea note:", lp.get("r135_clear_sea_note"))
print("mean_step_km:", lp.get("mean_step_km"))
fsize = os.path.getsize(RET/"controls"/"control_LPF-b1_full.json")
print("file size bytes:", fsize, "MB:", round(fsize/1e6,1))

print("\n=== control_KTF-b1_full.json top-level keys + counts ===")
kt = json.loads((RET/"controls"/"control_KTF-b1_full.json").read_text(encoding="utf-8"))
print("keys:", list(kt.keys()))
print("n_features:", len(kt["features"]))
print("by tier:", Counter(f.get("tier") for f in kt["features"]))
print("by kind:", Counter(f.get("kind") for f in kt["features"]))
print("mean_step_km:", kt.get("mean_step_km"))
fsize2 = os.path.getsize(RET/"controls"/"control_KTF-b1_full.json")
print("file size bytes:", fsize2, "MB:", round(fsize2/1e6,1))

print("\n=== lp_lake_flags detail (if present) ===")
for fl in lp.get("lp_lake_flags", []):
    print(" ", fl)
