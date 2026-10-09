r"""archive_session_scratchpad_v2.py (the integrator, 2026-10-06) -- preserves the S13 session ce718594 scratchpad.

v1's method unchanged (see archive_session_scratchpad_v1.py): every top-level entry of the scratchpad is MOVED (same
volume C:, a rename) into
  v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/
after a catalogue entry is written: purpose (from PURPOSE, the integrator's record reconstructed post-crash from
rulings R126-R138 and the S13 plan's §4.1a-f; '?' where unknown), size, file count, extension counts, and the sha256
of every code / report file under 2 MB. Nothing is deleted. Re-running refuses entries already present at the
destination. The session crashed ~12:45 2026-10-06 without archiving itself; the stray twin scratchpad ...440e (a
session-id path typo, one 11-byte stub) is folded in beforehand as _stray_440e/.

Usage: python archive_session_scratchpad_v2.py <scratchpad dir> [--dry]
"""
import hashlib, json, os, shutil, sys, time
from pathlib import Path

DEST = Path(__file__).resolve().parents[2] / "intermediates" / "archive_s12_20260925" / "session_ce718594_20261004_06"
HASH_EXT = {".py", ".md", ".json", ".txt", ".sh", ".log", ".out", ".err"}
PURPOSE = {
    "builder_P1": "W0.5 proof 1: scaffold survival through the real driver v41 (plan 4.1a; survival_table.json; its saved baseline window is the v42/v43 acceptance test)",
    "builder_P23": "W0.5 proofs 2+3 (mountain-enclosed basins; lake semantics)",
    "builder_P4": "W0.5 proof 4 (completion records)",
    "builder_V42": "driver v42 --control: persistent forcing experiment (plan 4.1b; RECORDED candidate, not installed; the name is burned)",
    "builder_G6": "glacial v6 --control: control graph as imposed trunk network (plan 4.1c)",
    "builder_G7": "glacial v7: the v6 gap fixes; INSTALLED as scripts/l3_glacial_v7.py (plan 4.1d)",
    "builder_D47": "D47 read-only diagnosis on F80 + the octant moat detector calibration (plan 4.1e; c1_s13_moat_check_v1)",
    "builder_D47FIX": "Stage C v24 --stamp-base-rise + seam v7 --stamp-upland-seam (plan 4.1f; site_table_v24.json, zs_moat_check_v24.json)",
    "builder_D47V25": "Stage C v25: summits rise with the base, 8,424 m planetary cap only (R135-1 option 3; INSTALLED)",
    "builder_V25PROOF": "the v25 x driver-v41 window proof (3 windows, all four R129 sites) + driver v43 gate-logic acceptance (plate_w*.png, w*_analysis.json)",
    "builder_CID": "continent split-line extraction round 1 (R126 -> rf1/continent_ids_20261004_v1)",
    "builder_CID2": "continent split round 2: the corrected plates / final labels (R126)",
    "builder_ENDO": "the R117-9 endorheic-slot decision plates (the input the author answered in R127)",
    "builder_RT": "basin routing: verification plates + the ledger rf1/basin_routing_20261004_v1 (R127/R128/R130)",
    "builder_W2": "W2 compositions: ET L1/L2/L3, the L2-a1/a2 lineage (discarded R133), the 14 fjord marking plates + REGISTRY, extract_strokes.py (skeleton-graph extractor), carves_l2a2 incl. L2-a2_carved.npy",
    "builder_RET": "the author's drawing returns, end to end (R133-R138): extraction, the five -b1 district controls, R134 KE lake corrections, R135 LP/KT subordinate generation + clear-sea forensics, the R136 geometric round, R137/R138 registration (falls box, raise mask), carve previews",
    "builder_GV8": "glacial v8 (receiving datum) + v9 (sculpt-domain admission) builds, proofs, acceptance and the 30-feature migration sample (R136-2; v9 INSTALLED 2026-10-06)",
    "runner_A5": "?",
    "runner_W1INV": "the W1 basin inventory runs (rf1/basin_inventory2_20261004_w1_*; logs s13_w1_inventory_*)",
    "make_windows_manifest.py": "the scripts/s13_windows_v1.json window-manifest producer",
    "physical_sizes.py": "disk-retention triage measurement (2026-10-03; the triage operation itself is paused)",
    "physical_sizes.json": "disk-retention triage measurement output",
    "rf1_sizes.json": "disk-retention triage: rf1 per-generation sizes",
    "dup_verify.json": "disk-retention triage: duplicate verification",
    "_lp3_lakes_preview.png": "the LP-F3 interior-lakes preview (R133's lake revision)",
    "_stray_440e": "a path-typo twin scratchpad (session id ...440e): one 11-byte stub of builder_RET/code/r136_reclass_summary.py",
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
               note="moved, not copied (same volume rename); nothing deleted; written post-crash by the follow-up session",
               entries=[])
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
