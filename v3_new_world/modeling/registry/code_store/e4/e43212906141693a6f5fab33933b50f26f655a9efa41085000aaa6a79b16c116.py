"""agent_H2 (copied from agent_H/run_win.py, extended): an untracked scratch window run of the Stage D driver with a sheet's
rollout Stage D flags. python run_win.py NAME DRIVER PRESET ISO Y X H W [extra args ...]
  DRIVER: v32 | v33 ; PRESET: ma | et | kt | ku (flags from the generations' PROVENANCE / chain v3m); ISO: fine | coarse
Writes runs/NAME (the driver's --out), work/NAME (fresh --work), logs/NAME.log, logs/NAME.cmd.json."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
COMMON = ["--kalp", "1.25e-3", "--u0", "6e-4", "--D", "0.3", "--acc-scale", "1.0", "--dt", "1e5",
          "--max-steps", "600", "--workers", "4", "--upland-steps", "300", "--family-rough", "--family-rough-v", "2",
          "--upl-t", "2:25,3:12", "--plateau-hill-ceiling", "--plateau-hill-base-fit", "--pass-saddles", "--lone-prominence",
          "--upland-u-headroom", "--upland-peak-fit", "--pass-ramp",
          "--region-kinds", "../intermediates/rf1/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json",
          "--region-kind-set", "hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35"]
HH = ["--hill-headroom", "margin=150;sloc=30"]                  # chain v3m's ROLLOUT_HH default (R106-1, audit F60)
FJD = ["--fjord-detail", "--fjord-detail-set", "rel=24:0;kvar=0;peakfit=1;t=50"]
CASE = ["--small-cell-case", "split=pos;lo=4;rtex=1.0;acc=6"]
PRESETS = {
    "ma": ("maris", "../intermediates/rf1/uplift_field_20260927_v1_maris", HH + CASE),
    "et": ("ela_tarem", "../intermediates/rf1/uplift_field_20260927_v2_ela_tarem", HH),
    "kt": ("kal_torith", "../intermediates/rf1/uplift_field_20260927_v1_kal_torith", HH + FJD + CASE),
    "ku": ("kal_ushar", "../intermediates/rf1/uplift_field_20260929_v1_kal_ushar", HH),
}


def main():
    name, drv, preset, iso = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    y, x, h, w = sys.argv[5:9]
    extra = sys.argv[9:]
    assert iso in ("fine", "coarse"), iso
    slug, field, sheet = PRESETS[preset]
    out = AG / "runs" / name
    work = AG / "work" / name
    assert not out.exists(), out
    assert not work.exists(), f"fresh --work only: {work}"
    seed = os.environ.get("SEED_FROM")          # resume tests: the new work folder is seeded with COPIES of another run's tile checkpoints
    if seed:
        work.mkdir(parents=True)
        for p in sorted((AG / "work" / seed).glob("tile_*.npz")):
            shutil.copy2(p, work / p.name)
        print("seeded", work, "from", seed, sorted(q.name for q in work.iterdir()))
    (AG / "logs").mkdir(exist_ok=True)
    (AG / "runs").mkdir(exist_ok=True)
    cmd = [sys.executable, f"l3_mountain_lem_{drv}.py", "--slug", slug, "--field", field, "--out", str(out), "--work", str(work),
           "--window", y, x, h, w, "--iso-mode", iso] + COMMON + sheet + extra + ["--tag", f"agentH2_{name}"]
    (AG / "logs" / f"{name}.cmd.json").write_text(json.dumps(dict(cmd=cmd, cwd=str(SCRIPTS), start=time.strftime("%Y-%m-%d %H:%M:%S")), indent=1), encoding="utf-8")
    t0 = time.time()
    with open(AG / "logs" / f"{name}.log", "w", encoding="utf-8") as lf:
        rc = subprocess.call(cmd, cwd=str(SCRIPTS), stdout=lf, stderr=subprocess.STDOUT)
    print(name, "rc", rc, "seconds", round(time.time() - t0, 1))
    with open(AG / "logs" / f"{name}.log", "a", encoding="utf-8") as lf:
        lf.write(f"\n## agent_H2 runner: rc {rc}, {round(time.time() - t0, 1)} s\n")
    sys.exit(rc)


if __name__ == "__main__":
    main()
