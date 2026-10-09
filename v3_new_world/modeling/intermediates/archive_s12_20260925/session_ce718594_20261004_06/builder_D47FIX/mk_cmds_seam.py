import json
from pathlib import Path

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47FIX")
RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
LEM = r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_P1\outD_b"

SEAM_COMMON = [
    "--slug", "ela_tarem",
    "--lem", LEM,
    "--field", RF + r"\uplift_field_20261003_m1_ela_tarem",
    "--part", RF + r"\partition_20260925_v17e_ela_tarem",
    "--apron-frac", "0", "--keep-share", "0.10", "--auto-crops", "0",
]

jobs = {
    "cmd_seam_v6_baseline": ["python", str(WS / "l3_seam_grade_v6_src.py")] + SEAM_COMMON + ["--out", str(WS / "outSeam_v6_baseline")],
    "cmd_seam_v7_flagoff": ["python", str(WS / "l3_seam_grade_v7.py")] + SEAM_COMMON + ["--out", str(WS / "outSeam_v7_flagoff")],
    "cmd_seam_v7_flagon": ["python", str(WS / "l3_seam_grade_v7.py")] + SEAM_COMMON + ["--stamp-upland-seam", "band=8;smooth=3;thresh=30;adj=1", "--out", str(WS / "outSeam_v7_flagon")],
}
for name, cmd in jobs.items():
    (WS / f"{name}.json").write_text(json.dumps(cmd), encoding="utf-8")
    print("wrote", name)
