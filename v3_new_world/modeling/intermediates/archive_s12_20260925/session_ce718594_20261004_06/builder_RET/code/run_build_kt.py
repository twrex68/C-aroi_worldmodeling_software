import json
import sys
from pathlib import Path
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import build_controls_v2 as BC2

d = json.loads((RET / "extractions" / "KT-F1_extracted.json").read_text(encoding="utf-8"))
red, orange = d["red"]["components"], d["orange"]["components"]
for c in red + orange:
    c["source_plate"] = "KT-F1"
window = dict(y0=94, x0=329, h=2739, w=2812)
control = BC2.process_district("KT", "kal_torith", "drainage_integrity_20261001_c2_kal_torith", window,
                                red, orange, "Kal Torith fjord district", BC2.DENSITY_MULT)
out = RET / "controls" / "control_KTF-b1_full.json"
out.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote", out, "counts_by_tier:", control["counts_by_tier"])
