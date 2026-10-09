"""Single-feature timed carve test: verify the installed l3_glacial_v7.py's --control contract against OUR
control json schema/paths (before committing to any district-wide carve scope), and measure real elapsed
time/peak memory on AU's full-sheet Stage-D baseline (the unknown case the brief asked to be measured, not
assumed)."""
import json
import sys
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import carve_lib as CV
import control_lib as CL

print("verified installed l3_glacial_v7.py sha256:", CV.verify_installed_script())

control = json.loads((RET / "controls" / "control_AUF1-b1_full.json").read_text(encoding="utf-8"))
feat = next(f for f in control["features"] if f["kind"] == "trunk_valley")
print("testing feature", feat["id"], "n_vertices", len(feat["centreline_native"]))

run_dir = RET / "carves" / "_test"
run_dir.mkdir(parents=True, exist_ok=True)
mean_step = control["mean_step_km"]["dy"] * 0.5 + control["mean_step_km"]["dx"] * 0.5
meta, glacial_path = CV.run_one(feat, "AU-F1", run_dir, mean_step=mean_step)
print(json.dumps({k: v for k, v in meta.items() if k not in ("carve_report", "log_tail")}, indent=1))
if "carve_report" in meta:
    print("carve_report keys:", list(meta["carve_report"].keys()))
if "log_tail" in meta:
    print("LOG TAIL:\n", meta["log_tail"])
print("glacial_path exists:", glacial_path is not None and glacial_path.exists())
