"""Patcher (S12, chain N on Ela Tarem, 2026-09-26): l3_drainage_integrity_v2 -> v3, CAPS BY TERRAIN.
On the full ET sheet, v2 left 0.44% of the land unresolved. Nearly all of it lay in deep INTERMONTANE basins of the
southern mountains: up to 26,800 km^2 and 700-1,200 m deep, behind ranges that the Stage D envelope rescale raised
across the valleys' old outlets. A 150 m cut cannot open them, and a 150 m fill cannot level them. The geomorphic
answer on illiriac terrain is a WATER GAP: a gorge through the range. R15-8's "sharp rises around hospitable valleys"
keeps the valleys and the ranges; a lake of 26,000 km^2 would be new water, which is the author's call.
 (1) A cell of a mountain class (range 4, lone 5, hill 6, margin 11) may be cut down to --mountain-max-cut below its
     original height (default 800 m). Other land keeps --max-cut (150 m). The caps travel in the per-cell floor, so
     the kernel is unchanged.
 (2) The trench-length limit is --max-breach-km (default now 80 km).
 (3) Gorges deeper than 150 m are listed as sites (location, depth, length) for the author's review.
Null path: --mountain-max-cut 150 --max-breach-km 50 reproduces v2."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_drainage_integrity_v2.py").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_drainage_integrity_v2.py --') == 1
p = p.replace('"""' + NL + 'l3_drainage_integrity_v2.py --',
              '"""' + NL + 'l3_drainage_integrity_v3.py -- v2 with caps by terrain: mountain barriers may be cut to --mountain-max-cut (800 m;' + NL
              + 'water gaps through ranges drain the deep intermontane basins), the trench limit 80 km, gorges > 150 m listed.' + NL + NL
              + 'l3_drainage_integrity_v2.py --', 1)
R = []
R.append(("MAX_BREACH_KM, CUT_LEN_MIN_M = 50.0, 2.0", "MAX_BREACH_KM, CUT_LEN_MIN_M = 80.0, 2.0" + NL + "MOUNTAIN_MAX_CUT_M, MOUNTAIN_CLS = 800.0, (4, 5, 6, 11)   # v3"))
R.append(('    ap.add_argument("--max-breach-km", type=float, default=MAX_BREACH_KM)' + NL,
          '    ap.add_argument("--max-breach-km", type=float, default=MAX_BREACH_KM)' + NL
          + '    ap.add_argument("--mountain-max-cut", type=float, default=MOUNTAIN_MAX_CUT_M, help="v3: cut cap on mountain-class cells (water gaps)")' + NL))
# the caps travel in the floor
R.append(("    floorabs = np.where(ring, np.maximum(floorabs, ring_floor), floorabs)" + NL,
          "    floorabs = np.where(ring, np.maximum(floorabs, ring_floor), floorabs)" + NL
          + "    # v3: the cut caps by terrain, carried in the floor (the kernel's own cap is lifted)" + NL
          + "    mtn_c = np.isin(cls, MOUNTAIN_CLS) & land" + NL
          + "    floorabs = np.maximum(floorabs, np.where(mtn_c, z0 - a.mountain_max_cut, z0 - a.max_cut))" + NL))
R.append(("                       EPS_PER_KM / 1000.0, float(a.max_cut), float(a.max_fill), float(a.max_breach_km) * 1000.0,",
          "                       EPS_PER_KM / 1000.0, 1e9, float(a.max_fill), float(a.max_breach_km) * 1000.0,"))
R.append(("               cut_cap_respected=bool(float(cut.max()) <= float(a.max_cut) + 1e-6),",
          "               cut_cap_respected=bool(float(cut[~mtn_c].max() if (~mtn_c).any() else 0.0) <= float(a.max_cut) + 1e-6 and float(cut[mtn_c].max() if mtn_c.any() else 0.0) <= float(a.mountain_max_cut) + 1e-6),"
          + NL + "               gorges_gt_150m=sites(np.where(cut > 150.0, cut, 0.0), 150.0, top=40), mountain_max_cut_m=a.mountain_max_cut,"))
for o, n in R:
    assert p.count(o) == 1, o[:90]
    p = p.replace(o, n)
out = S / "l3_drainage_integrity_v3.py"
assert not out.exists(), "REFUSED: v3 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
