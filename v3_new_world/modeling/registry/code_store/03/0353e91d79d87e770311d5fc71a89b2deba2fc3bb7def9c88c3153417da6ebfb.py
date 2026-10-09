"""
build_v11a_lakes.py -- apply the Sironia move and classify Lishan/Palantine's freshwater system.

Author rulings 2026-09-14:
  * "move sironia west until it has a minimum 100 mile separation from L/P at the nearest point"
  * "all red circled bodies are FRESH WATER lakes. the yellow lines show directions of drainage.
     4 drains into 1 which is the carrand sea, a freshwater sea fed by glaciers in the surrounding
     mountain ranges and snow melt. the black line in the northern part shows where the carrand sea
     and the three large freshwater great lakes connected to it connects to the ocean over a series
     of falls, the south western side of the line is fresh water the north eastern is brackish going
     to sea."
  * orange / black / white CIRCLES are prior triangulation marks and are ignored. The black LINE is
    the falls. Lakes 2-6 have no canonical names yet.

This resolves audit s8.4. The Carrand is neither a trapped basin (as the older layer docs say) nor
a marine gulf (as a naive reading of the revised art suggests): it is a FRESHWATER SEA standing
above sea level, whose outlet to the ocean is a fall line. The mask therefore has to separate it
hydrologically from the ocean at the falls, or L4 will treat ~1.5 M sq mi of fresh water as ocean
and L8 will drain it the wrong way.

Marking positions, read by colour from the markings sheet and converted through the L/P
registration (see modeling/derivations/08):

    red circle, Carrand ("1")      centre 29.6N  45.6E   lat 21.8..37.6  lon 36.4..55.5
    red circle, northern cluster   centre 44.1N  43.2E   lat 39.4..48.8  lon 34.6..49.7
    red circle, lake 4             centre 32.8N  27.4E
    red circle, lake 5             centre 13.7N  47.6E
    red circle, lake 6             centre 35.9N  72.7E
    yellow, lake 4 -> Carrand      lat 32.6..36.1  lon 28.8..37.0
    yellow, cluster -> Carrand     lat 37.0..43.0  lon 46.1..51.9
    yellow, lake 5 outflow (south) lat  8.2..12.4  lon 46.7..47.2
    yellow, lake 6 outflow (south) lat 30.4..34.9  lon 74.9..76.4
    BLACK LINE, the falls          lat 41.5..44.3  lon 51.9..53.1
"""
import json, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

R_MI = 6530.0
LAT, LON = latlon_grids()

# spherical cell area per row, sq mi
_top = np.radians(lat_of_row(np.arange(NROW)) + DEG_PER_ROW / 2)
_bot = np.radians(lat_of_row(np.arange(NROW)) - DEG_PER_ROW / 2)
CELL_AREA = (R_MI ** 2) * np.radians(DEG_PER_COL) * (np.sin(_top) - np.sin(_bot))

def area_msqmi(mask):
    return float((mask.sum(1) * CELL_AREA).sum() / 1e6)

# ---------------------------------------------------------------- 1. Sironia move
land = np.load("g9_land_v11.npy")
sir0 = np.load("sironia_orig_v11.npy")
sir1 = np.load("sironia_moved_v11a.npy")
mv = json.load(open("sironia_move_v11a.json"))

# remove only the cells Sironia alone contributed; cells shared with L/P belong to L/P and stay
lp_layer = land & ~sir0
land_a = (land & ~sir0) | sir1
print("Sironia move: %d cells west %.2f deg -> separation %.1f mi (was %.1f, target 100)"
      % (mv["shift_cells"], mv["shift_deg"], mv["separation_mi"], mv["before_mi"]))
print("land: v11 %d -> v11a %d cells (%.2f -> %.2f M sq mi)"
      % (land.sum(), land_a.sum(), area_msqmi(land), area_msqmi(land_a)))

# ---------------------------------------------------------------- 2. water bodies
water = ~land_a
lab, n = ndimage.label(water, np.ones((3, 3)))
sz = ndimage.sum(water, lab, np.arange(1, n + 1))
ocean_id = int(np.argmax(sz)) + 1

def body_at(la, lo):
    return int(lab[int(row_of_lat(la)), int(col_of_lon(lo))])

# Each red circle is identified by its BOUNDING BOX, not its centroid: the annotation is a ring
# drawn around a lake, so its centroid frequently lands on the land inside or beside the ring.
# Within each box, take the water body occupying the most cells.
BOX = {"Carrand Sea (lake 1)":        (21.8, 37.6, 36.4, 55.5),
       "northern great lakes":        (39.4, 48.8, 34.6, 49.7),
       "lake 4":                      (30.2, 35.2, 24.4, 30.2),
       "lake 5":                      (11.7, 15.6, 44.8, 50.1),
       "lake 6":                      (33.6, 38.1, 70.8, 75.5)}

