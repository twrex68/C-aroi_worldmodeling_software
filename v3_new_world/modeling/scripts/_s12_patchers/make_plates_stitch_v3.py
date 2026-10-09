"""make_plates_stitch_v3.py -- patcher (Agent N2, 2026-10-01): plates_stitch_v2.py -> v3.

    python make_plates_stitch_v3.py [--check] [--src <scripts dir>] [--out <dir>]

v3 = v2 plus --site name=lat,lon[,px] (repeatable): extra master windows (default 512 px, drawn x2 like the clip-coast
windows), named master_site_<name>.png -- the delta stitch passes the two R116-4 fjord mouths.
NULL PATH (no --site): every plate byte-identical to v2's and plates.json equal. Anchors asserted; the source sha256 must
equal the installed v2's.
"""
import argparse
import hashlib
from pathlib import Path

SRC_NAME = "plates_stitch_v2.py"
SRC_SHA = "077a95ea21ad8c5f30183638a838e8147ffc25cd41a53fd4721621827d1d03cd"
OUT_NAME = "plates_stitch_v3.py"
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

PATCHES = [
    ('#!/usr/bin/env python3\n"""plates_stitch_v2.py -- review plates of the Stage I base stitch',
     '#!/usr/bin/env python3\n"""plates_stitch_v3.py -- v2 + --site name=lat,lon[,px] (extra master windows, e.g. the R116-4 fjord mouths);\n'
     'null path (no --site) == v2 byte-identical (Agent N2, 2026-10-01).\n\n'
     'plates_stitch_v2.py -- review plates of the Stage I base stitch'),
    ('    ap.add_argument("--clip-coast", action="append", default=[])\n',
     '    ap.add_argument("--clip-coast", action="append", default=[])\n'
     '    ap.add_argument("--site", action="append", default=[], help="extra master window name=lat,lon[,px] (default 512 px)")\n'),
    ('    sites = dict(SITES)\n',
     '    sites = dict(SITES)\n'
     '    extra_n = {}\n'
     '    for spec in a.site:\n'
     '        nm_, v_ = spec.split("=", 1)\n'
     '        parts_ = [float(x) for x in v_.split(",")]\n'
     '        sites[f"site_{nm_}"] = (parts_[0], parts_[1])\n'
     '        extra_n[f"site_{nm_}"] = int(parts_[2]) if len(parts_) > 2 else 512\n'),
    ('        n = 1536 if not name.startswith("clip_") else 512\n',
     '        n = extra_n.get(name, 1536 if not name.startswith("clip_") else 512)\n'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--src", default=str(SCRIPTS))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "producers"))
    a = ap.parse_args()
    src = Path(a.src) / SRC_NAME
    raw = src.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: {src} sha256 {sha} != the installed v2 {SRC_SHA}")
    s = raw.decode("utf-8")
    for i, (old, new) in enumerate(PATCHES):
        n = s.count(old)
        print(f"anchor {i}: {n} occurrence(s)")
        if n != 1:
            raise SystemExit(f"REFUSED: anchor {i} occurs {n} times (must be exactly once)")
        s = s.replace(old, new)
    if a.check:
        print("CHECK_OK (nothing written)")
        return
    out = Path(a.out) / OUT_NAME
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.write_bytes(s.encode("utf-8"))
    print(f"WROTE {out} sha256 {hashlib.sha256(s.encode('utf-8')).hexdigest()}")


if __name__ == "__main__":
    main()
