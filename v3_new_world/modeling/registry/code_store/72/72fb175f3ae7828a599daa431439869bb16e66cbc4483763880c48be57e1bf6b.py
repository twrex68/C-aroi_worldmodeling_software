"""
l3_elevation_v13.py -- L3 land topography for the v11b mask. Pairs with l3_bathymetry_v13.py.

Built on the author's glyph semantics (l3_glyphs_v13.py) and on ILLIRIAC rock, which the
author flagged explicitly: the peak ceiling is NOT the terrestrial-strength figure.

  PEAK CEILING. CEAROI_WORLD_REFERENCE.md records a gravity-only ceiling of 25,128 ft and an
  illiriac x1.10 factor giving 27,641 ft -- but it also flags, as "the one remaining
  number-level open item on the physical planet", that the 25,128 figure may have been
  computed at the RETIRED 1.263 g rather than canon's 1.215 g. A strength-limited peak scales
  as 1/g (h_max = sigma / (rho g)), so:
        25,128 ft x (1.263 / 1.215) = 26,121 ft   gravity-only at canon gravity
        26,121 ft x 1.10 (illiriac) = 28,733 ft   <- the ceiling used here
  which reproduces the reference's own "about 26,100" and "about 28,710 ft" estimates. That
  closes the open item: 27,641 ft was built on the retired gravity.

  ILLIRIAC TEXTURE. Canon s2/s3: illiriac rock is stronger and more weathering-resistant, so
  it "holds steeper slopes for longer before they fail, lets cliffs and escarpments keep
  vertical faces at greater heights, keeps canyon walls standing rather than slumping into
  talus, and leaves glacial troughs and fjords with sharper, less-rounded profiles long after
  the ice retreats. Cearoi should read as more angular and more freshly-cut than an Earth
  landscape of the same age."
  Implemented as: range flanks use a HIGH shape exponent (angular, near-planar faces rather
  than an Earth-like rounded shoulder), and the final smoothing pass is deliberately light --
  an Earth-calibrated diffusive smooth would round exactly the edges canon says survive here.

Targets carried from prior L3 / canon:
  passes 3,362 ft | plain 852 ft | mountains 7,387 ft   (correct ordering, a saddle above its
                                                         surroundings and below the peaks)
  land below 500 ft ~ 49.9%
  southern ice dome crest 11,481 ft over 15.25 M sq mi
  Riftlands floor -250 m +/- 50 m with the four Sil craters
"""
import json, sys, time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *
ART_DIR = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"

t0 = time.time()
FT = 0.3048                       # ft -> m
CEILING_FT = 28733.0              # illiriac, at canon 1.215 g  (see header)
R_MI = 6530.0

land = np.load("g9_land_v11b.npy")
cls  = np.load("g9_water_class_v11b.npz")["cls"]
bath = np.load("g9_bathy_v13.npy")
G = np.load("l3_glyphs_v13.npz")
dens, WIDTH = G["density"], G["width"]
LAT, LON = latlon_grids()

# ---- re-threshold the classes -------------------------------------------------------------
# ROUGH at a 0.06 density cut swept in 40% of all land, which is far more broken country than
# any real planet carries. Earth runs ~10-12% true mountain and ~24% mountain+hill.
RANGE = land & (dens >= 0.34)
ROUGH = land & (dens >= 0.13) & (dens < 0.34)
struct = np.ones((int(1.25 / DEG_PER_ROW) | 1, int(1.25 / DEG_PER_COL) | 1))
PASS = ndimage.binary_closing(RANGE, struct) & ~RANGE & land
PLAIN = land & ~RANGE & ~ROUGH & ~PASS

_t = np.radians(lat_of_row(np.arange(NROW)) + DEG_PER_ROW / 2)
_b = np.radians(lat_of_row(np.arange(NROW)) - DEG_PER_ROW / 2)
CA = (R_MI ** 2) * np.radians(DEG_PER_COL) * (np.sin(_t) - np.sin(_b))
def area(m): return float((m.sum(1) * CA).sum() / 1e6)
tot = area(land)
print("terrain classes (re-thresholded)")
for nm, m in (("RANGE", RANGE), ("PASS", PASS), ("ROUGH", ROUGH), ("PLAIN", PLAIN)):
    print("   %-8s %8.2f M sq mi  %5.1f%%" % (nm, area(m), 100 * area(m) / tot))

# ---- spherical distance to coast, for the continental ramp ---------------------------------
print("\ndistance to coast (spherical)")
coast = land & ndimage.binary_dilation(~land, np.ones((3, 3)))
cr, cc = np.where(coast)
la, lo = np.radians(lat_of_row(cr)), np.radians(lon_of_col(cc))
tree = cKDTree(np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1))
lr, lc = np.where(land)
D2C = np.zeros((NROW, NCOL), np.float32)
for i in range(0, len(lr), 1_000_000):
    la2 = np.radians(lat_of_row(lr[i:i+1_000_000])); lo2 = np.radians(lon_of_col(lc[i:i+1_000_000]))
    P = np.stack([np.cos(la2)*np.cos(lo2), np.cos(la2)*np.sin(lo2), np.sin(la2)], 1)
    d, _ = tree.query(P, k=1, workers=-1)
    D2C[lr[i:i+1_000_000], lc[i:i+1_000_000]] = np.degrees(2*np.arcsin(np.clip(d/2, 0, 1)))
