"""builder_GV8: run v7 (installed, unmodified) and v8 (this workspace's new build) through the SAME subprocess
runner on: (1) two null-path pairs (no-control; control-but-no-datum, both on the small ET window for speed) and
(2) three real-case acceptance controls (lake-draining primary, sea-mouth primary, a junction pair), on builder_RET's
cropped LP LEM. One process at a time (R15-11/host-note: another builder may be running Stage D jobs on this host).
"""
import json
import shutil
import sys
from pathlib import Path

import ws_run_gv8 as WR

HERE = Path(__file__).resolve().parent
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = PROJECT / "v3_new_world" / "modeling"
RF = MOD / "intermediates" / "rf1"
GLACIAL_V7 = MOD / "scripts" / "l3_glacial_v7.py"
GLACIAL_V8 = HERE / "l3_glacial_v8.py"
GLACIAL_V9 = HERE / "l3_glacial_v9.py"

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
P1 = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_P1")

BASELINE = {
    "ET": dict(slug="ela_tarem", lem_dir=P1 / "outD_b", field_dir=RF / "uplift_field_20261003_m1_ela_tarem"),
    "LP": dict(slug="lp", lem_dir=RET / "cropped_lem" / "lp_cropped", field_dir=RF / "uplift_field_20260927_v2_lp"),
}

RUNS = HERE / "runs"
LOGS = HERE / "logs"
RUNS.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)


def run_one(tag, script, district, control_npz=None, control_set=None):
    base = BASELINE[district]
    out_dir = RUNS / tag
    if out_dir.exists():
        shutil.rmtree(out_dir)
    cmd = ["python", str(script), "--slug", base["slug"], "--field", str(base["field_dir"]), "--lem", str(base["lem_dir"]),
           "--out", str(out_dir)]
    if control_npz is not None:
        cmd += ["--control", str(control_npz)]
    if control_set:
        cmd += ["--control-set", control_set]
    log_path = LOGS / f"{tag}.log"
    meta = WR.run_timed(cmd, log_path)
    meta["tag"] = tag
    meta["script"] = script.name
    meta["out_dir"] = str(out_dir)
    ok = meta["return_code"] == 0
    meta["ok"] = ok
    if not ok:
        meta["log_tail"] = log_path.read_text(encoding="utf-8", errors="replace")[-3000:]
    return meta


def main():
    results = {}
    jobs = [
        # null path 1: no --control at all, ET window
        ("null1_v7", GLACIAL_V7, "ET", None, None),
        ("null1_v8", GLACIAL_V8, "ET", None, None),
        # null path 2: --control given, feature has NO datum field (builder_RET's own ET_trunk_1 fixture, read-only)
        ("null2_v7", GLACIAL_V7, "ET", RET / "carves" / "ET" / "ET_trunk_1.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("null2_v8", GLACIAL_V8, "ET", RET / "carves" / "ET" / "ET_trunk_1.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("null1_v9", GLACIAL_V9, "ET", None, None),
        ("null2_v9", GLACIAL_V9, "ET", RET / "carves" / "ET" / "ET_trunk_1.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        # acceptance A: lake-draining primary LP_trunk_771, both engines on the SAME (datum-bearing) control --
        # v7 ignores the unknown "datum"/"receiving_level_m" keys and runs exactly as it always has (design mode)
        ("A_lake_v7", GLACIAL_V7, "LP", HERE / "controls" / "A_lake_LP_trunk_771.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("A_lake_v8", GLACIAL_V8, "LP", HERE / "controls" / "A_lake_LP_trunk_771.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        # acceptance B: sea-mouth primary LP_trunk_1
        ("B_sea_v7", GLACIAL_V7, "LP", HERE / "controls" / "B_sea_LP_trunk_1.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("B_sea_v8", GLACIAL_V8, "LP", HERE / "controls" / "B_sea_LP_trunk_1.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        # acceptance C: junction pair (trunk + branch)
        ("C_junction_v7", GLACIAL_V7, "LP", HERE / "controls" / "C_junction_LP_trunk_771_pair.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("C_junction_v8", GLACIAL_V8, "LP", HERE / "controls" / "C_junction_LP_trunk_771_pair.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        # ---- v9 acceptance: per-station depth + domain admission (always on in receiving mode) + the mouth-zone
        # flag OFF (default) and ON ([PROPOSED] 15 km demo value), on the SAME v9 (depth+datum) control fixtures
        ("A_lake_v9_zoff", GLACIAL_V9, "LP", HERE / "controls" / "A_lake_LP_trunk_771_v9.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("A_lake_v9_zon", GLACIAL_V9, "LP", HERE / "controls" / "A_lake_LP_trunk_771_v9.npz", "control_rcap=0.7;mono_max_extra_m=50;authored_floor_zone_km=15"),
        ("B_sea_v9_zoff", GLACIAL_V9, "LP", HERE / "controls" / "B_sea_LP_trunk_1_v9.npz", "control_rcap=0.7;mono_max_extra_m=50"),
        ("B_sea_v9_zon", GLACIAL_V9, "LP", HERE / "controls" / "B_sea_LP_trunk_1_v9.npz", "control_rcap=0.7;mono_max_extra_m=50;authored_floor_zone_km=15"),
        ("C_junction_v9_zoff", GLACIAL_V9, "LP", HERE / "controls" / "C_junction_LP_trunk_771_pair_v9.npz", "control_rcap=0.7;mono_max_extra_m=50"),
    ]
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    for tag, script, district, control_npz, control_set in jobs:
        if only and tag not in only:
            continue
        print(f"--- running {tag} ({script.name} on {district}) ---", flush=True)
        meta = run_one(tag, script, district, control_npz, control_set)
        results[tag] = meta
        print(json.dumps(meta, indent=1, default=str))
    results_path = HERE / "run_results.json"
    prior = json.loads(results_path.read_text(encoding="utf-8")) if results_path.exists() else {}
    prior.update(results)
    results_path.write_text(json.dumps(prior, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
