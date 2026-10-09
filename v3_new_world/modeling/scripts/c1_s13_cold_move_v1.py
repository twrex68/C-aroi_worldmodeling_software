#!/usr/bin/env python3
"""
c1_s13_cold_move_v1.py (the integrator, 2026-10-03; the author's approval of CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md §5:
"move files to f and delete per proposed plan").

Moves rf1 generations (or any directory entries) to the cold archive on F: with VERIFICATION BEFORE DELETION:
  for each entry:  1. sha256 every file at the source;  2. robocopy the entry to the destination (/E /COPY:DAT /R:2 /W:5 /MT:8);
                   3. sha256 every file at the destination;  4. compare file sets and hashes;  5. only if identical: delete the
                   source;  6. append the entry (files, bytes, hashes, timestamps) to the ledger.
  A mismatch leaves BOTH copies in place and is reported. Re-running skips entries already in the ledger with status "moved".

    python c1_s13_cold_move_v1.py --triage <RETENTION_TRIAGE csv> --classes MOVE,RECORD --src-root <rf1> --dst-root <F:\...>
                                  --ledger <json> [--only name1,name2] [--dry]
    python c1_s13_cold_move_v1.py --entries <dir1> <dir2> ... --dst-root <F:\...> --ledger <json>

Hashing is the cost: every byte is read twice (source and destination). On this host that is roughly 10-15 min per 100 GB
per side.
"""
import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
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


def hash_tree(root: Path):
    out = {}
    if root.is_file():
        return {root.name: (root.stat().st_size, sha_file(root))}
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = Path(dp) / f
            rel = str(p.relative_to(root)).replace("\\", "/")
            out[rel] = (p.stat().st_size, sha_file(p))
    return out


def robocopy(src: Path, dst: Path):
    if src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return 0
    dst.mkdir(parents=True, exist_ok=True)
    cmd = ["robocopy", str(src), str(dst), "/E", "/COPY:DAT", "/DCOPY:DAT", "/R:2", "/W:5", "/MT:8", "/NFL", "/NDL", "/NP", "/NJH"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode   # robocopy: < 8 = success


def load_ledger(p: Path):
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return dict(schema="cearoi_cold_move_ledger_v1", created=time.strftime("%Y-%m-%d %H:%M"), entries={})


def save_ledger(p: Path, led):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(led, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--triage", default=None)
    ap.add_argument("--classes", default="MOVE,RECORD")
    ap.add_argument("--src-root", default=None)
    ap.add_argument("--entries", nargs="*", default=None)
    ap.add_argument("--dst-root", required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--only", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    dst_root = Path(a.dst_root)
    dst_root.mkdir(parents=True, exist_ok=True)
    ledger_p = Path(a.ledger)
    led = load_ledger(ledger_p)

    items = []
    if a.triage:
        classes = set(a.classes.split(","))
        with open(a.triage, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["klass"] in classes:
                    items.append(Path(a.src_root) / r["entry"])
    if a.entries:
        items += [Path(e) for e in a.entries]
    if a.only:
        keep = set(a.only.split(","))
        items = [p for p in items if p.name in keep]
    items = [p for p in items if p.exists()]
    print(f"{len(items)} entries to move -> {dst_root}", flush=True)

    tot_bytes = 0; t0 = time.time(); n_done = 0; n_skip = 0; n_fail = 0
    for src in items:
        key = str(src)
        if led["entries"].get(key, {}).get("status") == "moved":
            n_skip += 1
            continue
        dst = dst_root / src.name
        t1 = time.time()
        if a.dry:
            print(f"DRY {src.name}"); continue
        try:
            h_src = hash_tree(src)
            b = sum(v[0] for v in h_src.values())
            if dst.exists():
                h_pre = hash_tree(dst)
                if h_pre != h_src:
                    # a previous partial copy: remove and recopy
                    shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
            rc = robocopy(src, dst)
            if src.is_dir() and rc >= 8:
                raise RuntimeError(f"robocopy rc {rc}")
            h_dst = hash_tree(dst)
            if h_dst != h_src:
                missing = sorted(set(h_src) - set(h_dst))[:5]
                diff = sorted(k for k in h_src if k in h_dst and h_src[k] != h_dst[k])[:5]
                led["entries"][key] = dict(status="MISMATCH", dst=str(dst), files=len(h_src), bytes=b, missing=missing, differing=diff,
                                           time=time.strftime("%Y-%m-%d %H:%M"))
                save_ledger(ledger_p, led); n_fail += 1
                print(f"MISMATCH {src.name}: missing {missing} differing {diff} -- source KEPT", flush=True)
                continue
            # verified: delete the source
            if src.is_dir():
                shutil.rmtree(src)
            else:
                src.unlink()
            led["entries"][key] = dict(status="moved", dst=str(dst), files=len(h_src), bytes=b, sha256={k: v[1] for k, v in h_src.items()},
                                       time=time.strftime("%Y-%m-%d %H:%M"), seconds=round(time.time() - t1, 1))
            save_ledger(ledger_p, led)
            tot_bytes += b; n_done += 1
            print(f"moved {src.name}: {len(h_src)} files, {b / 1e9:.2f} GB in {time.time() - t1:.0f} s  (total {tot_bytes / 1e9:.1f} GB, {time.time() - t0:.0f} s)", flush=True)
        except Exception as e:
            led["entries"][key] = dict(status="ERROR", dst=str(dst), error=repr(e), time=time.strftime("%Y-%m-%d %H:%M"))
            save_ledger(ledger_p, led); n_fail += 1
            print(f"ERROR {src.name}: {e!r} -- source KEPT", flush=True)
    print(json.dumps(dict(moved=n_done, skipped=n_skip, failed=n_fail, gb=round(tot_bytes / 1e9, 1), seconds=round(time.time() - t0)), indent=1))


if __name__ == "__main__":
    main()
