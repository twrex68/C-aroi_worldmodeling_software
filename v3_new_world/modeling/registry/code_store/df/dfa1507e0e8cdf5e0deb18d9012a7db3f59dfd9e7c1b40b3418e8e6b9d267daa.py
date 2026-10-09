"""agent_H: an untracked scratch window run of the Stage D driver with the rollout's flags for a sheet.
python run_win.py NAME DRIVER PRESET Y X H W [extra args ...]
  DRIVER: v31 | v32 ; PRESET: kt | si | au | ke | et (the sheet's rollout Stage D flags, from the generations' PROVENANCE)
Writes runs/NAME (the driver's --out), work/NAME (fresh --work), logs/NAME.log, logs/NAME.cmd.json."""
import json
import subprocess
import sys
import time
from pathlib import Path

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
COMMON = ["--iso-mode", "fine", "--kalp", "1.25e-3", "--u0", "6e-4", "--D", "0.3", "--acc-scale", "1.0", "--dt", "1e5",
          "--max-steps", "600", "--workers", "4", "--upland-steps", "300", "--family-rough", "--family-rough-v", "2",
          "--upl-t", "2:25,3:12", "--plateau-hill-ceiling", "--plateau-hill-base-fit", "--pass-saddles", "--lone-prominence",
          "--upland-u-headroom", "--upland-peak-fit", "--pass-ramp",
          "--region-kinds", "../intermediates/rf1/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json",
          "--region-kind-set", "hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"]
FJD = ["--fjord-detail", "--fjord-detail-set", "rel=24:0;kvar=0;peakfit=1;t=50"]
CASE = ["--small-cell-case", "split=pos;lo=4;rtex=1.0;acc=6"]
PRESETS = {
    "kt": ("kal_torith", "../intermediates/rf1/uplift_field_20260927_v1_kal_torith", FJD + CASE),
    "si": ("sironia", "../intermediates/rf1/uplift_field_20260927_v1_sironia", CASE),
    "au": ("arisca_ulthwain", "../intermediates/rf1/uplift_field_20260927_v1_arisca_ulthwain", FJD),
    "ke": ("kethara", "../intermediates/rf1/uplift_field_20260927_v1_kethara", FJD),
    "et": ("ela_tarem", "../intermediates/rf1/uplift_field_20260927_v2_ela_tarem", []),
}


def main():
    name, drv, preset = sys.argv[1], sys.argv[2], sys.argv[3]
    y, x, h, w = sys.argv[4:8]
    extra = sys.argv[8:]
    slug, field, sheet = PRESETS[preset]
    out = AG / "runs" / name
    work = AG / "work" / name
    assert not out.exists(), out
    (AG / "logs").mkdir(exist_ok=True)
    (AG / "runs").mkdir(exist_ok=True)
    cmd = [sys.executable, f"l3_mountain_lem_{drv}.py", "--slug", slug, "--field", field, "--out", str(out), "--work", str(work),
           "--window", y, x, h, w] + COMMON + sheet + extra + ["--tag", f"agentH_{name}"]
    (AG / "logs" / f"{name}.cmd.json").write_text(json.dumps(dict(cmd=cmd, cwd=str(SCRIPTS), start=time.strftime("%Y-%m-%d %H:%M:%S")), indent=1), encoding="utf-8")
    t0 = time.time()
    with open(AG / "logs" / f"{name}.log", "w", encoding="utf-8") as lf:
        rc = subprocess.call(cmd, cwd=str(SCRIPTS), stdout=lf, stderr=subprocess.STDOUT)
    print(name, "rc", rc, "seconds", round(time.time() - t0, 1))
    with open(AG / "logs" / f"{name}.log", "a", encoding="utf-8") as lf:
        lf.write(f"\n## agent_H runner: rc {rc}, {round(time.time() - t0, 1)} s\n")
    sys.exit(rc)


if __name__ == "__main__":
    main()
