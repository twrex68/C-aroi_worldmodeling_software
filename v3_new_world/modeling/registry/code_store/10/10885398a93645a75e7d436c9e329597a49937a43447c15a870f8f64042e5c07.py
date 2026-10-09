"""
l3_bathymetry_v13.py -- L3 ocean floor for the v11b mask.

Author brief 2026-09-14:
  * shelves aim to CREATE REEF AREA -- gradual Earth-like drop-off, wider in the tropics
  * the Libera Sea (west of the isthmus, between L/P and Ulthwain/Arisca, island-dotted) is a
    shallow Caribbean-like sea; the east-side sea is deep; they connect through the channel
  * polar sea-floor features must steer warm water onto FOUR coasts to make Norway/Scotland
    country: L/P's northern fjord coast, Maris, Sironia and Kal Torith
  * the Sill moves west of Maris, ~60-80E (its canon 100E position is now inside Maris)

Method notes (spherical-geometry-and-bathymetry skill):
  * distance-to-land is a SPHERICAL KD-tree distance, never distance_transform_edt -- an
    EDT on a lat/lon raster treats a degree of longitude as constant and is wrong by
    1/cos(lat), catastrophically so toward the poles. That single bug inflates abyssal
    depth poleward and paints phantom polar ridges.
  * the shelf is a POWER-LAW ramp, never a flat terrace: a terrace puts every offshore cell
    below the photic zone at once and destroys all reef habitat.
  * the ridge ceiling is applied ONLY to ridge cells -- if that condition leaks it floors a
    huge fraction of ordinary ocean at a fake shallow depth, which is a bigger cause of
    "no reef area" than the terrace bug.

Canon depths carried in:
  abyssal plain      -21,000 ft = -6,400 m
  ridge crests        2,150 m above the floor
  trenches           -33,000 / -34,500 ft
  max peak           +25,128 ft (land pass, not here)
  Libera / west sea   mean -632 ft (-193 m), median -452 ft
  east basin          mean -11,115 ft (-3,388 m), shelf pinned tight
  the Sill            crest ~1,400 ft (-427 m) deep
  Riftlands floor     -250 m +/- 50 m (author, 2026-09-14)
  Carrand             avg 700 m / max 1,500 m
  northern great lakes avg 500 m / max 1,000 m
  lake 4              avg 300 m / max 800 m
  lake 5              avg 250 m / max 600 m
  lake 6              avg 300 m / max 650 m
"""
import json, sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

t0 = time.time()
R_MI = 6530.0
M_PER_FT = 0.3048

# ---- canon depths, metres (negative = below sea level) -----------------------------------
ABYSSAL      = -6400.0          # -21,000 ft
RIDGE_RELIEF =  2150.0          # crest above the floor
TRENCH       = -10058.0         # -33,000 ft
TRENCH_DEEP  = -10515.0         # -34,500 ft
SHELF_BREAK  =  -180.0
PHOTIC       =   -60.0
SILL_CREST   =  -427.0          # -1,400 ft
LIBERA_MEAN  =  -193.0          # -632 ft
EAST_MEAN    = -3388.0          # -11,115 ft

land = np.load("g9_land_v11b.npy")
cls  = np.load("g9_water_class_v11b.npz")["cls"]      # 0 land 1 ocean 2 fresh 3 falls
LAT, LON = latlon_grids()
sea = (cls == 1)
print("v11b: %d land, %d ocean, %d freshwater cells" % (land.sum(), sea.sum(), (cls == 2).sum()))

# ---- 1. spherical distance to land, in degrees of great circle ---------------------------
print("\n[1] spherical distance-to-land (KD-tree on unit vectors, NOT an EDT)")
coast = land & ~ndimage.binary_erosion(land, np.ones((3, 3)))
cr, cc = np.where(coast)
cla, clo = np.radians(lat_of_row(cr)), np.radians(lon_of_col(cc))
tree = cKDTree(np.stack([np.cos(cla) * np.cos(clo), np.cos(cla) * np.sin(clo), np.sin(cla)], 1))
sr, sc = np.where(sea)
D2L = np.zeros((NROW, NCOL), np.float32)
CH = 1_000_000
for i in range(0, len(sr), CH):
    la = np.radians(lat_of_row(sr[i:i + CH])); lo = np.radians(lon_of_col(sc[i:i + CH]))
    P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)
    d, _ = tree.query(P, k=1, workers=-1)
    D2L[sr[i:i + CH], sc[i:i + CH]] = np.degrees(2 * np.arcsin(np.clip(d / 2, 0, 1)))
