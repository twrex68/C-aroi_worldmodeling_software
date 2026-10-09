"""[builder_V25PROOF] Build the v43 driver argv files: w2 OFF (null-path proof vs the existing v41 OFF output) and
w2/w3 ON (acceptance vs the existing v41 ON outputs). Identical args/windows to the v41 runs (make_cmds.py) --
only the driver path, --out, --work and --tag change, so this really is an apples-to-apples v41-vs-v43 comparison.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
DRIVER_V43 = str(HERE / "l3_mountain_lem_v43.py")

ARGS = json.loads((Path(SCRIPTS) / "s12_medium_stage_args_v1.json").read_text(encoding="utf-8"))["sheets"]["alturasia"]["driver"]["args"]
d_args = []
i = 0
while i < len(ARGS):
    tok = ARGS[i]
    if tok == "--region-kinds":
        d_args += [tok, str(Path(RF) / "rough_region_bindings_20260926_v2" / "rough_region_bindings_all_v2.json")]
        i += 2
        continue
    d_args.append(tok)
    i += 1
d_args += ["--fit-texture-preserve", "--ftp-guard"]

FIELD_OFF = str(HERE.parent / "builder_D47V25" / "outC_v25_flagoff")
FIELD_ON = str(HERE.parent / "builder_D47V25" / "outC_v25_flagon")

WINDOWS = json.loads((HERE / "windows_used.json").read_text(encoding="utf-8"))

RUNS = [
    ("w2_row5", "off", FIELD_OFF),   # null-path proof
    ("w2_row5", "on", FIELD_ON),     # acceptance
    ("w3_row78", "on", FIELD_ON),    # acceptance
]
for wname, flag, field in RUNS:
    wb = WINDOWS[wname]
    tag = f"v43proof_{wname}_{flag}"
    out_dir = str(HERE / f"outD_{wname}_{flag}_v43")
    work_dir = str(HERE / f"work_{wname}_{flag}_v43")
    cmd = ["python", DRIVER_V43, "--slug", "alturasia", "--field", field, "--out", out_dir, "--work", work_dir,
           "--window", str(wb["y0"]), str(wb["x0"]), str(wb["h"]), str(wb["w"])] + d_args + ["--tag", tag]
    (HERE / f"cmd_{wname}_{flag}_v43.json").write_text(json.dumps(cmd, indent=1), encoding="utf-8")
    print("wrote", f"cmd_{wname}_{flag}_v43.json")
