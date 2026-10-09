r"""make_mountain_interiors_v5.py (the integrator, 2026-10-02) -- builds l3_mountain_interiors_v5.py from builder_I4's v4.

v5 = v4 + ONE default-off flag, --lake-r12-orig (audit F109). With --lake-r12-delta it re-applies R12 the way the
ORIGINAL lake levels were set (l3_heights_v12_v1.py: ring = 12-px 8-connected dilation of the body, excluding water
and channels; level = min(ring mean - 35, ring min - 2), "a lake never stands above its own shoreline"):
  new surface = min(old surface + (ring mean after - ring mean before), ring min after - 2 m), never lowered.
v4's 40 km ring reached raised interior far from plain lakes (ET lake 2, Maris lake 5): the lake rose 233-345 m and v4's
containment then raised the WHOLE 1-cell shore ring to hold it -- a perched lake on a pedestal, which R12 never did.
Under v5 the cap keeps every lake below its own shore, so containment raises nothing. Without the flag v5 == v4.

Usage: python make_mountain_interiors_v5.py [--check]
"""
import hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "l3_mountain_interiors_v4.py"
OUT = HERE / "l3_mountain_interiors_v5.py"
SRC_SHA = "210fa6bace48a23712ad41c7ee4b1367199ff624c1393e10cd66863ac1fb6263"

REPL = [
    ('r"""l3_mountain_interiors_v4.py (Builder I4, 2026-10-02) -- v3 + the integrator\'s second fix round (R123-4).',
     'r"""l3_mountain_interiors_v5.py (the integrator, 2026-10-02) -- v4 + --lake-r12-orig (audit F109): with\n'
     '--lake-r12-delta, R12 is re-applied as the original lake levels were set (12-px ring; never above the shore):\n'
     'new surface = min(old + ring-mean rise, ring min after - 2 m). Off => v4 bit-exact.\n\n'
     'l3_mountain_interiors_v4.py (Builder I4, 2026-10-02) -- v3 + the integrator\'s second fix round (R123-4).'),
    ('VERSION = "l3_mountain_interiors_v4"', 'VERSION = "l3_mountain_interiors_v5"'),
    ('''        if lake_r12_delta:
            new_surf = surf + shore_rise
''',
     '''        r12o_rec = None
        if lake_r12_delta and getattr(args, "lake_r12_orig", False):
            # [v5] --lake-r12-orig: the ORIGINAL R12 ring (l3_heights_v12_v1: 12-px 8-connected, no water/channels)
            ring12 = (ndimage.binary_dilation(lml, structure=np.ones((3, 3), bool), iterations=12) & ~lml & landl
                      & ~np.isin(cls[ya:yb, xa:xb], WATER_CLS))
            if ring12.any():
                old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring12]))
                new_mean = float(np.mean(Z[ya:yb, xa:xb][ring12]))
                shore_rise = new_mean - old_shore_mean
                ring_min_after = float(np.min(Z[ya:yb, xa:xb][ring12]))
                r12o_rec = dict(ring_px=12, ring_mean_before_m=round(old_shore_mean, 1),
                                ring_mean_after_m=round(new_mean, 1), ring_min_after_m=round(ring_min_after, 1))
        if lake_r12_delta:
            new_surf = surf + shore_rise
            if r12o_rec is not None:
                # [v5] R12's joint constraint: a lake never stands above its own shoreline (ring min - 2 m)
                r12o_rec["capped_by_shore"] = bool(new_surf > r12o_rec["ring_min_after_m"] - 2.0)
                new_surf = min(new_surf, ring_min_after - 2.0)
'''),
    ('''        rec["shore_rise_m"] = round(shore_rise, 1)
''',
     '''        rec["shore_rise_m"] = round(shore_rise, 1)
        if r12o_rec is not None:
            rec["r12_orig"] = r12o_rec
'''),
    ('''    ap.add_argument("--lake-r12-delta", action="store_true",''',
     '''    ap.add_argument("--lake-r12-orig", action="store_true",
                    help="[v5] with --lake-r12-delta: the ORIGINAL R12 ring (12-px 8-connected, no water/channels) and "
                         "its joint constraint: surface = min(old + ring-mean rise, ring min - 2 m); never lowered "
                         "(default off = v4)")
    ap.add_argument("--lake-r12-delta", action="store_true",'''),
]

def main():
    raw = SRC.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for old, new in REPL:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"ANCHOR matched {n} times: {old[:70]!r}")
        t = t.replace(old, new, 1)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    if "--check" in sys.argv:
        cur = OUT.read_bytes() if OUT.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT} exists")
    OUT.write_bytes(out)
    print("src", sha, "out", osha)

if __name__ == "__main__":
    main()
