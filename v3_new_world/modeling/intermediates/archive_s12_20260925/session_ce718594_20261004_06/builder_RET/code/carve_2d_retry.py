import json
import sys
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import carve_lib as CV


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


OUT = RET / "carves" / "r136_2d_final"
lp_control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
lp_by_id = {f["id"]: f for f in lp_control["features"]}
lp_step = 0.5 * (lp_control["mean_step_km"]["dy"] + lp_control["mean_step_km"]["dx"])

feat = lp_by_id["LP_branch_LP_trunk_1_r1"]
for attempt in range(3):
    meta, _ = CV.run_one(feat, "LP", OUT, mean_step=lp_step)
    print(f"attempt {attempt+1}: ok=", meta["ok"], "elapsed=", meta["elapsed_seconds"])
    if meta["ok"]:
        break
    print("log tail:", meta.get("log_tail", "")[-800:])