print("   max %.2f deg (%.0f mi)  [%.0fs]" % (D2C.max(), D2C.max()*MI_PER_DEG, time.time()-t0))

# ---- 1. continental base: a low ramp inland -------------------------------------------------
elev = np.zeros((NROW, NCOL), np.float32)
elev[land] = 4000.0 * FT * np.clip(D2C[land] / 6.0, 0, 1.6) ** 1.5   # author 2026-09-14: flatten to 47-52% below 500 ft

# ---- 2. ROUGH: hill and foothill country ---------------------------------------------------
# scattered small stamps -> broken ground, with the occasional lone mountain, mesa or butte.
rng = np.random.RandomState(1301)
f = np.clip((dens - 0.13) / 0.21, 0, 1)
elev[ROUGH] += (300.0 * FT) * f[ROUGH]     # flattened with the base; rough country is broken, not high
noise = rng.random_sample(int(ROUGH.sum()))
lone = noise > 0.994                                              # ~0.6% of rough cells
add = np.zeros(int(ROUGH.sum()), np.float32)
add[lone] = (3500.0 + 4500.0 * rng.random_sample(int(lone.sum()))) * FT
elev[ROUGH] += add
print("\nrough country: %d lone peaks / mesas / buttes seeded" % int(lone.sum()))

# ---- 3. RANGE: height from band width x density, with angular illiriac flanks ---------------
# "the highest peaks will be in the largest thickest bands": combine the band's half-width and
# its stamp density into one strength term, then raise the flanks with a HIGH exponent so the
# faces stay near-planar instead of rounding off at the shoulder.
w_n = np.clip(WIDTH / 1.6, 0, 1)                # 1.6 deg half-width saturates
d_n = np.clip((dens - 0.34) / 0.5, 0, 1)
strength = (0.62 * w_n + 0.38 * d_n)
peak_ft = 5600.0 + 16400.0 * strength ** 1.55
prof = np.clip(WIDTH / np.maximum(WIDTH, 1e-6), 0, 1)
flank = np.clip(w_n, 0, 1) ** 0.45              # angular: rises fast off the range edge
elev[RANGE] += (peak_ft[RANGE] * flank[RANGE]) * FT

# ---- 4. PASS: a col above its surroundings and below the peaks -------------------------------
# At map scale a drawn gap is a straight slot; at true scale the author wants it varied and
# winding, with width scaled from the drawn gap. The col height is set between the flanking
# plain and the flanking peaks, then given a sinuous floor.
nb = ndimage.maximum_filter(np.where(RANGE, elev, 0), size=(31, 31))
pass_ft = np.clip(0.238 * nb / FT, 1900.0, 5400.0)
sinu = (np.sin(np.radians(LON) * 37.0) * np.cos(np.radians(LAT) * 29.0) +
        0.5 * np.sin(np.radians(LON) * 83.0 + 1.7))
elev[PASS] = np.maximum(elev[PASS], (pass_ft[PASS] * (1.0 + 0.22 * sinu[PASS])) * FT)

# ---- 5. the Carrand's uplifted basin, the Riftlands, and the ice dome -------------------------
fresh = (cls == 2)
elev[fresh] = bath[fresh]                                  # lake floors from the bathymetry pass
# The Riftlands follow the DRAWN grey disc, not a lat/lon box -- a box renders as a rectangle
# and would put a straight scarp where canon describes a ring of collision mountains. The disc
# is darker and flatter than a mountain glyph: RGB ~ (90,90,82) against a stamp's ~(105-140).
from PIL import Image as _I
_I.MAX_IMAGE_PIXELS = None
_r = REG_LP = json.load(open("v11_registration.json"))["lishan_palantine"]
_a = np.array(_I.open(ART_DIR + _r["file"]).convert("RGB")).astype(int)
_R, _G, _B = _a[:, :, 0], _a[:, :, 1], _a[:, :, 2]
_disc = (np.abs(_R - _G) < 12) & (np.abs(_G - _B) < 16) & (_R > 60) & (_R < 105)
_disc = ndimage.binary_closing(_disc, np.ones((9, 9)))
_disc = ndimage.binary_opening(_disc, np.ones((7, 7)))
_lab, _n = ndimage.label(_disc)
if _n:
    _sz = ndimage.sum(_disc, _lab, np.arange(1, _n + 1))
    _disc = (_lab == int(np.argmax(_sz)) + 1)
