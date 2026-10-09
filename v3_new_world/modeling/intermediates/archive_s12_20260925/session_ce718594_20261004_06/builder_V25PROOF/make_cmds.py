"""[builder_V25PROOF] Build the 6 driver-v41 argv files (3 windows x {off, on}) for the D47/R135 window proof.

Driver args = the medium chain's recorded Stage D args for alturasia (s12_medium_stage_args_v1.json, read-only)
+ the chain's universal additions for a non-fjord sheet (c1_s12_medium_chain_v3.py lines 110-116: alturasia is
NOT in FJORD_SHEETS, so no --fjord-detail; + --fit-texture-preserve --ftp-guard, v41's own guard) + --window.
The ONLY thing adapted per the brief is --window Y0 X0 H W and --field (flagoff vs flagon Stage C output) and
--out/--work/--tag. Nothing else is changed from the recorded medium-chain invocation.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
DRIVER = str(Path(SCRIPTS) / "l3_mountain_lem_v41.py")

ARGS = json.loads((Path(SCRIPTS) / "s12_medium_stage_args_v1.json").read_text(encoding="utf-8"))["sheets"]["alturasia"]["driver"]["args"]
# make the --region-kinds path absolute (it's relative "../intermediates/rf1/..." in the recorded file; the chain
# runs with cwd=scripts so it resolves there too, but an absolute path is unambiguous from any cwd)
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
d_args += ["--fit-texture-preserve", "--ftp-guard"]   # c1_s12_medium_chain_v3.py:113 (v41's own guard, F123; alturasia is not fjord -> no --fjord-detail)
print("driver args (alturasia, medium chain, minus --window/--field/--out/--work/--tag):")
print(json.dumps(d_args, indent=1))

FIELD_OFF = str(HERE.parent / "builder_D47V25" / "outC_v25_flagoff")
FIELD_ON = str(HERE.parent / "builder_D47V25" / "outC_v25_flagon")

WINDOWS = {
    "w1_row4": dict(y0=1706, x0=2959, h=418, w=348, note="row4 volcanic range comp11, bbox+100px margin"),
    "w2_row5": dict(y0=5063, x0=3731, h=355, w=429, note="row5 lone-cluster upland comp83, bbox+100px margin"),
    "w3_row78": dict(y0=2578, x0=2652, h=392, w=767, note="rows 7+8 islands 25033/25032 comp16+comp19 combined bbox+80px margin"),
}

for wname, wb in WINDOWS.items():
    for flag, field in (("off", FIELD_OFF), ("on", FIELD_ON)):
        tag = f"v25proof_{wname}_{flag}"
        out_dir = str(HERE / f"outD_{wname}_{flag}")
        work_dir = str(HERE / f"work_{wname}_{flag}")
        cmd = ["python", DRIVER, "--slug", "alturasia", "--field", field, "--out", out_dir, "--work", work_dir,
               "--window", str(wb["y0"]), str(wb["x0"]), str(wb["h"]), str(wb["w"])] + d_args + ["--tag", tag]
        (HERE / f"cmd_{wname}_{flag}.json").write_text(json.dumps(cmd, indent=1), encoding="utf-8")
        print("wrote", f"cmd_{wname}_{flag}.json", "window", wb)

Path(HERE / "windows_used.json").write_text(json.dumps(WINDOWS, indent=1), encoding="utf-8")
