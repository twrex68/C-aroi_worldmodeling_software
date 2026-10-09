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
OUT.mkdir(parents=True, exist_ok=True)

lp_control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
kt_control = robust_load(RET / "controls" / "control_KTF-b1_full.json")
lp_by_id = {f["id"]: f for f in lp_control["features"]}
kt_by_id = {f["id"]: f for f in kt_control["features"]}
lp_step = 0.5 * (lp_control["mean_step_km"]["dy"] + lp_control["mean_step_km"]["dx"])
kt_step = 0.5 * (kt_control["mean_step_km"]["dy"] + kt_control["mean_step_km"]["dx"])

jobs = [
    ("LP", "LP_trunk_1", lp_by_id, lp_step),
    ("LP", "LP_branch_LP_trunk_1_r1", lp_by_id, lp_step),
    ("LP", "LP_trunk_771", lp_by_id, lp_step),
    ("KT", "KT_trunk_1", kt_by_id, kt_step),
    ("KT", "KT_branch_KT_trunk_1_r1", kt_by_id, kt_step),
]
for district, fid, by_id, step in jobs:
    feat = by_id[fid]
    print(f"[{district}] carving {fid} (floor_depth={feat['floor_depth_m_below_local_upland']}) ...", flush=True)
    meta, _ = CV.run_one(feat, district, OUT, mean_step=step)
    print("  ok=", meta["ok"], "elapsed=", meta["elapsed_seconds"], "peak=", meta["peak_ws_gb"])
