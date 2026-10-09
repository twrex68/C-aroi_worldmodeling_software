#!/usr/bin/env python3
"""
archive_scratchpad_v1.py -- copy every session-scratchpad patcher / probe / record writer into this folder
(author, 2026-09-23: "Preserve every generation, its exact source and its reasoning"; R73-1).

Never overwrites: a same-named file must be byte-identical or the copy is REFUSED. Writes/extends
PATCHER_MANIFEST.json with sha256, size, source mtime, first docstring/comment line and a role for every file here.

    python archive_scratchpad_v1.py <scratchpad dir>
"""
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def first_line(p):
    try:
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip().strip('"').strip("#").strip()
            if s and not s.startswith("!") and not s.startswith("from ") and not s.startswith("import "):
                return s[:200]
    except Exception:
        pass
    return ""


def role(name):
    n = name.lower()
    if n.startswith(("make_", "fix_")):
        return "patcher (builds or edits a producer script by exact-match replacement)"
    if "record" in n or n.endswith("_log.py") or n.startswith(("append_", "r7", "r8", "p6_", "pass1_")):
        return "record writer (rulings / session record / manifest text)"
    if n.startswith(("adq",)):
        return "author-question card builder"
    if n.endswith(".log"):
        return "log"
    return "diagnostic / probe (read-only analysis)"


def main():
    src = Path(sys.argv[1])
    copied, same, refused = [], [], []
    for p in sorted(src.iterdir()):
        if not p.is_file():
            continue
        d = HERE / p.name
        if d.exists():
            (same if sha(d) == sha(p) else refused).append(p.name)
            continue
        shutil.copy2(p, d)
        assert sha(d) == sha(p)
        copied.append(p.name)
    mp = HERE / "PATCHER_MANIFEST.json"
    man = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else dict(files={})
    for f in sorted(HERE.iterdir()):
        if f.is_file() and f.name != "PATCHER_MANIFEST.json":
            e = man["files"].get(f.name, {})
            e.update(sha256=sha(f), bytes=f.stat().st_size,
                     mtime=datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds"),
                     summary=e.get("summary") or first_line(f), role=e.get("role") or role(f.name))
            man["files"][f.name] = e
    man["updated"] = datetime.now().isoformat(timespec="seconds")
    man["authority"] = "R73-1; author 2026-09-23 'Preserve every generation, its exact source and its reasoning'"
    mp.write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(f"copied {len(copied)}, already identical {len(same)}, REFUSED (same name, different bytes) {len(refused)}")
    for r in refused:
        print("  REFUSED", r)
    print(f"manifest: {len(man['files'])} files")


if __name__ == "__main__":
    main()
