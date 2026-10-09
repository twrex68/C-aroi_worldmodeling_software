#!/usr/bin/env python3
"""
archive_scratchpad_v2.py -- v1 + the manifest covers the SUBFOLDERS (blocks/, scratch_*/) and the copy is optional.
v1 only listed the top-level files; the 51 subfolder entries the manifest carries were added by hand during S12, so
new scratch tools in scratch_2026-09-26/ were left out (S12 handoff, 2026-09-26). v2 walks every file under this
folder (keyed by its relative posix path, __pycache__ skipped), keeps each entry's summary and role, and copies the
top-level files of <scratchpad dir> only when one is given (never overwriting, as v1).

    python archive_scratchpad_v2.py [<scratchpad dir>]
"""
import sys
from datetime import datetime
from pathlib import Path

import archive_scratchpad_v1 as V1

HERE = Path(__file__).resolve().parent


def main():
    if len(sys.argv) > 1:
        src = Path(sys.argv[1])
        copied, same, refused = [], [], []
        for p in sorted(src.iterdir()):
            if not p.is_file():
                continue
            d = HERE / p.name
            if d.exists():
                (same if V1.sha(d) == V1.sha(p) else refused).append(p.name)
                continue
            V1.shutil.copy2(p, d)
            assert V1.sha(d) == V1.sha(p)
            copied.append(p.name)
        print(f"copied {len(copied)}, already identical {len(same)}, REFUSED (same name, different bytes) {len(refused)}")
        for r in refused:
            print("  REFUSED", r)
    mp = HERE / "PATCHER_MANIFEST.json"
    man = V1.json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else dict(files={})
    new, changed = [], []
    for f in sorted(HERE.rglob("*")):
        if not f.is_file() or f.name == "PATCHER_MANIFEST.json" or "__pycache__" in f.parts:
            continue
        key = f.relative_to(HERE).as_posix()
        e = man["files"].get(key, {})
        h = V1.sha(f)
        if not e:
            new.append(key)
        elif e.get("sha256") != h:
            changed.append(key)
        e.update(sha256=h, bytes=f.stat().st_size,
                 mtime=datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds"),
                 summary=e.get("summary") or V1.first_line(f), role=e.get("role") or V1.role(f.name))
        man["files"][key] = e
    gone = [k for k in man["files"] if not (HERE / k).exists()]
    man["updated"] = datetime.now().isoformat(timespec="seconds")
    man["authority"] = "R73-1; author 2026-09-23 'Preserve every generation, its exact source and its reasoning'"
    mp.write_text(V1.json.dumps(man, indent=1), encoding="utf-8")
    print(f"manifest: {len(man['files'])} files; new {len(new)}; hash changed {len(changed)}; listed but missing {len(gone)}")
    for k in new:
        print("  new", k)
    for k in changed:
        print("  CHANGED", k)
    for k in gone:
        print("  MISSING", k)


if __name__ == "__main__":
    main()
