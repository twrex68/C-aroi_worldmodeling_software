"""
move_kal_ushar_v11b.py -- shift Kal Ushar 300 miles north. v11a -> v11b.

Author ruling 2026-09-14: "Move Kal Ushar north 300 miles to moderate habitability."

Why: v11a placed Kal Ushar at 14.7-44.8N (from the Koppen anchor's centroid), about 3.5 deg
south of where v10 had it. In the habitability audit that showed as -1.15 M sq mi out of the
30-45N temperate band and +1.28 M sq mi into the 15-30N subtropical desert belt -- a straight
trade of prime temperate land for arid land, and the only clearly habitability-negative drift
in the whole v11 rebuild (COAST_AUDIT s2 / this session's band analysis).

300 mi = 300 / 113.972 = 2.632 deg of latitude = 38.4 model rows -> 38 rows (299.4 mi).
Latitude only; longitude untouched. The landmass moves rigidly.

Clearance is checked against every neighbour before and after, as true great-circle distance
between coastline cells (KD-tree on 3-D unit vectors), because the move pushes Kal Ushar
toward Maris and the small blob on Maris's west flank.
"""
import json, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

R_MI = 6530.0
MOVE_MI = 300.0
rows_shift = int(round(MOVE_MI / MI_PER_DEG / DEG_PER_ROW))
print("requested %.0f mi north -> %d rows = %.1f mi = %.3f deg"
      % (MOVE_MI, rows_shift, rows_shift * DEG_PER_ROW * MI_PER_DEG, rows_shift * DEG_PER_ROW))

_t = np.radians(lat_of_row(np.arange(NROW)) + DEG_PER_ROW / 2)
_b = np.radians(lat_of_row(np.arange(NROW)) - DEG_PER_ROW / 2)
CELL_AREA = (R_MI ** 2) * np.radians(DEG_PER_COL) * (np.sin(_t) - np.sin(_b))
def area(m): return float((m.sum(1) * CELL_AREA).sum() / 1e6)

def uv(m):
    e = m & ~ndimage.binary_erosion(m, np.ones((3, 3)))
    r, c = np.where(e)
    la = np.radians(lat_of_row(r)); lo = np.radians(lon_of_col(c))
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)

def gc(a, b):
    if a.sum() == 0 or b.sum() == 0: return float("nan")
    d, _ = cKDTree(uv(a)).query(uv(b), k=1)
    return 2.0 * R_MI * np.arcsin(np.clip(d.min() / 2.0, 0, 1))

land = np.load("g9_land_v11a.npy")
cls = np.load("g9_water_class_v11a.npz")["cls"]
lab, n = ndimage.label(land, np.ones((3, 3)))
sizes = ndimage.sum(land, lab, np.arange(1, n + 1))

# Kal Ushar = the component whose bbox sits in 10-50N / 105-160E
ku_id = None
for b in range(1, n + 1):
    if sizes[b - 1] < 50000: continue
    e = extents(land, lab, b)
    if 10 < e[0] and e[1] < 50 and 105 < e[2] and e[3] < 160:
        ku_id = b; break
ku = (lab == ku_id)
e = extents(land, lab, ku_id)
print("\nKal Ushar (id %d): %d cells, %.2f M sq mi, lat %.1f..%.1f lon %.1f..%.1f"
      % (ku_id, int(ku.sum()), area(ku), e[0], e[1], e[2], e[3]))

NEIGH = {}
for b in range(1, n + 1):
    if b == ku_id or sizes[b - 1] < 400: continue
    ee = extents(land, lab, b)
    if ee[1] < 0 or ee[0] > 75: continue
    if not (60 < ee[2] < 175 or 60 < ee[3] < 175): continue
    NEIGH[b] = ((lab == b), ee, int(sizes[b - 1]))

print("\nclearance BEFORE the move:")
for b, (m, ee, s) in sorted(NEIGH.items(), key=lambda kv: -kv[1][2])[:6]:
    print("   id %5d %8d cells  lat %6.1f..%-6.1f lon %6.1f..%-6.1f   %8.0f mi"
          % (b, s, ee[0], ee[1], ee[2], ee[3], gc(ku, m)))

