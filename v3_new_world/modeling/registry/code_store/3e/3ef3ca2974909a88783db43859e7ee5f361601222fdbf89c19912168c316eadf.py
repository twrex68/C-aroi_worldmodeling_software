#!/usr/bin/env python3
"""
c1_archive_bundle_manifest_v1.py  --  R72: prepare (NOT move) the cold-archive bundles for the
R7 native-height trials and the b1 terrain build (author, 2026-09-23: "Plan the R7 + b1 cold
bundles"; Codex ARCHIVE_PROPOSAL A1/A2).

For each bundle it records every member (relative path, bytes, sha256, mtime), and it scans the
project for REFERENCES to the bundle's paths (scripts, docs, JSON, freezes), so that a later move
cannot strand a consumer. It copies nothing, moves nothing and deletes nothing.

Writes v3_new_world/modeling/archive_plans/<bundle>_manifest.json and references.json.

Run:  python c1_archive_bundle_manifest_v1.py
"""
import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = PROJECT / "v3_new_world/modeling/archive_plans"
BUNDLES = {
    "A1_heights_r7_20260918": sorted(p for p in RF.iterdir() if p.is_dir() and p.name.startswith("heights_r7_20260918")),
    "A2_b1_terrain_build": [RF / "b1"],
}
SCAN_EXT = {".py", ".md", ".json", ".txt", ".ps1", ".sh", ".csv", ".yaml", ".yml"}
SKIP_DIRS = {".python-packages", "__pycache__", ".git", "project_catalog_20260923", "archive_plans"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 23), b""):
            h.update(b)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, roots in BUNDLES.items():
        rows = []
        for r in roots:
            for p in sorted(r.rglob("*")):
                if p.is_file():
                    st = p.stat()
                    rows.append(dict(path=str(p.relative_to(PROJECT)).replace("\\", "/"), bytes=st.st_size,
                                     sha256=sha(p), mtime=datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")))
        tot = sum(x["bytes"] for x in rows)
        (OUT / f"{name}_manifest.json").write_text(json.dumps(dict(
            bundle=name, producer="c1_archive_bundle_manifest_v1.py", date=str(date.today()),
            roots=[str(r.relative_to(PROJECT)).replace("\\", "/") for r in roots],
            files=len(rows), total_bytes=tot, members=rows), indent=1), encoding="utf-8")
        summary[name] = dict(files=len(rows), GiB=round(tot / 2**30, 2),
                             roots=[r.name for r in roots])
        print(f"{name}: {len(rows)} files, {tot/2**30:.2f} GiB hashed", flush=True)

    # ---- reference scan -------------------------------------------------------
    pats = {"A1_heights_r7_20260918": re.compile(r"heights_r7_20260918"),
            "A2_b1_terrain_build": re.compile(r"(rf1[/\\]b1\b|[\"'/\\]b1[/\\]|\bb1/|RF\s*/\s*[\"']b1[\"']|/b1\")")}
    refs = {k: [] for k in pats}
    bundle_roots = [r for rs in BUNDLES.values() for r in rs]
    for p in PROJECT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in SCAN_EXT:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if any(str(p).startswith(str(r)) for r in bundle_roots):
            continue
        try:
            if p.stat().st_size > 20_000_000:
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for k, rx in pats.items():
            hits = [i + 1 for i, line in enumerate(txt.splitlines()) if rx.search(line)]
            if hits:
                refs[k].append(dict(file=str(p.relative_to(PROJECT)).replace("\\", "/"), lines=hits[:20],
                                    n=len(hits), kind=p.suffix.lower()))
    for k in refs:
        refs[k].sort(key=lambda r: r["file"])
        summary[k]["referencing_files"] = len(refs[k])
        summary[k]["referencing_code"] = [r["file"] for r in refs[k] if r["kind"] in (".py", ".ps1", ".sh")]
        summary[k]["referencing_freezes"] = [r["file"] for r in refs[k] if "freeze" in r["file"]]
    (OUT / "references.json").write_text(json.dumps(dict(date=str(date.today()), summary=summary, references=refs),
                                                    indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
