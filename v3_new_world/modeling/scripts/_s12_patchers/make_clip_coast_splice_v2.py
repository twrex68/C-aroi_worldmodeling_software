"""make_clip_coast_splice_v2.py -- patcher (Agent N2, 2026-10-01): l3_clip_coast_splice_v1.py -> v2.

    python make_clip_coast_splice_v2.py [--check] [--src <scripts dir>] [--out <dir>]

v2 = v1 plus:
  * the zone-label and heights file names come from the zones report (outputs.zones / outputs.heights), so the splice
    serves the R116-4 fjord mouths (l3_fjord_mouth_v1: <slug>_fjordmouth_zones.npy) as well as the clip coasts (the
    default names are v1's <slug>_clipcoast_islands.npy / _elev_clipcoast.npy);
  * the authority string from the report's splice_authority when present (v1's R114-6 text otherwise);
  * the window CHANGES OUTSIDE THE ZONE are measured (cells where the window's integrity output differs from the window's
    input heights outside the zone label: the changes the splice discards) and recorded per window; --strict-zone
    refuses when any exists (the mouth chain sets it; the null path does not).
NULL PATH: on a clip-coast report without --strict-zone, the five arrays are bit-identical to v1's and integrity.json
equals v1's except `producer` and the added per-window keys (`changes_outside_zone`, `max_abs_change_outside_zone_m`).
The anchors are asserted (each must occur exactly once); the source's sha256 must equal the installed v1's.
"""
import argparse
import hashlib
from pathlib import Path

SRC_NAME = "l3_clip_coast_splice_v1.py"
SRC_SHA = "470ecbd573dda29631f85223fce33dc20def10ab0499b343bfb0a3edb9d7222b"
OUT_NAME = "l3_clip_coast_splice_v2.py"
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

PATCHES = [
    ('#!/usr/bin/env python3\n"""l3_clip_coast_splice_v1.py -- the completed sheet',
     '#!/usr/bin/env python3\n"""l3_clip_coast_splice_v2.py -- v1 + the zone file named by the zones report (the R116-4 fjord mouths:\n'
     'l3_fjord_mouth_v1), the report\'s splice authority, and the window changes outside the zone measured (refused with\n'
     '--strict-zone). Null path (a clip-coast report, no --strict-zone): the arrays == v1 bit-exact (Agent N2, 2026-10-01).\n\n'
     'l3_clip_coast_splice_v1.py -- the completed sheet'),
    ('    ap.add_argument("--out", required=True)\n',
     '    ap.add_argument("--out", required=True)\n'
     '    ap.add_argument("--strict-zone", action="store_true", help="refuse when a window changed cells outside its zone")\n'),
    ('    labels = np.load(clip / f"{slug}_clipcoast_islands.npy")\n',
     '    outs = crep.get("outputs", {})\n'
     '    labels = np.load(clip / outs.get("zones", f"{slug}_clipcoast_islands.npy"))\n'),
    ('        isl = labels[sl] == w["label"]\n'
     '        for k in ARR:\n'
     '            wa = np.load(wdir / f"{slug}_{k}.npy")\n'
     '            arrs[k][sl] = np.where(isl, wa.astype(arrs[k].dtype), arrs[k][sl])\n',
     '        isl = labels[sl] == w["label"]\n'
     '        for k in ARR:\n'
     '            wa = np.load(wdir / f"{slug}_{k}.npy")\n'
     '            arrs[k][sl] = np.where(isl, wa.astype(arrs[k].dtype), arrs[k][sl])\n'
     '        # the changes the splice discards: the window output vs its input heights outside the zone (the taken cells\n'
     '        # are the sea either way)\n'
     '        win_in = np.load(clip / w["file"]).astype(np.float64)\n'
     '        win_out = np.load(wdir / f"{slug}_elev_integrity.npy").astype(np.float64)\n'
     '        outside = ~isl & (labels[sl] != 255)\n'
     '        dz_out = np.abs(win_out - win_in)[outside]\n'
     '        wgates[gid]["changes_outside_zone"] = int((dz_out > 0).sum())\n'
     '        wgates[gid]["max_abs_change_outside_zone_m"] = float(dz_out.max()) if dz_out.size else 0.0\n'),
    ('    gates = dict(outside_islands_bitexact=all(same.values()), windows_green=all(all(v[k] for k in ("locked_bitexact", "floors_respected", "cut_cap_respected")) for v in wgates.values()))\n',
     '    gates = dict(outside_islands_bitexact=all(same.values()), windows_green=all(all(v[k] for k in ("locked_bitexact", "floors_respected", "cut_cap_respected")) for v in wgates.values()))\n'
     '    if a.strict_zone:\n'
     '        gates["zone_complete"] = all(v["changes_outside_zone"] == 0 for v in wgates.values())\n'),
    ('               authority="R114-6 (the four clip coasts completed as R107-2 did); D29 (why windowed)",\n',
     '               authority=crep.get("splice_authority", "R114-6 (the four clip coasts completed as R107-2 did); D29 (why windowed)"),\n'),
    ('               heights=str(clip / f"{slug}_elev_clipcoast.npy"), gates=gates,',
     '               heights=str(clip / outs.get("heights", f"{slug}_elev_clipcoast.npy")), gates=gates,'),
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
        raise SystemExit(f"REFUSED: {src} sha256 {sha} != the installed v1 {SRC_SHA}")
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
