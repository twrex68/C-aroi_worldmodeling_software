#!/usr/bin/env python3
"""
reassemble.py -- rebuild the Cearoi v13 archive's split files and verify every checksum.

Files over 19 MiB could not cross the device bridge whole, so they were split into
_chunks/<flattened name>.partNNN. Run this once, from inside the archive folder:

    python reassemble.py

It restores each split file to its original path, checks the SHA-256 of every file in the
manifest, and reports anything missing or corrupt. Safe to re-run; it skips files that are
already present and already verify.
"""
import os, sys, json, hashlib

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

root = os.path.dirname(os.path.abspath(__file__))
man = json.load(open(os.path.join(root, "MANIFEST.json")))
ok = bad = missing = rebuilt = 0
for rec in man["files"]:
    p = os.path.join(root, rec["path"])
    if "chunks" in rec and not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        parts = [os.path.join(root, "_chunks", c["name"]) for c in rec["chunks"]]
        if not all(os.path.exists(q) for q in parts):
            print("MISSING CHUNKS for %s" % rec["path"]); missing += 1; continue
        with open(p, "wb") as out:
            for q in parts:
                with open(q, "rb") as f:
                    out.write(f.read())
        rebuilt += 1
    if not os.path.exists(p):
        print("MISSING %s" % rec["path"]); missing += 1; continue
    if sha(p) == rec["sha256"]:
        ok += 1
    else:
        print("CHECKSUM FAILED %s" % rec["path"]); bad += 1

print("\nreassembled %d | verified %d | checksum failures %d | missing %d" % (rebuilt, ok, bad, missing))
if bad == 0 and missing == 0:
    print("archive complete and intact -- _chunks/ can be deleted")
    sys.exit(0)
sys.exit(1)
