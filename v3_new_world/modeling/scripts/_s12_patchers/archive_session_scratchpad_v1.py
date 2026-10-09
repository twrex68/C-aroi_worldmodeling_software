r"""archive_session_scratchpad_v1.py (the integrator, 2026-10-03) -- preserves a whole session scratchpad in the project archive.

The S12 session 4a6a0a52 scratchpad (~364 GB, 221 entries) cannot be COPIED (C: has ~165 GB free), so every top-level entry is
MOVED (same volume: a rename, no extra space) into
  v3_new_world/modeling/intermediates/archive_s12_20260925/session_4a6a0a52_20261001_03/
after a catalogue is written: per entry its purpose (from PURPOSE below, the integrator's record; '?' where only the audit's
agent letter is known), size, file count, extension counts, and the sha256 of every code / report file under 2 MB
(.py .md .json .txt .sh .log), so the archived code and findings stay verifiable. Nothing is deleted. Re-running refuses
entries already present at the destination.

Usage: python archive_session_scratchpad_v1.py <scratchpad dir> [--dry]
"""
import hashlib, json, os, shutil, sys, time
from pathlib import Path

DEST = Path(__file__).resolve().parents[2] / "intermediates" / "archive_s12_20260925" / "session_4a6a0a52_20261001_03"
HASH_EXT = {".py", ".md", ".json", ".txt", ".sh", ".log", ".out", ".err"}
PURPOSE = {
    # earlier S12 agents (the audit names them; see F41-F82)
    "agent_A": "S12 subagent A (2026-09-26; lones / ADQ-113 work, driver v19-v22 era)",
    "agent_A2": "S12 subagent A2 (2026-09-26 19:00; a driver patcher round)",
    "agent_B": "S12 subagent B (Sonnet): the rough-country bindings producer and island inventory v2",
    "agent_B2": "S12 subagent B2 (2026-09-26 19:00; a patcher round)",
    "agent_C": "S12 subagent C (bindings v2, fjord regions v2, Stage C work during the ET runs)",
    "agent_D": "S12 subagent D (2026-09-27; a patcher round)",
    "agent_E": "S12 subagent E: driver v25 per-kind dissection calibration (R104)",
    "agent_F": "S12 subagent F: Stage C v18-v20 island plateau contract (R104-7)",
    "agent_F2": "fjord extension producer design F2 (R117-1; l3_fjord_extension_v1)",
    "agent_F3": "fjord extension fixes F3",
    "agent_F4": "fjord extension fixes F4 (final producer 4512ca9b...)",
    "agent_G": "S12 subagent G: driver v28 fjord detail (R104-8)",
    "agent_G2": "S12 subagent G2: driver v31 small-cell case (R105)",
    "agent_H": "S12 subagent H: driver v32 hill headroom (R106-1)",
    "agent_H2": "S12 subagent H2: driver v33 inverse isotropic resample (Maris coarse)",
    "agent_I": "S12 subagent I: the seam grade producer l3_seam_grade_v1-v3 (R106-2) incl. full-sheet tests",
    "agent_J": "S12 subagent J: cearoi_s12_sheet_geom_v1 adapter + the Polnaria producer set (F66)",
    "agent_K": "S12 subagent K: Stage H world-island geometry, Titha layout / rifts / canyons (R111-R113)",
    "agent_L": "S12 subagent L: sea-cliff / spike work (found D36; R107-R110)",
    "agent_M": "S12 subagent M: driver v35 tile plan (Stage H / rebuild)",
    "agent_N": "S12 subagent N: Stage I base stitch (b1) and lib work",
    "agent_N2": "S12 subagent N2: Stage I stitch fixes (2026-10-02)",
    "agent_N3": "S12 subagent N3: stitch lib v2 attempt (stopped mid-edit; superseded by N4)",
    "agent_N4": "S12 subagent N4: cearoi_world_stitch_lib_v2 clean rebuild (cf04c2a6...)",
    # this session's medium-update work
    "worker_A1": "Worker A1: the shared diagnostic renderer cearoi_diag_render_v1 + baseline gate table",
    "worker_B": "Worker B (Opus 4.8): combs atlas, cause ladder, metric suite cearoi_comb_metrics_v1, RUNBOOK_comb_repair_v1 (F101)",
    "worker_B1": "Worker B1: bathymetry pre-flight runbook v1",
    "worker_B2": "Worker B2: T0 trench, reef widths, fjord sill, tile engine v3, walls diagnostics (bathymetry front)",
    "worker_MI": "Worker MI (Opus 4.8): mountain interiors design l3_mountain_interiors_v1 + seam v6 MI patcher (F103)",
    "worker_MIP": "Worker MIP: interior extent plates (mf sensitivity)",
    "worker_FD": "fjord-district marking plates (stopped as redundant)",
    "worker_FDX": "Worker FDX: extraction of the author's fjord districts (F100)",
    "worker_ALTB": "Worker ALTB: the Alturasia low-basin mask (R124-2; use 'raw')",
    "builder_B": "Builder B (Opus 4.8): cearoi_erosion_v7 D-infinity + driver v38 (F104)",
    "builder_C1": "Builder C1 (Opus 4.8): fjord regions v4 --districts + glacial v6 dinf test (F106)",
    "builder_C2": "Builder C2 (Opus 4.8): interiors v2 + seam v6 (F105)",
    "builder_C23": "Sonnet builder C23: Stage C v23 support taper + family warp/blend (F110)",
    "builder_FR5": "Sonnet builder FR5: fjord regions v5 --axis spine (F119)",
    "builder_I3": "Sonnet builder I3: interiors v3 (F107)",
    "builder_I4": "Sonnet builder I4: interiors v4 (+ the integrator's v5 patcher) (F109)",
    "builder_I6": "Sonnet builder I6: interiors v6 (F111)",
    "builder_I7": "Sonnet builder I7: interiors v7 (F113)",
    "builder_I8": "Sonnet builder I8: interiors v8 (F114)",
    "builder_I9": "Sonnet builder I9: interiors v9 (F116)",
    "builder_I10": "the integrator: interiors v10 patcher + ET pass-B tests (F116/F117)",
    "builder_I11": "Sonnet builder I11: interiors v11 (F120)",
    "builder_P9": "Sonnet builder P9: plains v9 (flags not adopted, F115)",
    "builder_P10": "Sonnet builder P10: plains v10 routing candidates (not adopted, F118)",
    "builder_P11": "the integrator: plains v11 feather-dedot test (not adopted, F118)",
    "builder_R3": "Sonnet builder R3: renderer v3 cearoi_diag_render_v3 (F122)",
    "builder_V39": "Sonnet builder V39: driver v39 local band strike (+ integrator memory fix) (F108)",
    "runner_I10": "Sonnet runner I10: interiors v10 full proofs + plate (F117)",
    "runner_S7": "Sonnet runner S7: the D41 basin deposition experiment (F112)",
    "runner_prov": "Haiku runner: provenance trace of the F80 candidates (F121)",
    "runner_null": "Haiku runner: null-equivalence check (outputs partly elsewhere: nc_31849, nullcheck_604069) (F121)",
    "nullcheck_int": "the integrator: null-equivalence re-run of integrity / Stage C / driver (F121 addendum)",
    "nc_31849": "Haiku null-check outputs (glacial, plains, seam pairs)",
    "nullcheck_604069": "Haiku null-check outputs (duplicate set)",
    "integ_v5": "the integrator: interiors v5 lake tests (Maris, ET) (F109)",
    "bandtest": "the integrator: the erodibility-band window test that withdrew the bands (F124)",
    "_work_medium": "Stage D tile checkpoints of the ET medium pilot m1/m2 (field uplift_field_20261003_m1, bands on)",
    "_work_medium_m3": "Stage D tile checkpoints of the stopped ET pilot m3 (no bands; partial)",
    "SPEC_sonnet_builds_v1.md": "the integrator's specs S1-S7 for the Sonnet builds",
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    src = Path(sys.argv[1]); dry = "--dry" in sys.argv
    DEST.mkdir(parents=True, exist_ok=True)
    cat = dict(producer=Path(__file__).name, written=time.strftime("%Y-%m-%d %H:%M"), source=str(src), dest=str(DEST),
               note="moved, not copied (C: free space < scratchpad size); nothing deleted", entries=[])
    for p in sorted(src.iterdir()):
        if p.name == "__pycache__":
            continue
        e = dict(name=p.name, kind="dir" if p.is_dir() else "file", purpose=PURPOSE.get(p.name, PURPOSE.get(p.name.split(".")[0], "?")))
        files = [p] if p.is_file() else [Path(r) / f for r, _, fs in os.walk(p) for f in fs if "__pycache__" not in r]
        e["files"] = len(files); e["bytes"] = sum(f.stat().st_size for f in files if f.exists())
        ext = {}
        for f in files:
            ext[f.suffix.lower()] = ext.get(f.suffix.lower(), 0) + 1
        e["ext"] = dict(sorted(ext.items(), key=lambda kv: -kv[1])[:8])
        e["sha256"] = {str(f.relative_to(src)).replace("\\", "/"): sha(f) for f in files
                       if f.suffix.lower() in HASH_EXT and f.stat().st_size < 2_000_000}
        d = DEST / p.name
        if d.exists():
            e["moved"] = "REFUSED: destination exists"
        elif dry:
            e["moved"] = "dry"
        else:
            shutil.move(str(p), str(d)); e["moved"] = "ok"
        cat["entries"].append(e)
        print(f"{e['moved']:>4} {p.name} ({e['files']} files, {e['bytes'] / 1e9:.2f} GB)", flush=True)
    out = DEST / "SESSION_CATALOGUE.json"
    if not dry:
        n = 1
        while out.exists():
            n += 1; out = DEST / f"SESSION_CATALOGUE_{n}.json"
        out.write_text(json.dumps(cat, indent=1), encoding="utf-8")
        print("catalogue", out)
    print("entries", len(cat["entries"]), "bytes", sum(e["bytes"] for e in cat["entries"]))


if __name__ == "__main__":
    main()
