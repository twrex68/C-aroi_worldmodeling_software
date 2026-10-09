#!/usr/bin/env python3
"""
c1_s13_track_copy_v1.py (the integrator, 2026-10-03) -- copy ONE file from a scratch/archive location into a NEW rf1
generation, recording the source path and sha256, so that an artefact a subagent produced becomes a tracked input
(R73-1). Run through c1_tracked_run_v2 so PROVENANCE.json is written.

    python c1_s13_track_copy_v1.py --src <file> --out <new rf1 dir> [--name <file name in the generation>] --note "..."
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
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default=None)
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    src = Path(a.src)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    dst = out / (a.name or src.name)
    shutil.copy2(src, dst)
    s_src, s_dst = sha_file(src), sha_file(dst)
    assert s_src == s_dst, "copy mismatch"
    rec = dict(producer="c1_s13_track_copy_v1", date=str(date.today()), source=str(src.resolve()), source_sha256=s_src,
               file=dst.name, bytes=dst.stat().st_size, note=a.note)
    (out / "track_copy.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
