#!/usr/bin/env python3
"""
c1_provenance_backfill_pass2_v2.py -- v1 + the lever-D chain logs (_leverD_*, c1_pass2_leverD_chain_v1.ps1).

c1_provenance_backfill_pass2_v1.py -- BACKFILL provenance sidecars for the R81 pass-2 files that were produced
OUTSIDE the tracked-run wrapper (author, 2026-09-23: "Preserve every generation, its exact source and its reasoning"):

  * the experiment freezes climate_stage_freeze_20260924_exp_{p2a_v1, p2b_v1, p2c_f0..f7}.json -- written by
    c1_climate_stage_freeze_v6.py called directly from the lever chain scripts;
  * the chain attempt logs at the rf1 top level (_l6_v10_*, _recycling_diag_*, _air2d_v5_*, _leverC_*).

For a freeze the record is EXACT, not inferred: its entries are diffed against the production freeze v16, so the
overrides (entry, path, version, sha256) come from the file itself; the freeze tool and the chain script that called it
are hashed into the code store; the reason is the lever's R81 ruling text. Sidecars are <file>.provenance.json
(cearoi-provenance-v1, via cearoi_provenance_v1.write_provenance, which refuses to overwrite). Run it only while no
tracked run is active (the wrapper claims new rf1 entries). Nothing existing is edited.

    python c1_provenance_backfill_pass2_v1.py            (dry run: prints what it would write)
    python c1_provenance_backfill_pass2_v1.py --write
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

import cearoi_provenance_v1 as PV

RF = PV.MOD / "intermediates/rf1"
SCR = PV.SCRIPTS
BASE = RF / "climate_stage_freeze_20260922_v16.json"
TOOL = SCR / "c1_climate_stage_freeze_v6.py"
ME = Path(__file__).resolve()

FREEZES = {
    "climate_stage_freeze_20260924_exp_p2a_v1.json": ("R81 lever A", "c1_pass2_leverA_chain_v1.ps1",
        "pass 2 lever A: precip -> L6 v9 p2a (L8 lake surfaces into L6); read by L7, stage A and L8 of the lever-A chain"),
    "climate_stage_freeze_20260924_exp_p2b_v1.json": ("R81 lever B", "c1_pass2_leverB_chain_v1.ps1",
        "pass 2 lever B: precip -> L6 v10 p2b (L8 land evaporation replaces the fixed 40% recycling); read by stage A and L8"),
    "climate_stage_freeze_20260924_exp_p2c_f0.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F0: air2d -> the snow-albedo air2d v5 p2c, so winds v7 (--lag-entry air2d) derives its lags from it"),
    "climate_stage_freeze_20260924_exp_p2c_f1.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F1: + winds v7 p2c; read by the ocean solve"),
    "climate_stage_freeze_20260924_exp_p2c_f2.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F2: + ocean psi p2c_ocean; read by the thermal core"),
    "climate_stage_freeze_20260924_exp_p2c_f3.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F3: + thermal core p2c; read by the ocean-EBM coupling"),
    "climate_stage_freeze_20260924_exp_p2c_f4.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F4: + coupling p2c; read by air2d v5 p2c_loop"),
    "climate_stage_freeze_20260924_exp_p2c_f5.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C loop F5: + air2d v5 p2c_loop (the loop's air2d); read by L6 v10 p2c"),
    "climate_stage_freeze_20260924_exp_p2c_f6.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C F6: + precip L6 v10 p2c; read by L7"),
    "climate_stage_freeze_20260924_exp_p2c_f7.json": ("R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
        "lever C F7: + koppen L7 p2c; the freeze of record for lever C's stage A and L8 on all eleven sheets"),
}
LOGS = [  # (filename regex, authority, chain script, what)
    (r"^_l6_v10_p2b_attempt\d+\.log$", "R81 lever B", "c1_pass2_leverB_l6_v1.ps1", "stdout of one tracked attempt of L6 v10 p2b"),
    (r"^_recycling_diag_p2b_attempt\d+\.log$", "R81 lever B", "c1_pass2_leverB_recycling_v1.ps1",
     "stdout of one tracked attempt of the land-recycling diagnostic"),
    (r"^_air2d_v5_p2c(_null)?_attempt\d+\.log$", "R81 lever C", "c1_pass2_leverC_air2d_v1.ps1",
     "stdout of one tracked attempt of air2d v5 (null regression or lever run)"),
    (r"^_leverC_.+_attempt\d+\.log$", "R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
     "stdout of one step attempt of the lever-C chain (the step is in the file name)"),
    (r"^_leverD_.+_attempt\d+\.log$", "R81 lever D", "c1_pass2_leverD_chain_v1.ps1",
     "stdout of one step attempt of the lever-D chain (the step is in the file name)"),
]


def entries(p):
    return {e["name"]: e for e in json.loads(p.read_text(encoding="utf-8"))["entries"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    base = entries(BASE)
    tool = PV.code_record(TOOL)
    me = PV.store_code(ME)
    todo = []
    for fn, (auth, chain, why) in FREEZES.items():
        p = RF / fn
        if not p.exists():
            print("  (absent)", fn); continue
        if p.with_name(p.name + ".provenance.json").exists():
            print("  (has sidecar)", fn); continue
        e = entries(p)
        ov = [dict(entry=k, path=v.get("path"), version=v.get("version"), sha256=v.get("sha256"),
                   production_v16=dict(path=base[k].get("path"), version=base[k].get("version")) if k in base else None)
              for k, v in e.items() if k not in base or v.get("sha256") != base[k].get("sha256")
              or v.get("path") != base[k].get("path")]
        cmd = ["v3_new_world/modeling/scripts/c1_climate_stage_freeze_v6.py", "--out", PV.rel(p)]
        for o in ov:
            cmd += ["--override", f"{o['entry']}={o['path']}@{o['version']}"]
        rec = dict(
            why=dict(authority=auth, reason=why, requested_by="author, via the integrator (R81; entries 50-55)"),
            run=dict(command=cmd, cwd="v3_new_world/modeling/scripts", return_code=0, reconstructed_from="the freeze's own "
                     "entries diffed against production freeze v16 (exact); called by the chain script below",
                     chain_script=PV.store_code(SCR / chain)),
            code=tool, inputs=[dict(path=o["path"], sha256=o["sha256"], via="override") for o in ov]
            + [dict(path=PV.rel(BASE), sha256=PV.sha256(BASE), via="base freeze")],
            freeze=None, overrides=ov, outputs=PV.files_of(p),
            created=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
            backfill=dict(by=me, written_because="produced outside c1_tracked_run_v2 (freezes are called directly by the chain)"))
        todo.append((p, rec, f"{len(ov)} override(s): " + ", ".join(o["entry"] for o in ov)))
    for p in sorted(RF.iterdir()):
        if not p.is_file() or p.with_name(p.name + ".provenance.json").exists():
            continue
        for rx, auth, chain, what in LOGS:
            if re.match(rx, p.name):
                rec = dict(why=dict(authority=auth, reason=what, requested_by="author, via the integrator (R81)"),
                           run=dict(chain_script=PV.store_code(SCR / chain), note="wrapper stdout; the tracked run's own "
                                    "log and PROVENANCE are in registry/run_logs and the generation folder"),
                           outputs=PV.files_of(p),
                           created=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                           backfill=dict(by=me))
                todo.append((p, rec, "log"))
                break
    for p, rec, s in todo:
        print(f"  {'WRITE' if a.write else 'would write'} {p.name}.provenance.json  -- {s}")
        if a.write:
            PV.write_provenance(p, rec)
    print(f"{len(todo)} sidecar(s) {'written' if a.write else 'pending (dry run)'}")


if __name__ == "__main__":
    main()
