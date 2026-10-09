"""
move_sironia_v11.py -- shift Sironia west until it clears Lishan/Palantine by >= 100 miles.

Author ruling 2026-09-14: "move sironia west until it has a minimum 100 mile separation from
L/P at the nearest point."

Background: the v11 build reported a collision of ~128,000 sq mi between L/P's revised northern
fjord network (which now reaches ~+60N) and Sironia's southernmost piece, which the Koppen
anchor places at +51.4N across the 0E seam. Session 2 had moved Sironia NW by 10.3 deg to clear
exactly this; that move was undone in v11 because it put Sironia ~10-14 deg north of its
anchored position. This script makes the minimum WESTWARD move that satisfies the author's
100-mile rule, leaving latitude alone.

Distance is true great-circle on the sphere (R = 6530 mi), computed between COASTLINE cells of
each landmass via a KD-tree on 3-D unit vectors. A flat lat/lon metric would understate
separation badly at 60N, where a degree of longitude is half a degree of latitude.

Sironia is shifted RIGIDLY -- all three drawn pieces move together, preserving their internal
geometry and the arctic sea between them.
"""
import json, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

R_MI = 6530.0
TARGET_MI = 100.0
ART = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"
REG = json.load(open("v11_registration.json"))
LAT, LON = latlon_grids()


def unit_vectors(mask):
    """Coastline cells of `mask` as 3-D unit vectors."""
    edge = mask & ~ndimage.binary_erosion(mask, np.ones((3, 3)))
    r, c = np.where(edge)
    la = np.radians(lat_of_row(r)); lo = np.radians(lon_of_col(c))
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)


def min_gc_miles(tree, pts):
    d, _ = tree.query(pts, k=1)                 # chord length on the unit sphere
    chord = float(d.min())
    return 2.0 * R_MI * np.arcsin(np.clip(chord / 2.0, 0, 1))


# ---- rebuild the two layers separately so they can be moved independently ----------------
def warp_rect(key):
    r = REG[key]; a = art_land_mask(ART + r["file"])
    v, i = rect_sample(a, LAT, LON, r["lat_top"], r["lon_left"], r["deg_per_px"]); return v & i


def warp_polar(key):
    r = REG[key]; a = art_land_mask(ART + r["file"])
    v, i = polar_sample(a, LAT, LON, r["cx"], r["cy"], r["k"], r["A"], r["sign"]); return v & i


def keep(mask, pred):
    lab, n = ndimage.label(mask, np.ones((3, 3)))
    out = np.zeros_like(mask)
    for sl, b in zip(ndimage.find_objects(lab), range(1, n + 1)):
        if sl is None: continue
        m = lab[sl] == b
        if pred(float(lat_of_row(sl[0].stop - 1)), float(lat_of_row(sl[0].start)),
                float(lon_of_col(sl[1].start)), float(lon_of_col(sl[1].stop - 1)), int(m.sum())):
            out[sl][m] = True
    return out


lp = keep(warp_rect("lishan_palantine"), lambda a, b, c, d, n: b > -5.0)
pn = keep(warp_polar("_polar_north") & (LAT > 40.0), lambda a, b, c, d, n: b > 60.0)

# Sironia = the northern-polar components sitting in the 320E..30E sector (it straddles 0E).
def in_sironia_sector(la0, la1, lo0, lo1, n):
    mid = (lo0 + lo1) / 2.0 if lo1 >= lo0 else ((lo0 + lo1 + 360) / 2.0) % 360
    return (mid >= 315.0) or (mid <= 35.0)

sironia = keep(pn, lambda a, b, c, d, n: in_sironia_sector(a, b, c, d, n) and b > 60.0)
others = pn & ~sironia
lab_s, n_s = ndimage.label(sironia, np.ones((3, 3)))
print("Sironia: %d cells in %d pieces" % (sironia.sum(), n_s))
for b in range(1, n_s + 1):
    e = extents(sironia, lab_s, b)
    print("   piece %d: %7d cells  lat %.1f..%.1f  lon %.1f..%.1f"
          % (b, int((lab_s == b).sum()), e[0], e[1], e[2], e[3]))

tree_lp = cKDTree(unit_vectors(lp))
d0 = min_gc_miles(tree_lp, unit_vectors(sironia))
print("\nbefore move: min separation Sironia <-> L/P = %.1f mi  (overlap cells %d)"
      % (d0, int((lp & sironia).sum())))

# ---- search the minimum westward shift ---------------------------------------------------
print("\nsearching minimum westward shift (1 cell = %.3f deg lon = %.1f mi at 60N):"
      % (DEG_PER_COL, DEG_PER_COL * MI_PER_DEG * np.cos(np.radians(60))))
best = None
for shift in range(0, 400):
    moved = np.roll(sironia, -shift, axis=1)          # -ve column roll = westward
    if (moved & lp).any():
        continue
    d = min_gc_miles(tree_lp, unit_vectors(moved))
    if shift % 10 == 0 or d >= TARGET_MI:
        print("   shift %3d cells (%5.2f deg) -> %6.1f mi" % (shift, shift * DEG_PER_COL, d))
    if d >= TARGET_MI:
        best = (shift, d, moved)
        break

if best is None:
    raise SystemExit("no shift within 400 cells achieved the target")

shift, dist, moved = best
print("\nADOPTED: shift %d cells west = %.2f deg longitude = %.0f mi at 60N"
      % (shift, shift * DEG_PER_COL, shift * DEG_PER_COL * MI_PER_DEG * np.cos(np.radians(60))))
print("         resulting minimum separation from L/P: %.1f mi (target %.0f)" % (dist, TARGET_MI))

lab_m, n_m = ndimage.label(moved, np.ones((3, 3)))
print("\nSironia after the move:")
for b in range(1, n_m + 1):
    e = extents(moved, lab_m, b)
    print("   piece %d: %7d cells  lat %.1f..%.1f  lon %.1f..%.1f"
          % (b, int((lab_m == b).sum()), e[0], e[1], e[2], e[3]))

# check it has not been pushed into anything else
land = np.load("g9_land_v11.npy")
rest = land & ~sironia & ~lp
print("\nclearance to every OTHER landmass: %.1f mi (overlap %d cells)"
      % (min_gc_miles(cKDTree(unit_vectors(rest)), unit_vectors(moved)), int((moved & rest).sum())))

np.save("sironia_moved_v11a.npy", moved)
np.save("sironia_orig_v11.npy", sironia)
json.dump(dict(shift_cells=int(shift), shift_deg=round(shift * DEG_PER_COL, 4),
               separation_mi=round(float(dist), 1), before_mi=round(float(d0), 1),
               target_mi=TARGET_MI, pieces=int(n_m), cells=int(moved.sum())),
          open("sironia_move_v11a.json", "w"), indent=2)
print("\nwrote sironia_moved_v11a.npy, sironia_move_v11a.json")
