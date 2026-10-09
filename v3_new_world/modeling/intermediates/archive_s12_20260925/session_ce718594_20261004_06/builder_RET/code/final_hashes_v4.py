import hashlib
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


def sha(p, attempts=5):
    last = None
    for _ in range(attempts):
        try:
            return hashlib.sha256(p.read_bytes()).hexdigest()
        except Exception as e:
            last = e
    raise last


files = [
    RET / "code" / "r137_find_ne_outlet.py",
    RET / "code" / "r137_map_outlet_course.py",
    RET / "code" / "r137_find_spanning_strokes.py",
    RET / "code" / "r137_diagnostics_fjordfix.py",
    RET / "code" / "r137_fjordfix_result.json",
    RET / "code" / "r137_check_orphan_fragments.py",
    RET / "code" / "r137_audit_kt_and_fulllp.py",
    RET / "code" / "r137_duplicate_trunk_audit.json",
    RET / "code" / "r137_extend_34.py",
    RET / "code" / "r137_channel_create.py",
    RET / "code" / "r137_channel_create_result.json",
    RET / "code" / "make_narrows_zoom_plate.py",
    RET / "code" / "make_confirmation_plate.py",
    RET / "controls" / "control_LPF-b1_full.json",
    RET / "controls" / "control_LPF-b1_full_PRER137EXTEND.json",
    RET / "plates" / "PLATE_LP_103_overview_QA.png",
    RET / "plates" / "PLATE_LP_narrows_zoom.png",
    RET / "plates" / "PLATE_LP_west_confirmation.png",
    RET / "plates" / "PLATE_LP_east_confirmation.png",
]
for p in files:
    if p.exists():
        print(f"{sha(p)}  {p.relative_to(RET)}")
    else:
        print(f"MISSING  {p.relative_to(RET)}")