print("    done, max %.1f deg (%.0f mi)  [%.0fs]" % (D2L.max(), D2L.max() * MI_PER_DEG, time.time() - t0))

# ---- 2. latitude-varying shelf width ------------------------------------------------------
# author ruling: wider in the tropics for reef area, narrower at high latitude.
# 2.0 deg equatorward of 30, tapering linearly to 0.8 deg at 60 and beyond.
al = np.abs(LAT)
SHELF_W = np.where(al <= 30.0, 1.2, np.where(al >= 60.0, 0.5, 1.2 - 0.7 * (al - 30.0) / 30.0))

# ---- 3. the base profile: shelf -> break -> slope -> rise -> abyssal ----------------------
# depth = SHELF_BREAK * (D/W)^1.15 on the shelf. Earth's shelf hypsometry falls out of this:
# the 60 m contour lands at (60/180)^(1/1.15) = 0.38 of the shelf width.
print("[2] shelf / slope / rise profile")
SLOPE_W = 0.40      # break -> -3000 m
RISE_W  = 1.20      # -3000 m -> abyssal   (total shore->abyssal = W + 1.6 deg, canon 2.5 apron)
depth = np.full((NROW, NCOL), ABYSSAL, np.float32)
r = D2L / SHELF_W
on_shelf = sea & (D2L < SHELF_W)
depth[on_shelf] = SHELF_BREAK * np.power(r[on_shelf], 1.15)
d_slope = D2L - SHELF_W
on_slope = sea & (d_slope >= 0) & (d_slope < SLOPE_W)
f = d_slope[on_slope] / SLOPE_W
depth[on_slope] = SHELF_BREAK + (-3000.0 - SHELF_BREAK) * f
d_rise = d_slope - SLOPE_W
on_rise = sea & (d_rise >= 0) & (d_rise < RISE_W)
f = d_rise[on_rise] / RISE_W
depth[on_rise] = -3000.0 + (ABYSSAL + 3000.0) * f
print("    shelf %d cells | slope %d | rise %d | abyssal %d"
      % (on_shelf.sum(), on_slope.sum(), on_rise.sum(), (sea & (D2L >= SHELF_W + SLOPE_W + RISE_W)).sum()))

def lonband(a, b):
    a, b = a % 360.0, b % 360.0
    return (LON >= a) & (LON <= b) if a <= b else (LON >= a) | (LON <= b)

BASE_PROFILE = depth.copy()

def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def boxw(la0, la1, lo0, lo1, feather=4.0):
    """Smooth 0..1 weight over a lat/lon box.

    Hard box masks leave straight-line walls in the floor. Those are visible in any render and,
    worse, a step in depth is a step in potential vorticity -- a barotropic solver will steer a
    current along an artificial rectangle edge as readily as along a real ridge. Every regional
    override is therefore feathered.
    """
    wlat = smoothstep((LAT - (la0 - feather)) / feather) * smoothstep(((la1 + feather) - LAT) / feather)
    dlon = (LON - (lo0 + lo1) / 2.0 + 180.0) % 360.0 - 180.0
    half = ((lo1 - lo0) % 360.0) / 2.0
    wlon = smoothstep((half + feather - np.abs(dlon)) / feather)
    return wlat * wlon

def blend(mask, target, w=0.6, weight=None):
    """Pull `mask` cells toward `target` metres, preserving relief. `weight` feathers the edge."""
    global depth
    ww = w if weight is None else w * weight[mask]
    depth[mask] = (1 - ww) * depth[mask] + ww * target

# ---- 4. the two inter-continental basins --------------------------------------------------
print("[3] Libera Sea (shallow, reef-bearing) and the east basin (deep)")
inter = sea & (LAT >= -21) & (LAT <= -4)
libera = inter & lonband(0, 38.5)
east   = inter & lonband(42.0, 88.0)
# Libera: a broad shallow platform. Keep the shelf ramp near shore, then hold a shallow floor
# rather than letting it run away to abyssal -- this is what makes it Caribbean-like and what
# lets an ice-age lowstand of 300-400 ft expose most of it.
# (the two basins are applied after the delta smoothing -- see step 8c)

