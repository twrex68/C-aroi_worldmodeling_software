"""Create a source-first coverage skeleton for the root and ChatGPT ruling files.

The index contains source anchors and no inferred clauses. Human reviewed claims are
in SOURCE_FIRST_BATCH.json. Recreate the skeleton without access to the registry.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[3]
REVIEW = Path(__file__).resolve().parents[1]


def index(path, raw=None):
    raw = path.read_bytes() if raw is None else raw
    lines = raw.decode("utf-8-sig").splitlines()
    headings = []
    fenced = None
    for line_no, line in enumerate(lines, 1):
        fence = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if fence:
            marker = fence.group(1)
            if fenced is None:
                fenced = marker
            elif marker[0] == fenced[0] and len(marker) >= len(fenced):
                fenced = None
            continue
        match = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line)
        if match and fenced is None:
            headings.append(dict(start=line_no, level=len(match.group(1)), heading=match.group(2)))
    if not headings or headings[0]["start"] != 1:
        headings.insert(0, dict(start=1, level=0, heading=None))
    for i, heading in enumerate(headings):
        heading["end"] = headings[i+1]["start"] - 1 if i+1 < len(headings) else len(lines)
        heading.update(review="unreviewed", clauses=None, registry_mapping=None)
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest(),
                line_count=len(lines), sections=headings)


def files():
    return sorted(set(ROOT.glob("AUTHOR_RULINGS_*.md")) | set((ROOT / "ChatGPT").glob("AUTHOR_RULINGS_*.md")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", help="Review one or more paths relative to the repository")
    parser.add_argument("--out", type=Path, help="New skeleton file, otherwise write JSON to stdout")
    args = parser.parse_args()
    sources = files()
    if args.source:
        paths = {(ROOT / name).resolve() for name in args.source}
        if not paths.issubset(sources):
            parser.error("Source is outside the primary ruling-file inventory")
        sources = sorted(paths)
    data = json.dumps(dict(files=[index(p) for p in sources]), ensure_ascii=False, indent=2) + "\n"
    if args.out:
        with args.out.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(data)
    else:
        sys.stdout.reconfigure(encoding="utf8")
        sys.stdout.write(data)
