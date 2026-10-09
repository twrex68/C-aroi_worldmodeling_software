"""
build_v11.py — rebuild the Cearoi land mask (v10 -> v11) from registered reference art.

Stage 2 of the v11 rebuild. Inputs: v11_registration.json (stage 1/1b) + the down-sampled
reference sheets. Output: g9_land_v11.npy, labels_v11.npz, build_v11_report.json.

CONSTRUCTION. v11 is built from scratch as the union of the warped sheets rather than by
patching v10. Rationale: every continent's own zoom is the precise authority for its
coastline and the Koppen render is the authority for position, so a clean rebuild is fully
traceable to those two sources, whereas patching would carry forward v10 decisions that
the 2026-09-14 audit could not justify (the Ulthwain over-expansion, the Sironia NW shift,
the Maris east shift, Altruëasia's truncated west arm).

Union, not tiling. The belt sheets and the polar sheets tile the globe exactly at +/-51.43
deg, but Lishan/Palantine's revised fjord network reaches ~+60N, i.e. above the belt limit,
and the north polar sheet draws open ocean there. A strict tile would therefore delete the
fjords. Each sheet is instead an authority for its own continents and contributes land by
union, with the exclusivity bands below preventing any continent being drawn twice from two
differently-registered sheets (which would fatten its coast).

Author rulings applied (2026-09-14):
  * Kal Ushar zoom enlarged 1.315x (size set relative to Altruëasia in the combined sheet)
  * strait islets dropped to water
  * south polar sheet warped as needed; north polar derived by matching to anchored positions
  * Riftlands stay land (a dry basin below sea level; elevation handled in L3, not here)
"""
import json, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

ART = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"
REG = json.load(open("v11_registration.json"))
LAT, LON = latlon_grids()
t0 = time.time()
report = {"stages": [], "rulings": ["kal_ushar_1.315x", "strait_islets_dropped",
                                    "poles_warped", "riftlands_land"]}

def lonband(lo, hi):
    lo, hi = lo % 360.0, hi % 360.0
    return (LON >= lo) & (LON <= hi) if lo <= hi else (LON >= lo) | (LON <= hi)

def warp_rect(key):
    r = REG[key]
    art = art_land_mask(ART + r["file"])
    v, ins = rect_sample(art, LAT, LON, r["lat_top"], r["lon_left"], r["deg_per_px"])
    return (v & ins), ins

def warp_polar(key):
    r = REG[key]
    art = art_land_mask(ART + r["file"])
    v, ins = polar_sample(art, LAT, LON, r["cx"], r["cy"], r["k"], r["A"], r["sign"])
    return (v & ins), ins

def keep_components(mask, predicate):
    """Keep only connected components for which predicate(lat_min, lat_max, lon_min, lon_max,
    ncells) is True. Seam-naive on purpose: no sheet in the front belt crosses 0/360."""
    lab, n = ndimage.label(mask, np.ones((3, 3)))
    out = np.zeros_like(mask)
    kept = 0
    for sl, b in zip(ndimage.find_objects(lab), range(1, n + 1)):
        if sl is None:
            continue
        m = (lab[sl] == b)
        nc = int(m.sum())
        la_max = float(lat_of_row(sl[0].start))
        la_min = float(lat_of_row(sl[0].stop - 1))
        lo_min = float(lon_of_col(sl[1].start))
        lo_max = float(lon_of_col(sl[1].stop - 1))
        if predicate(la_min, la_max, lo_min, lo_max, nc):
            out[sl][m] = True
            kept += 1
    return out, kept, n

land = np.zeros((NROW, NCOL), bool)

def add(name, m, note=""):
    global land
    before = int(land.sum())
    land |= m
    added = int(land.sum()) - before
    report["stages"].append(dict(stage=name, cells_in_layer=int(m.sum()),
                                 cells_added=added, running_total=int(land.sum()), note=note))
    print("  %-22s layer %8d   added %8d   total %9d   %s"
          % (name, int(m.sum()), added, int(land.sum()), note))

print("building v11 ...")

# ---- 1. back-side belt sheet: Karas Guran, Kethara, small blobs (Ela Tarem excluded) -----
m, _ = warp_rect("back_side")
etband = lonband(318.9, 362.7) & (LAT <= 28.2) & (LAT >= -40.6)   # Ela Tarem zoom owns this
m &= ~etband
add("back_side", m, "Karas Guran, Kethara, back-half islands; Ela Tarem band excluded")

# ---- 2. Ela Tarem zoom (exclusive in its band) ------------------------------------------
m, _ = warp_rect("ela_tarem")
add("ela_tarem", m & etband, "precise zoom, exclusive band 318.9-362.7E")

# ---- 3. Lishan / Palantine: component containing the isthmus, + northern islands ---------
m, _ = warp_rect("lishan_palantine")
m, kept, tot = keep_components(m, lambda la0, la1, lo0, lo1, nc: la1 > -5.0)
add("lishan_palantine", m, "components reaching north of -5N (%d of %d kept)" % (kept, tot))

# ---- 4. Ulthwain / Arisca + southern island chain ---------------------------------------
m, _ = warp_rect("ulthwain_arisca")
m, kept, tot = keep_components(m, lambda la0, la1, lo0, lo1, nc: la1 <= -5.0)
add("ulthwain_arisca", m, "components wholly south of -5N (%d of %d kept)" % (kept, tot))

# ---- 5. Altruesia (incl. the western arm that v10 truncated) ----------------------------
m, _ = warp_rect("alturasia")
add("alturasia", m, "full sheet; west arm restored (former blob 378 merged)")

