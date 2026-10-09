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


pairs = json.loads((RET / "code" / "r136_2d_pairs.json").read_text(encoding="utf-8"))
OUT = RET / "carves" / "r136_2d_demo"
OUT.mkdir(parents=True, exist_ok=True)

for district, (trunk_id, child_id) in pairs.items():
    cpath = RET / "controls" / f"control_{'LPF' if district == 'LP' else 'KTF'}-b1_full.json"
    control = robust_load(cpath)
    by_id = {f["id"]: f for f in control["features"]}
    mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    for fid in (trunk_id, child_id):
        feat = by_id[fid]
        print(f"[{district}] carving {fid} ...", flush=True)
        meta, _ = CV.run_one(feat, district, OUT, mean_step=mean_step)
        print("  ok=", meta["ok"], "elapsed=", meta["elapsed_seconds"], "peak=", meta["peak_ws_gb"])
