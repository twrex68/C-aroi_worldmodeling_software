#!/usr/bin/env python3
"""
c1_archive_scratch_data_v1.py -- R93-5: "The Stage D tile checkpoints and the scratch window-test outputs are copied from
the session scratchpad into intermediates/archive_s12_20260925/ by a tracked archiver, with a sha256 manifest."

    python c1_archive_scratch_data_v1.py --src <session scratchpad> --dest <archive dir> [--catalogue <json>]

Copies every file under --src into --dest, keeping the relative paths. It never overwrites: a file already present
with the same sha256 is skipped, and one that differs is REFUSED and listed. It writes MANIFEST.json (relative path,
bytes, sha256, source mtime) and CATALOGUE.json (what each top-level folder is, from --catalogue plus the folder's own
report or json when there is one). Temporary checkpoint files (*_tmp.npz) are skipped.
"""
import argparse
import hashlib
import json
import shutil
import time
from datetime import date, datetime
from pathlib import Path


def sha(p, bs=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(bs)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dest", required=True)
    ap.add_argument("--catalogue", default=None, help="json {folder: description}")
    a = ap.parse_args()
    src, dest = Path(a.src), Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    man_p = dest / "MANIFEST.json"
    manifest = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else dict(files={}, runs=[])
    cat_in = json.loads(Path(a.catalogue).read_text(encoding="utf-8")) if a.catalogue else {}
    copied = skipped = refused = 0
    refused_list = []
    for p in sorted(src.rglob("*")):
        if not p.is_file() or p.name.endswith("_tmp.npz"):
            continue
        rel = p.relative_to(src).as_posix()
        q = dest / rel
        h = sha(p)
        if q.exists():
            if sha(q) == h:
                skipped += 1
                manifest["files"].setdefault(rel, dict(bytes=p.stat().st_size, sha256=h, mtime=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")))
                continue
            refused += 1; refused_list.append(rel)
            continue
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
        if sha(q) != h:
            raise SystemExit(f"COPY MISMATCH {rel}")
        manifest["files"][rel] = dict(bytes=p.stat().st_size, sha256=h, mtime=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"))
        copied += 1
    manifest["runs"].append(dict(date=str(date.today()), src=str(src), copied=copied, skipped_identical=skipped, refused=refused,
                                 refused_list=refused_list[:200], seconds=round(time.perf_counter() - t0, 1)))
    man_p.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    cat = {}
    for d in sorted(x for x in dest.iterdir() if x.is_dir()):
        entry = dict(description=cat_in.get(d.name, ""), files=sum(1 for _ in d.rglob("*") if _.is_file()))
        for rj in ("report.json", "integrity.json", "routing_qa.json", "fjord_review.json"):
            if (d / rj).exists():
                entry["report"] = rj
        cat[d.name] = entry
    (dest / "CATALOGUE.json").write_text(json.dumps(cat, indent=1), encoding="utf-8")
    total = sum(v["bytes"] for v in manifest["files"].values())
    print(json.dumps(dict(copied=copied, skipped=skipped, refused=refused, files=len(manifest["files"]), gb=round(total / 1e9, 2))))


if __name__ == "__main__":
    main()