# ---- 5. the Sill, west of Maris ------------------------------------------------------------
print("[4] the Sill (submarine ridge west of Maris)")
sill = sea & (LAT >= 54.0) & (LAT <= 63.0) & lonband(60.0, 80.0) & (D2L > 0.8)
prof = np.exp(-(((LAT - 58.5) / 2.2) ** 2))          # ridge runs E-W across the passage
crest = SILL_CREST + (ABYSSAL - SILL_CREST) * (1.0 - prof)
depth[sill] = np.maximum(depth[sill], crest[sill])
# the smoothed delta can push a near-shore sea cell above datum where land dominates the
# kernel; sea is sea, so clamp it back under.
depth[sea] = np.minimum(depth[sea], -5.0)

# ---- 8c. the two designed basins, applied last so smoothing cannot erode them ------------
print("[7c] Libera Sea and the east basin (applied post-smoothing)")
wl = boxw(-21, -4, 0, 38.5, 3.0)
deep_lib = libera & (depth < LIBERA_MEAN)
k = 1.0 - 0.915 * wl[deep_lib]
depth[deep_lib] = LIBERA_MEAN + (depth[deep_lib] - LIBERA_MEAN) * k
# east: deepen, and pin the shelf tight to the shore (canon)
pin = east & (D2L < SHELF_W)
depth[pin] = SHELF_BREAK * np.power(np.clip(D2L[pin] / 0.45, 0, 1), 1.15)
we = boxw(-21, -4, 42.0, 88.0, 3.0)
deep_e = east & (D2L >= 0.45)
k = 1.0 - 0.90 * we[deep_e]
depth[deep_e] = EAST_MEAN + (depth[deep_e] - EAST_MEAN) * k

depth[sea] = np.minimum(depth[sea], -5.0)

# ---- 6. warm-water steering for the four Norway/Scotland coasts ----------------------------
# Recipe per coast, after the Greenland-Scotland Ridge / Norwegian Sea pairing:
#   (a) a DEEP TROUGH along the approach, to carry a warm boundary current poleward;
#   (b) a SILL across the equatorward mouth, shallow enough to block cold deep outflow but
#       deep enough to pass the warm surface layer;
#   (c) a DEEP BASIN inshore of the sill, to hold that warm water against the coast.
print("[5] warm-water steering complexes for four coasts")
STEER = [
    dict(name="L/P north fjord coast", trough=(46, 58, 78, 92), basin=(55, 66, 30, 78), sill=None),
    dict(name="Maris",                 trough=(50, 60, 66, 80), basin=(58, 70, 74, 90), sill=None),
    dict(name="Sironia",               trough=(38, 52, 330, 352), basin=(52, 68, 320, 352),
         sill=(48, 53, 326, 350)),
    dict(name="Kal Torith",            trough=(36, 50, 228, 242), basin=(50, 66, 196, 232),
         sill=(46, 51, 200, 230)),
]
for s in STEER:
    la0, la1, lo0, lo1 = s["trough"]
    w = boxw(la0, la1, lo0, lo1, 4.0)
    m = sea & (w > 0.02) & (D2L > 0.9)
    blend(m, -3800.0, 0.45, w)                 # a defined trough, not an abyssal hole
    la0, la1, lo0, lo1 = s["basin"]
    w = boxw(la0, la1, lo0, lo1, 5.0)
    m = sea & (w > 0.02) & (D2L > 0.9)
    blend(m, -3200.0, 0.35, w)                 # warm-holding basin inshore
    if s["sill"]:
        la0, la1, lo0, lo1 = s["sill"]
        w = boxw(la0, la1, lo0, lo1, 2.5)
        m = sea & (w > 0.02)
        depth[m] = np.maximum(depth[m], -700.0 + (ABYSSAL + 700.0) * (1 - w[m]))
    print("    %-24s trough + basin%s" % (s["name"], " + sill" if s["sill"] else " (Sill serves)"))

# ---- 7. mid-ocean ridges — ceiling applied ONLY to ridge cells ------------------------------
print("[6] mid-ocean ridges (ceiling restricted to ridge cells)")
far = sea & (D2L > 6.0)
ridge = np.zeros_like(sea)
for lo0, lo1, la0, la1 in [(150, 170, -60, 45), (250, 262, -55, 40), (95, 108, -55, -10)]:
    ridge |= far & lonband(lo0, lo1) & (LAT >= la0) & (LAT <= la1)
ax = np.zeros((NROW, NCOL), np.float32)
for lo0, lo1, la0, la1 in [(150, 170, -60, 45), (250, 262, -55, 40), (95, 108, -55, -10)]:
    c = (lo0 + lo1) / 2.0
    band = ridge & lonband(lo0, lo1) & (LAT >= la0) & (LAT <= la1)
    ax[band] = np.exp(-(((LON[band] - c) / ((lo1 - lo0) / 3.0)) ** 2))
