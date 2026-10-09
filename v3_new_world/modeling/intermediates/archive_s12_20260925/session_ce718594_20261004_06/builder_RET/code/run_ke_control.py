"""One attempt at building the KE control json, resumable via build_controls.process_district's checkpoint. Run
repeatedly (by the retry wrapper) until it exits 0 -- this host crashes python processes unpredictably (see memory
note 'host CPU unstable -> retry + bit-exact check'); each retry resumes from the last saved checkpoint instead of
restarting the ~4+ minute orange-attachment pass from zero."""
import sys
from pathlib import Path
import json

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import build_controls as BC

d = next(x for x in BC.DISTRICTS if x["district"] == "KE")
red, orange = BC.load_components("KE")
print("KE red", len(red), "orange", len(orange), flush=True)
control = BC.process_district(d["district"], d["sheet"], d["baseline_gen"], d["window"], red, orange, d["name"],
                               resumable=True, ckpt_every=100)
out = BC.OUT / "control_KEF-b1_full.json"
out.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote", out, flush=True)
print("counts_by_tier", control["counts_by_tier"])
print("unattached", len(control["unattached_orange"]))
ckpt = BC._ckpt_path("KE")
if ckpt.exists():
    ckpt.unlink()
    print("checkpoint cleared")