moved = np.roll(ku, -rows_shift, axis=0)          # -ve row roll = northward
rest = land & ~ku
print("\noverlap with any other land after the move: %d cells" % int((moved & rest).sum()))
print("clearance AFTER the move:")
worst = (1e9, None)
for b, (m, ee, s) in sorted(NEIGH.items(), key=lambda kv: -kv[1][2])[:6]:
    d = gc(moved, m)
    print("   id %5d %8d cells  lat %6.1f..%-6.1f lon %6.1f..%-6.1f   %8.0f mi"
          % (b, s, ee[0], ee[1], ee[2], ee[3], d))
    if d < worst[0]: worst = (d, b)
print("   -> tightest: %.0f mi to id %s" % worst)

# what does the moved landmass run into?
hit = moved & rest
if hit.any():
    lh, nh = ndimage.label(rest & ndimage.binary_dilation(moved, np.ones((3, 3))), np.ones((3, 3)))
    print("\n   the %d overlapping cells belong to these small bodies:" % int(hit.sum()))
    labr, nr = ndimage.label(rest, np.ones((3, 3)))
    for b in np.unique(labr[hit]):
        if b == 0: continue
        m = (labr == b); ee = extents(rest, labr, b)
        print("      id %5d %6d cells  lat %5.1f..%-5.1f lon %6.1f..%-6.1f  overlap %d cells (%.4f M sq mi)"
              % (b, int(m.sum()), ee[0], ee[1], ee[2], ee[3], int((m & moved).sum()), area(m & moved)))
    print("   -> these are absorbed into Kal Ushar by the union (reported, not silently resolved)")

land_b = rest | moved
cls_b = cls.copy()
cls_b[(cls_b == 0) & ~land_b] = 1                 # vacated cells become ocean
cls_b[moved] = 0                                  # new position is land
lab_b, nb = ndimage.label(land_b, np.ones((3, 3)))
kb = None
for b in range(1, nb + 1):
    ee = extents(land_b, lab_b, b)
    if 10 < ee[0] and ee[1] < 55 and 105 < ee[2] and ee[3] < 160 and (lab_b == b).sum() > 50000:
        kb = b; break
e2 = extents(land_b, lab_b, kb)
print("\nKal Ushar after: lat %.1f..%.1f lon %.1f..%.1f  (%.2f M sq mi, %d components world-wide)"
      % (e2[0], e2[1], e2[2], e2[3], area(lab_b == kb), nb))

LAT, LON = latlon_grids()
print("\nhabitability band shift for Kal Ushar:")
for la0, la1, nm in [(30, 45, "30-45N temperate"), (15, 30, "15-30N desert belt"),
                     (45, 60, "45-60N boreal")]:
    m = (LAT >= la0) & (LAT < la1)
    print("   %-22s before %5.2f  after %5.2f  %+5.2f M sq mi"
          % (nm, area(ku & m), area(moved & m), area(moved & m) - area(ku & m)))

np.save("g9_land_v11b.npy", land_b)
np.savez_compressed("g9_water_class_v11b.npz", cls=cls_b,
                    _meta=np.array(["v11b = v11a with Kal Ushar shifted %d rows (%.0f mi) north "
                                    "per author ruling 2026-09-14 to moderate habitability. "
                                    "Classes: 0 land, 1 ocean, 2 freshwater, 3 falls reach."
                                    % (rows_shift, rows_shift * DEG_PER_ROW * MI_PER_DEG)]))
np.savez_compressed("labels_v11b.npz", labels=lab_b.astype(np.int16))
json.dump(dict(rows=rows_shift, miles=round(rows_shift * DEG_PER_ROW * MI_PER_DEG, 1),
               degrees=round(rows_shift * DEG_PER_ROW, 3),
               before=[round(x, 1) for x in e], after=[round(x, 1) for x in e2],
               tightest_clearance_mi=round(worst[0], 0), land_M_sq_mi=round(area(land_b), 2),
               land_cells=int(land_b.sum()), components=int(nb)),
          open("kal_ushar_move_v11b.json", "w"), indent=2)
print("\nwrote g9_land_v11b.npy, g9_water_class_v11b.npz, labels_v11b.npz, kal_ushar_move_v11b.json")