depth[ridge] = np.maximum(depth[ridge], ABYSSAL + RIDGE_RELIEF * ax[ridge])
assert not (ridge & ~sea).any()
print("    ridge cells %d (%.2f%% of ocean) — ceiling NOT applied elsewhere"
      % (ridge.sum(), 100 * ridge.sum() / sea.sum()))

# ---- 8. trenches on the subduction boundaries ----------------------------------------------
print("[7] trenches on subduction chains (B3/B5/B7/B10)")
for nm, (la0, la1, lo0, lo1), dpt in [
        ("B5 Austral",  (-57, -51, 0, 88), TRENCH),
        ("B3 Ostral",   (-14, 44, 228, 236), TRENCH_DEEP),
        ("B10 Kethara", (-14, 44, 163, 170), TRENCH)]:
    w = boxw(la0, la1, lo0, lo1, 3.0)
    m = sea & (w > 0.02) & (D2L > 1.2)
    axis = np.exp(-(((LAT[m] - (la0 + la1) / 2) / ((la1 - la0) / 3.0)) ** 2)) * w[m]
    depth[m] = depth[m] * (1 - axis) + dpt * axis
    print("    %-14s %d cells" % (nm, m.sum()))

# ---- 8b. soften hand-placed features (delta-only smoothing) -------------------------------
print("[7b] smoothing the overlay delta (shelf break preserved)")
delta = depth - BASE_PROFILE
w_sea = sea.astype(np.float32)
SM = 13          # cells ~ 0.9 deg
num = ndimage.gaussian_filter(np.where(sea, delta, 0.0).astype(np.float32), SM, mode="wrap")
den = ndimage.gaussian_filter(w_sea, SM, mode="wrap")
delta_s = np.where(den > 1e-3, num / np.maximum(den, 1e-3), 0.0)
depth = np.where(sea, BASE_PROFILE + delta_s, depth).astype(np.float32)
# the Sill and the trenches are meant to be sharp features -- restore their crests/floors
depth[sill] = np.maximum(depth[sill], crest[sill])
# the smoothed delta can push a near-shore sea cell above datum where land dominates the
# kernel; sea is sea, so clamp it back under.
depth[sea] = np.minimum(depth[sea], -5.0)

# ---- 8c. the two designed basins, applied last so smoothing cannot erode them ------------
print("[7c] Libera Sea and the east basin (applied post-smoothing)")
wl = boxw(-21, -4, 0, 38.5, 3.0)
deep_lib = libera & (depth < LIBERA_MEAN)
k = 1.0 - 0.915 * wl[deep_lib]
depth[deep_lib] = LIBERA_MEAN + (depth[deep_lib] - LIBERA_MEAN) * k
# east: deepen, and pin the shelf tight to the shore (canon)
pin = east & (D2L < SHELF_W)
depth[pin] = SHELF_BREAK * np.power(np.clip(D2L[pin] / 0.45, 0, 1), 1.15)
we = boxw(-21, -4, 42.0, 88.0, 3.0)
deep_e = east & (D2L >= 0.45)
k = 1.0 - 0.90 * we[deep_e]
depth[deep_e] = EAST_MEAN + (depth[deep_e] - EAST_MEAN) * k

depth[sea] = np.minimum(depth[sea], -5.0)
print("    delta range before %.0f..%.0f m, after %.0f..%.0f m"
      % (delta.min(), delta.max(), delta_s.min(), delta_s.max()))

# ---- 9. freshwater and the Riftlands --------------------------------------------------------
print("[8] lakes and the Riftlands")
elev = depth.copy()
elev[land] = 0.0                      # land elevation is the NEXT pass; placeholder
LAKES = [("Carrand + great lakes", 21.8, 48.8, 34.6, 55.5, -700.0, -1500.0),
         ("lake 4", 30.2, 35.2, 24.4, 30.2, -300.0, -800.0),
         ("lake 5", 11.7, 15.6, 44.8, 50.1, -250.0, -600.0),
         ("lake 6", 33.6, 38.1, 70.8, 75.5, -300.0, -650.0)]
fresh = (cls == 2)
for nm, la0, la1, lo0, lo1, avg, mx in LAKES:
    m = fresh & (LAT >= la0) & (LAT <= la1) & (LON >= lo0) & (LON <= lo1)
    if not m.any(): print("    %-24s no cells" % nm); continue
    dd = np.zeros((NROW, NCOL), np.float32)
    dd[m] = 1.0
    dist = ndimage.distance_transform_edt(dd)          # within-lake only; small, low latitude
    f = dist[m] / max(dist[m].max(), 1e-6)
    prof = mx * (f ** 0.6)
    prof *= avg / prof.mean()
    elev[m] = np.clip(prof, mx, 0.0)
    print("    %-24s %6d cells  avg %7.1f m  max %7.1f m" % (nm, m.sum(), elev[m].mean(), elev[m].min()))