# ---- 6. Kal Ushar, enlarged 1.315x per author ruling ------------------------------------
m, _ = warp_rect("kal_ushar")
m, kept, tot = keep_components(
    m, lambda la0, la1, lo0, lo1, nc: (la0 > 5.0 and la1 < 52.0 and lo0 > 100.0 and lo1 < 162.0))
add("kal_ushar", m, "components inside 5-52N/100-162E (%d of %d kept)" % (kept, tot))

# ---- 7. polar caps ----------------------------------------------------------------------
# Component-filtered rather than latitude-clipped. A hard lat cut put a straight artificial
# edge across Maris and Kal Torith, whose drawn southern coasts reach ~47N -- below the
# belt limit, and no belt sheet covers them there (the back sheet does not show Kal Torith).
# Filtering by component instead lets each landmass keep its whole drawn coastline while
# still excluding anything the sheet's far corners pick up.
m, _ = warp_polar("_polar_north")
m, kept, tot = keep_components(m & (LAT > 40.0), lambda la0, la1, lo0, lo1, nc: la1 > 60.0)
add("polar_north", m, "Sironia (3 pieces), Maris, Kal Torith (%d of %d components)" % (kept, tot))
m, _ = warp_polar("_polar_south")
m, kept, tot = keep_components(m & (LAT < -40.0), lambda la0, la1, lo0, lo1, nc: la0 < -70.0)
add("polar_south", m, "Polnaria (%d of %d components); island chain left to its own sheet" % (kept, tot))

# ---- 8. strait islets -> water (author ruling) ------------------------------------------
corridor = (LAT > -22.0) & (LAT < -5.0) & lonband(25.0, 50.0)
CELL_MI = DEG_PER_ROW * MI_PER_DEG
max_cells = int(round((40.0 / CELL_MI) ** 2))     # islets up to ~40 mi across
land2, ndrop, cells = drop_subcell_islands(land, corridor, max_cells)
print("  strait corridor: dropped %d islets (%d cells, < %d cells ~ %.0f mi across)"
      % (ndrop, cells, max_cells, 40.0))
report["stages"].append(dict(stage="drop_strait_islets", islets=ndrop, cells_removed=cells,
                             threshold_cells=max_cells, note="author ruling: drop to water"))
land = land2

# ---- 9. label, summarise ----------------------------------------------------------------
land = ndimage.binary_opening(land, np.ones((2, 2)))
lab, n = ndimage.label(land, np.ones((3, 3)))
sizes = ndimage.sum(land, lab, np.arange(1, n + 1))
order = np.argsort(-sizes)
print("\nv11: %d land cells, land fraction %.4f, %d components"
      % (land.sum(), land.mean(), n))
print("%6s %10s  %8s %8s %8s %8s" % ("id", "cells", "lat_min", "lat_max", "lon_min", "lon_max"))
comps = []
for i in order[:18]:
    b = int(i) + 1
    e = extents(land, lab, b)
    comps.append(dict(id=b, cells=int(sizes[i]), lat_min=round(e[0], 1), lat_max=round(e[1], 1),
                      lon_min=round(e[2], 1), lon_max=round(e[3], 1)))
    print("%6d %10d  %8.1f %8.1f %8.1f %8.1f" % (b, sizes[i], e[0], e[1], e[2], e[3]))
report["components"] = comps
report["summary"] = summarise(land, "g9_land_v11")

# ---- 10. collision audit: report, never silently resolve --------------------------------
# Author's standing rule: a revised zoom coastline is accepted as canon, and if it collides
# with a neighbour the collision is REPORTED for the author to adjust.
print("\ncollision audit")
collisions = []
pairs = [("lishan_palantine", "polar_north", 45, 75, 340, 40),
         ("lishan_palantine", "polar_north", 45, 75, 60, 100),
         ("alturasia", "kal_ushar", 0, 25, 100, 162),
         ("ulthwain_arisca", "polar_south", -70, -50, 0, 90)]
layers = {}
for k in ("lishan_palantine", "alturasia", "kal_ushar", "ulthwain_arisca"):
    layers[k] = warp_rect(k)[0]
for k in ("_polar_north", "_polar_south"):
    layers[k.lstrip("_")] = warp_polar(k)[0]
seen = set()
for a, b, la0, la1, lo0, lo1 in pairs:
    key = (a, b)
    box = (LAT >= la0) & (LAT <= la1) & lonband(lo0, lo1)
    ov = layers[a] & layers[b] & box
    ncell = int(ov.sum())
    if ncell:
        rs, cs = np.where(ov)
        rec = dict(sheet_a=a, sheet_b=b, overlap_cells=ncell,
                   area_sq_mi=int(ncell * (DEG_PER_ROW * MI_PER_DEG) ** 2),
                   lat=[round(float(lat_of_row(rs.max())), 1), round(float(lat_of_row(rs.min())), 1)],
                   lon=[round(float(lon_of_col(cs.min())), 1), round(float(lon_of_col(cs.max())), 1)])
        collisions.append(rec)
        print("  COLLISION %s x %s : %d cells (~%d sq mi) at lat %.1f..%.1f lon %.1f..%.1f"
              % (a, b, ncell, rec["area_sq_mi"], rec["lat"][0], rec["lat"][1],
                 rec["lon"][0], rec["lon"][1]))
if not collisions:
    print("  none")
report["collisions"] = collisions

report["elapsed_s"] = round(time.time() - t0, 1)

np.save("g9_land_v11.npy", land)
np.savez_compressed("labels_v11.npz", labels=lab.astype(np.int16))
json.dump(report, open("build_v11_report.json", "w"), indent=2)
print("\nwrote g9_land_v11.npy, labels_v11.npz, build_v11_report.json  (%.1fs)" % report["elapsed_s"])