def body_in_box(labels, wmask, la0, la1, lo0, lo1):
    box = (LAT >= la0) & (LAT <= la1) & (LON >= lo0) & (LON <= lo1) & wmask
    vals = labels[box]
    if vals.size == 0:
        return None
    v, c = np.unique(vals, return_counts=True)
    return int(v[np.argmax(c)])

print("\nwater body in each red circle, BEFORE the falls cut:")
for name, bx in BOX.items():
    b = body_in_box(lab, water, *bx)
    tag = "no water" if b is None else ("OCEAN-CONNECTED" if b == ocean_id
                                        else "enclosed, %.3f M sq mi" % area_msqmi(lab == b))
    print("   %-28s -> %s" % (name, tag))

# ---------------------------------------------------------------- 3. the falls cut
# The black line runs lat 41.5..44.3 / lon 51.9..53.1. Everything hydrologically upstream
# (south-west) of it is fresh; north-east of it is brackish, then sea. Cut the water connection
# on that line so the freshwater system becomes its own body.
FALLS = dict(lat0=41.5, lat1=44.3, lon0=51.9, lon1=53.1)
falls_band = ((LAT >= FALLS["lat0"] - 0.4) & (LAT <= FALLS["lat1"] + 0.4) &
              (LON >= FALLS["lon0"] - 0.4) & (LON <= FALLS["lon1"] + 0.4))
cut = water & falls_band
print("\nfalls line lat %.1f..%.1f lon %.1f..%.1f : cutting %d water cells"
      % (FALLS["lat0"], FALLS["lat1"], FALLS["lon0"], FALLS["lon1"], int(cut.sum())))

water_cut = water & ~falls_band
lab2, n2 = ndimage.label(water_cut, np.ones((3, 3)))
sz2 = ndimage.sum(water_cut, lab2, np.arange(1, n2 + 1))
ocean2 = int(np.argmax(sz2)) + 1

print("\nafter the cut:")
fresh_ids, assigned = set(), {}
for name, bx in BOX.items():
    b = body_in_box(lab2, water_cut, *bx)
    assigned[name] = b
    if b is None:
        print("   %-28s -> no water found" % name)
    elif b == ocean2:
        print("   %-28s -> STILL OCEAN-CONNECTED (another outlet exists)" % name)
    else:
        fresh_ids.add(b)
        print("   %-28s -> freshwater body %d, %.3f M sq mi" % (name, b, area_msqmi(lab2 == b)))

if assigned.get("Carrand Sea (lake 1)") == assigned.get("northern great lakes"):
    print("   -> Carrand and the northern great lakes are ONE connected body, as canon describes")

# ---------------------------------------------------------------- 4. lake class raster
# 0 = land, 1 = ocean, 2 = freshwater (Carrand system + the named lakes), 3 = falls/brackius reach
cls = np.zeros((NROW, NCOL), np.uint8)
cls[~land_a] = 1
fresh = np.zeros_like(land_a)
for b in fresh_ids:
    fresh |= (lab2 == b)
cls[fresh] = 2
cls[cut] = 3
print("\nclass raster: land %d | ocean %d | freshwater %d (%.3f M sq mi) | falls reach %d"
      % ((cls == 0).sum(), (cls == 1).sum(), (cls == 2).sum(), area_msqmi(cls == 2), (cls == 3).sum()))
print("canon Carrand: 1.52 M sq mi")

np.save("g9_land_v11a.npy", land_a)
np.savez_compressed("g9_water_class_v11a.npz", cls=cls,
                    _meta=np.array(["v11a water classes: 0 land, 1 ocean, 2 freshwater "
                                    "(Carrand system + lakes 4/5/6), 3 falls reach (brackish). "
                                    "Falls line lat 41.5-44.3N lon 51.9-53.1E per author markings "
                                    "2026-09-14. Sironia shifted %d cells (%.2f deg) west for the "
                                    "100-mile L/P clearance." % (mv["shift_cells"], mv["shift_deg"])]))
lab_a, na = ndimage.label(land_a, np.ones((3, 3)))
np.savez_compressed("labels_v11a.npz", labels=lab_a.astype(np.int16))
print("\nv11a: %d land cells, %d components" % (land_a.sum(), na))
json.dump(dict(sironia=mv, falls=FALLS,
               freshwater_M_sq_mi=round(area_msqmi(cls == 2), 3),
               land_M_sq_mi=round(area_msqmi(land_a), 2),
               land_cells=int(land_a.sum()), components=int(na)),
          open("build_v11a_report.json", "w"), indent=2)
print("wrote g9_land_v11a.npy, g9_water_class_v11a.npz, labels_v11a.npz, build_v11a_report.json")
