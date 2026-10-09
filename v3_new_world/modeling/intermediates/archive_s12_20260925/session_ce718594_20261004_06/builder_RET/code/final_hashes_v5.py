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
    RET / "code" / "r137_channel_fix.py",
    RET / "code" / "r137_channel_create_result.json",
    RET / "code" / "r136_2a_orient.py",
    RET / "code" / "r136_2b_snap.py",
    RET / "code" / "r136_2c_depth_width.py",
    RET / "code" / "r136_2d_pick_and_apply.py",
    RET / "code" / "carve_2d_demo.py",
    RET / "code" / "make_2d_profile_plates.py",
    RET / "code" / "r136_2c_distributions.py",
    RET / "controls" / "control_LPF-b1_full.json",
    RET / "controls" / "control_LPF-b1_full_PRE2A.json",
    RET / "controls" / "control_KTF-b1_full.json",
    RET / "controls" / "control_KTF-b1_full_PRE2A.json",
    RET / "plates" / "PLATE_LP_narrows_zoom.png",
    RET / "plates" / "PLATE_LP_2d_profile_proof.png",
    RET / "plates" / "PLATE_KT_2d_profile_proof.png",
]
for p in files:
    if p.exists():
        print(f"{sha(p)}  {p.relative_to(RET)}")
    else:
        print(f"MISSING  {p.relative_to(RET)}")
