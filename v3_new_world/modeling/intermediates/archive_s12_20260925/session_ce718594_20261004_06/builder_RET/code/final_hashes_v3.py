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
    RET / "code" / "forensics_clear_sea.py",
    RET / "code" / "forensics_clear_sea2.py",
    RET / "code" / "forensics_clear_sea3.py",
    RET / "code" / "forensics_clear_sea4.py",
    RET / "code" / "finalize_clear_sea.py",
    RET / "code" / "r136_lake_accounting.py",
    RET / "code" / "r136_lake_accounting_result.json",
    RET / "code" / "r136_reclassify_and_genfix.py",
    RET / "code" / "r136_reclass_fix.py",
    RET / "code" / "r136_diagnostics.py",
    RET / "code" / "r136_diagnostics_result.json",
    RET / "code" / "r136_diagnostics2.py",
    RET / "code" / "r136_diagnostics2_result.json",
    RET / "code" / "carve_lake1_demo.py",
    RET / "code" / "make_lake1_zoom_plate.py",
    RET / "controls" / "control_LPF-b1_full.json",
    RET / "controls" / "control_LPF-b1_full_PRECLEARSEAFORENSICS.json",
    RET / "controls" / "control_LPF-b1_full_PRER136LAKES.json",
    RET / "plates" / "PLATE_LP_west_confirmation.png",
    RET / "plates" / "PLATE_LP_east_confirmation.png",
    RET / "plates" / "PLATE_LP_lake1_zoom.png",
    RET / "carves" / "LP_lake1_demo" / "carve_summary.json",
    RET / "carves" / "LP_lake1_demo" / "LP_lake1_demo_carved.npy",
]
for p in files:
    if p.exists():
        print(f"{sha(p)}  {p.relative_to(RET)}")
    else:
        print(f"MISSING  {p.relative_to(RET)}")
