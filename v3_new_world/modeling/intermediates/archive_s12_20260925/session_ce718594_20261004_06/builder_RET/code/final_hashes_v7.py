import hashlib
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


def sha(p, attempts=8):
    last = None
    for _ in range(attempts):
        try:
            return hashlib.sha256(p.read_bytes()).hexdigest()
        except Exception as e:
            last = e
    raise last


files = [
    RET / "code" / "r138_register_yellow_box.py",
    RET / "code" / "r138_yellow_box_registration.json",
    RET / "code" / "r138_register_red_circle.py",
    RET / "code" / "r138_red_circle_registration.json",
    RET / "code" / "r138_update_control.py",
    RET / "code" / "make_r138_schematic.py",
    RET / "controls" / "control_LPF-b1_full.json",
    RET / "controls" / "control_LPF-b1_full_PRER138.json",
    RET / "plates" / "PLATE_LP_r138_falls_raise_schematic.png",
]
for p in files:
    if p.exists():
        print(f"{sha(p)}  {p.relative_to(RET)}  ({p.stat().st_size:,} bytes)")
    else:
        print(f"MISSING  {p.relative_to(RET)}")
