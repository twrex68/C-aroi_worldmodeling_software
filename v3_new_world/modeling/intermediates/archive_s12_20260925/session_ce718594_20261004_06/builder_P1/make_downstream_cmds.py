"""Write the glacial_v5 and drainage_integrity_v5 command JSONs for both branches (control=a, baseline=b), for
run_generic_and_monitor.py. Uses the RECORDED ET glacial args (s12_medium_stage_args_v1.json) unchanged; integrity_v5
has no recorded override in that file, so its own installed defaults are used (stated plainly, not a calibration
choice of this builder's).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
RF_FIELD_BASELINE = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1\uplift_field_20261003_m1_ela_tarem"
FIELD_EDITED = str(HERE / "field_edited")

GLACIAL_ARGS = ["--fjord-w0", "2.0", "--fjord-wmax", "5.0", "--fjord-g0", "200", "--fjord-gmax", "1000", "--fjord-rcap", "0.5"]

for branch, field_dir, lem_dir in (("a", FIELD_EDITED, str(HERE / "outD_a")), ("b", RF_FIELD_BASELINE, str(HERE / "outD_b"))):
    glacial_out = str(HERE / f"glacial_{branch}")
    cmd = ["python", "l3_glacial_v5.py", "--slug", "ela_tarem", "--field", field_dir, "--lem", lem_dir,
           "--out", glacial_out] + GLACIAL_ARGS
    (HERE / f"cmd_glacial_{branch}.json").write_text(json.dumps(cmd, indent=1), encoding="utf-8")

    integrity_out = str(HERE / f"integrity_{branch}")
    heights_path = str(Path(glacial_out) / "ela_tarem_glacial.npy")
    cmd2 = ["python", "l3_drainage_integrity_v5.py", "--slug", "ela_tarem", "--heights", heights_path,
            "--origin", "6556", "2365", "--partition", "partition_20260925_v17e_ela_tarem",
            "--field", field_dir, "--out", integrity_out]
    (HERE / f"cmd_integrity_{branch}.json").write_text(json.dumps(cmd2, indent=1), encoding="utf-8")

print("wrote cmd_glacial_a/b.json, cmd_integrity_a/b.json")
for p in sorted(HERE.glob("cmd_*.json")):
    print(" ", p.name, json.loads(p.read_text()))