# Riftlands: cracked ancient seabed, -250 m +/- 50 m, craters deeper (author 2026-09-14)
rift = land & (LAT >= 24.0) & (LAT <= 33.0) & (LON >= 55.0) & (LON <= 66.0)
rng = np.random.RandomState(13)
elev[rift] = -250.0 + rng.normal(0, 25.0, rift.sum()).clip(-50, 50)
CRATERS = [("Sil Eterna", 28.6, 60.2, -3379.0), ("Sil Noxa", 28.0, 61.4, -2253.0),
           ("Sil Inferma", 27.4, 59.3, -2012.0), ("Sil Arctinis", 29.3, 61.0, -1931.0)]
for nm, la, lo, d in CRATERS:
    rr, cc2 = int(row_of_lat(la)), int(col_of_lon(lo))
    elev[rr - 1:rr + 2, cc2 - 1:cc2 + 2] = d
print("    Riftlands %d cells, mean %.0f m; 4 Sil craters cut to canon depths" % (rift.sum(), elev[rift].mean()))

# ---- 10. validation --------------------------------------------------------------------------
print("\n=== validation ===")
_t = np.radians(lat_of_row(np.arange(NROW)) + DEG_PER_ROW / 2)
_b = np.radians(lat_of_row(np.arange(NROW)) - DEG_PER_ROW / 2)
CA = (R_MI ** 2) * np.radians(DEG_PER_COL) * (np.sin(_t) - np.sin(_b))
def area(m): return float((m.sum(1) * CA).sum() / 1e6)
reef = sea & (elev > PHOTIC) & (np.abs(LAT) <= 32)
print("  reef-capable water (<60 m, |lat|<=32) : %.3f M sq mi (%.2f%% of ocean)"
      % (area(reef), 100 * area(reef) / area(sea)))
print("  shelf (<180 m) total                  : %.3f M sq mi (%.2f%% of ocean)"
      % (area(sea & (elev > SHELF_BREAK)), 100 * area(sea & (elev > SHELF_BREAK)) / area(sea)))
print("    Earth: shelf ~7.5%% of ocean, reef-capable a few %%")
sill_axis = sill & (np.abs(LAT - 58.5) < 1.5) & (np.abs(LON - 70.0) < 4.0)
for nm, m in [("Libera Sea", libera), ("east basin", east), ("the Sill", sill),
              ("  Sill axis (crest)", sill_axis)]:
    if m.any():
        print("  %-22s mean %8.0f m (%8.0f ft)   crest %8.0f m   deepest %8.0f m"
              % (nm, elev[m].mean(), elev[m].mean() / M_PER_FT, elev[m].max(), elev[m].min()))
print("  canon: Libera mean -193 m (-632 ft) | east basin -3,388 m (-11,115 ft) | Sill crest -427 m")
print("  ocean mean depth      : %8.0f m   (Earth -3,688 m)" % elev[sea].mean())
print("  deepest               : %8.0f m   canon trench floor -10,515 m" % elev[sea].min())

np.save("g9_bathy_v13.npy", elev.astype(np.float32))
np.savez_compressed("g9_d2land_v13.npz", d2land=D2L.astype(np.float32))
json.dump(dict(shelf_break_m=SHELF_BREAK, abyssal_m=ABYSSAL, sill_crest_m=SILL_CREST,
               shelf_width_deg=dict(tropics=2.0, polar=0.8), exponent=1.15,
               reef_M_sq_mi=round(area(reef), 3), shelf_M_sq_mi=round(area(sea & (elev > SHELF_BREAK)), 3),
               ocean_mean_m=round(float(elev[sea].mean()), 1), deepest_m=round(float(elev[sea].min()), 1),
               libera_mean_m=round(float(elev[libera].mean()), 1),
               east_mean_m=round(float(elev[east].mean()), 1),
               sill_mean_m=round(float(elev[sill].mean()), 1)),
          open("l3_bathy_v13_report.json", "w"), indent=2)
print("\nwrote g9_bathy_v13.npy, g9_d2land_v13.npz, l3_bathy_v13_report.json  [%.0fs]" % (time.time() - t0))
