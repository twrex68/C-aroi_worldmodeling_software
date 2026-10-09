#!/usr/bin/env python3
"""
c1_s13_track_copy_v2.py (the integrator, 2026-10-04) -- v1 for SEVERAL files: copy named files from a scratch/builder
location into one NEW rf1 generation, sha256-verified, with a manifest binding the authority. Run through
c1_tracked_run_v2 so PROVENANCE.json is written.

    python c1_s13_track_copy_v2.py --src <file> [--src <file> ...] --out <new rf1 dir> --note "..." [--authority "..."]
"""
import argparse
import hashlib
import json
import shutil
from datetime import date
from pathlib import Path


def sha_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--authority", default="")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    files = {}
    for s in a.src:
        src = Path(s)
        dst = out / src.name
        shutil.copy2(src, dst)
        h1, h2 = sha_file(src), sha_file(dst)
        assert h1 == h2, src
        files[src.name] = dict(source=str(src.resolve()), sha256=h1, bytes=dst.stat().st_size)
    rec = dict(producer="c1_s13_track_copy_v2", date=str(date.today()), authority=a.authority, note=a.note, files=files)
    (out / "track_copy.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps(dict(files=len(files), out=str(out)), indent=1))


if __name__ == "__main__":
    main()
