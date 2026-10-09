import hashlib
import json
import statistics as st
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


files = [
    RET / "code" / "measure_norway_branching.py",
    RET / "code" / "norway_branching_stats.json",
    RET / "code" / "norway_fjord_skeleton_QA.png",
    RET / "code" / "detect_yellow_squares.py",
    RET / "code" / "yellow_squares_raw.json",
    RET / "code" / "add_clear_sea.py",
    RET / "code" / "build_controls_v2.py",
    RET / "code" / "run_build_kt.py",
    RET / "code" / "run_build_lp.py",
    RET / "code" / "merge_lp.py",
    RET / "code" / "lp_lake_check.py",
    RET / "code" / "lp_lake_trim.py",
    RET / "code" / "make_cropped_lem.py",
    RET / "code" / "extract_all_v2.py",
    RET / "code" / "carve_batch.py",
    RET / "code" / "carve_lib.py",
    RET / "code" / "make_confirmation_plate.py",
    RET / "merged" / "LP_merge_report.json",
    RET / "extractions" / "extraction_summary_v2.json",
    RET / "controls" / "control_LPF-b1_full.json",
    RET / "controls" / "control_LPF-b1_full_PRELAKECHECK.json",
    RET / "controls" / "control_KTF-b1_full.json",
    RET / "carves" / "KT" / "carve_summary.json",
    RET / "carves" / "KT" / "KT_carved_sample.npy",
    RET / "carves" / "LP" / "carve_summary.json",
    RET / "carves" / "LP" / "LP_carved_sample.npy",
    RET / "plates" / "PLATE_KT_confirmation.png",
    RET / "plates" / "PLATE_LP_west_confirmation.png",
    RET / "plates" / "PLATE_LP_east_confirmation.png",
    RET / "returns_v2" / "REGISTRY_merged.json",
]
for p in files:
    if p.exists():
        print(f"{sha(p)}  {p.relative_to(RET)}")
    else:
        print(f"MISSING  {p.relative_to(RET)}")

print()
for district, cap in [("KT", "carves/KT/carve_summary.json"), ("LP", "carves/LP/carve_summary.json")]:
    d = json.loads((RET / cap).read_text(encoding="utf-8"))
    runs = [r for r in d["runs"] if r.get("ok")]
    elaps = [r["elapsed_seconds"] for r in runs]
    peaks = [r["peak_ws_gb"] for r in runs]
    print(f"{district}: n={len(runs)} elapsed mean={st.mean(elaps):.2f}s min={min(elaps):.2f}s max={max(elaps):.2f}s "
          f"| peak_gb mean={st.mean(peaks):.3f} min={min(peaks):.3f} max={max(peaks):.3f}")
