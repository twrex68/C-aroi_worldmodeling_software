"""builder_GV8 item 4: run v7 and v9 (mouth-zone flag OFF, i.e. v9's default) on each of the 30 sampled sea/fjord
trunk primaries, on the cropped LP window. One process at a time (host policy). Writes
migration_sample_results.json incrementally (so a partial run is still useful if interrupted)."""
import json
import shutil
import time
from pathlib import Path

import ws_run_gv8 as WR

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
RF = MOD / "intermediates" / "rf1"
GLACIAL_V7 = MOD / "scripts" / "l3_glacial_v7.py"
GLACIAL_V9 = HERE / "l3_glacial_v9.py"
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")

LEM_DIR = RET / "cropped_lem" / "lp_cropped"
FIELD_DIR = RF / "uplift_field_20260927_v2_lp"
SLUG = "lp"

RUNS = HERE / "runs" / "migration_sample"
LOGS = HERE / "logs" / "migration_sample"
RUNS.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)

RESULTS_PATH = HERE / "migration_sample_results.json"


def run_one(tag, script, control_npz, control_set):
    out_dir = RUNS / tag
    if out_dir.exists():
        shutil.rmtree(out_dir)
    cmd = ["python", str(script), "--slug", SLUG, "--field", str(FIELD_DIR), "--lem", str(LEM_DIR),
           "--out", str(out_dir), "--control", str(control_npz), "--control-set", control_set]
    log_path = LOGS / f"{tag}.log"
    meta = WR.run_timed(cmd, log_path)
    meta["tag"] = tag
    meta["ok"] = meta["return_code"] == 0
    if not meta["ok"]:
        meta["log_tail"] = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
    return meta


def main():
    manifest = json.loads((HERE / "migration_sample_manifest.json").read_text(encoding="utf-8"))
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8")) if RESULTS_PATH.exists() else {}
    cset = "control_rcap=0.7;mono_max_extra_m=50"
    t_start = time.time()
    for i, m in enumerate(manifest):
        fid = m["id"]
        npz = Path(m["npz"])
        for eng, script in (("v7", GLACIAL_V7), ("v9", GLACIAL_V9)):
            tag = f"{fid}_{eng}"
            if tag in results and results[tag].get("ok"):
                continue
            print(f"[{i+1}/{len(manifest)}] running {tag} ...", flush=True)
            attempt = 0
            while True:
                attempt += 1
                meta = run_one(tag, script, npz, cset)
                if meta["ok"] or attempt >= 2:
                    break
                print(f"  retry ({tag} failed attempt {attempt}, rc={meta['return_code']})", flush=True)
            results[tag] = meta
            RESULTS_PATH.write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
            print(f"  {tag}: ok={meta['ok']} elapsed={meta['elapsed_seconds']}s peak={meta.get('peak_ws_gb')}GB", flush=True)
    print(f"\nDONE in {round((time.time()-t_start)/60.0, 1)} min")


if __name__ == "__main__":
    main()
