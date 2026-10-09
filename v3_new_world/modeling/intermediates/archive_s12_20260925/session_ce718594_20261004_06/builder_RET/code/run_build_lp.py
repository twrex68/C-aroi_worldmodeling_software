import json
import sys
from pathlib import Path
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import build_controls_v2 as BC2

d = json.loads((RET / "merged" / "LP_merged.json").read_text(encoding="utf-8"))
red, orange = d["red"], d["orange"]
window = dict(y0=83, x0=72, h=3186, w=8007)
control = BC2.process_district("LP", "lp", "drainage_integrity_20261001_c2_lp", window,
                                red, orange, "Lishan-Palantine north-coast fjordland", BC2.DENSITY_MULT)
out = RET / "controls" / "control_LPF-b1_full.json"
out.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote", out, "counts_by_tier:", control["counts_by_tier"])
