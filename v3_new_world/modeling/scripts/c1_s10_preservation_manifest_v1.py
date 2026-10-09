#!/usr/bin/env python3
"""
c1_s10_preservation_manifest_v1.py  --  hash every S10 script, data generation file, freeze,
derivation, ruling, plate and run log, so "preserved" is checkable, not asserted
(author 2026-09-22: "record all scripts, data, notes, and a log ...").

Writes v3_new_world/modeling/logs/S10_PRESERVATION_MANIFEST_2026-09-22.json:
path (relative to the project), bytes, sha256, mtime, category, and for generations a status
(production / experiment / superseded / diagnostic) read from the R71-2 baseline list and any
SUPERSEDED.txt. Re-running it later and diffing the JSON shows exactly what changed.
"""
import hashlib
import json
from datetime import date, datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
MOD = PROJECT / "v3_new_world/modeling"
RF = MOD / "intermediates/rf1"
OUT = MOD / "logs/S10_PRESERVATION_MANIFEST_2026-09-22.json"
SINCE = datetime(2026, 9, 22).timestamp()
PRODUCTION = {"l5_winds_20260922_v6", "l4_ocean_20260922_v7_exp_sth", "l4_thermal_core_20260922_v3_sth",
              "l4_ocean_ebm_couple_20260922_v3_r69_sth", "l4_air2d_20260922_v4_r69_sth",
              "l6_precip_20260922_v8_sth", "l7_koppen_20260922_v3_sth", "bathymetry_20260922_v7",
              "physics_mask_20260922_v1"}


def sha(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def status(gen_dir: Path):
    n = gen_dir.name
    if (gen_dir / "SUPERSEDED.txt").exists() or "_superseded" in str(gen_dir):
        return "superseded"
    if n in PRODUCTION:
        return "production"
    if "upw" in n or "exp_" in n or "screen" in n or "lever" in n or "conv_" in n:
        return "experiment"
    if "diag" in n or "regress" in n or "test" in n:
        return "diagnostic"
    return "kept (earlier step / bracket)"


def add(rows, p, cat, st=None):
    rows.append(dict(path=str(p.relative_to(PROJECT)).replace("\\", "/"), bytes=p.stat().st_size,
                     sha256=sha(p), mtime=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                     category=cat, **({"status": st} if st else {})))


def main():
    rows = []
    for p in sorted((MOD / "scripts").rglob("*.py")):
        if p.stat().st_mtime >= SINCE:
            add(rows, p, "script")
    for p in sorted((MOD / "scripts/_superseded").glob("*")):
        add(rows, p, "script (superseded/reconstructed)")
    for g in sorted(RF.iterdir()):
        if g.is_dir() and ("20260922" in g.name or g.name.startswith("_superseded")):
            for p in sorted(g.rglob("*")):
                if p.is_file():
                    add(rows, p, "data", status(p.parent if p.parent != RF else g))
        elif g.is_file() and g.name.startswith("climate_stage_freeze_20260922"):
            add(rows, g, "freeze", "experiment" if "_exp_" in g.name else "production-series")
    for p in sorted((MOD / "derivations").glob("*.md")):
        if p.stat().st_mtime >= SINCE:
            add(rows, p, "derivation")
    for p in sorted((MOD / "logs").rglob("*")):
        if p.is_file() and p != OUT:
            add(rows, p, "run log")
    for p in sorted(PROJECT.glob("*.md")):
        if p.stat().st_mtime >= SINCE:
            add(rows, p, "root note / ruling / record")
    for p in sorted((PROJECT / "Review/overlays and ai output").glob("*.png")):
        if p.stat().st_mtime >= SINCE:
            add(rows, p, "plate")
    for sub in ("canon_final", "reference"):
        for p in sorted((PROJECT / sub).glob("*.md")):
            if p.stat().st_mtime >= SINCE:
                add(rows, p, "canon/reference (edited S10)")
    tot = sum(r["bytes"] for r in rows)
    summary = {}
    for r in rows:
        k = r["category"] + (f" [{r['status']}]" if "status" in r else "")
        s = summary.setdefault(k, [0, 0]); s[0] += 1; s[1] += r["bytes"]
    OUT.write_text(json.dumps(dict(producer="c1_s10_preservation_manifest_v1.py", date=str(date.today()),
                                   files=len(rows), total_bytes=tot,
                                   summary={k: dict(files=v[0], MB=round(v[1] / 2**20, 1)) for k, v in sorted(summary.items())},
                                   entries=rows), indent=1), encoding="utf-8")
    print(f"{len(rows)} files, {tot/2**30:.2f} GB hashed -> {OUT.name}")
    for k, v in sorted(summary.items()):
        print(f"  {k:48s} {v[0]:5d} files {v[1]/2**20:10.1f} MB")


if __name__ == "__main__":
    main()