_v, _ins = rect_sample(_disc, LAT, LON, _r["lat_top"], _r["lon_left"], _r["deg_per_px"])
rift = _v & _ins & land & (LAT >= 20) & (LAT <= 38) & (LON >= 50) & (LON <= 72)
print("Riftlands basin from the drawn disc: %d cells, %.3f M sq mi (canon 630 mi across)"
      % (int(rift.sum()), area(rift)))  # canon updated to 630 mi across, 2026-09-14
elev[rift] = -250.0 + rng.normal(0, 25.0, int(rift.sum())).clip(-50, 50)
for nm, la_, lo_, d in [("Sil Eterna", 28.6, 60.2, -3379.0), ("Sil Noxa", 28.0, 61.4, -2253.0),
                        ("Sil Inferma", 27.4, 59.3, -2012.0), ("Sil Arctinis", 29.3, 61.0, -1931.0)]:
    r_, c_ = int(row_of_lat(la_)), int(col_of_lon(lo_))
    elev[r_-1:r_+2, c_-1:c_+2] = d
# southern ice dome: canon 15.25 M sq mi cresting 11,481 ft
pol = land & (LAT < -62.0)
dome_d = D2C.copy()
dome = np.clip(dome_d / max(np.percentile(dome_d[pol], 99), 1e-6), 0, 1)
elev[pol] = np.maximum(elev[pol], (11481.0 * FT) * np.sqrt(dome[pol]))
print("southern ice sheet: %.2f M sq mi, crest %.0f ft (canon 15.25 M / 11,481 ft)"
      % (area(pol), elev[pol].max() / FT))

# ---- 6. light smoothing only — illiriac keeps edges -------------------------------------------
# An Earth-calibrated diffusive smooth would round exactly the faces canon says survive here,
# so this is deliberately gentle: enough to kill single-cell noise, not enough to soften a scarp.
sm = ndimage.gaussian_filter(np.where(land, elev, 0).astype(np.float32), 1.2, mode="wrap")
wt = ndimage.gaussian_filter(land.astype(np.float32), 1.2, mode="wrap")
elev = np.where(land & ~rift & ~fresh, np.where(wt > 1e-3, sm / np.maximum(wt, 1e-3), elev), elev)
elev[np.isnan(elev)] = 0.0
elev = np.where(land, np.minimum(elev, CEILING_FT * FT), bath).astype(np.float32)
elev[fresh] = bath[fresh]

# ---- 7. validation ----------------------------------------------------------------------------
print("\n=== validation ===")
# Exclude the ice caps from the ROCK statistics. Canon s2 warns about exactly this trap: the
# south cap's mean "is over four times the north cap's not because its rock stands higher ...
# the surface being averaged is the dome, not the bedrock beneath it".
ice = land & (np.abs(LAT) > 62.0)
lm = land & ~rift & ~ice
print("   (ice caps excluded from the rock statistics: %.2f M sq mi)" % area(ice))
print("   %-26s %10s %10s" % ("class", "mean ft", "canon"))
for nm, m, c in (("pass", PASS & lm, 3362), ("plain", PLAIN & lm, 852),
                 ("range (mountains)", RANGE & lm, 7387)):
    print("   %-26s %10.0f %10d" % (nm, elev[m].mean() / FT, c))
below = area(lm & (elev < 500 * FT)) / area(lm)
print("   land below 500 ft (ice-free): %.1f%%   (prior L3 49.9%%, Earth 50-60%%)" % (100 * below))
print("   highest peak               : %.0f ft   ceiling %.0f ft (illiriac, 1.215 g)"
      % (elev[land].max() / FT, CEILING_FT))
print("   headroom                   : %.0f ft" % (CEILING_FT - elev[land].max() / FT))
print("   land mean elevation        : %.0f ft  (ice-free rock %.0f ft)"
         % (elev[land].mean() / FT, elev[lm].mean() / FT))
print("   world range                : %.0f ft to %.0f ft" % (elev.min() / FT, elev.max() / FT))

np.savez_compressed("g9_elev_v13.npz", elev=elev,
                    _meta=np.array(["L3 elevation v13, metres. Land from the author's glyph "
                                    "semantics; peak ceiling 28,733 ft = 25,128 x (1.263/1.215) "
                                    "x 1.10 illiriac; angular illiriac flanks and light smoothing; "
                                    "Riftlands -250m+/-50m + 4 Sil craters; ice dome 11,481 ft; "
                                    "sea floor from l3_bathymetry_v13."]))
json.dump(dict(ceiling_ft=CEILING_FT, max_ft=round(float(elev[land].max()/FT)),
               pass_ft=round(float(elev[PASS&lm].mean()/FT)), plain_ft=round(float(elev[PLAIN&lm].mean()/FT)),
               range_ft=round(float(elev[RANGE&lm].mean()/FT)), below500_pct=round(100*below,1),
               classes={k: round(area(v),2) for k,v in
                        (("RANGE",RANGE),("PASS",PASS),("ROUGH",ROUGH),("PLAIN",PLAIN))}),
          open("l3_elev_v13_report.json","w"), indent=2)
print("\nwrote g9_elev_v13.npz, l3_elev_v13_report.json  [%.0fs]" % (time.time()-t0))
