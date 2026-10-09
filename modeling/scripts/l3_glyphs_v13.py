"""
l3_glyphs_v13.py -- extract and classify the drawn mountain glyphs for L3 land topography.

Author's glyph semantics, 2026-09-14 (this SUPERSEDES the earlier caution that glyph-density
gaps might be meaningless brush spacing -- they are not):

  "treat brush spacing in solid ranges as passes or valleys. condensed mountain stamps are
   ranges with width, relative size, and density correlating with height and width of range,
   the highest peaks on Cearoi will be in the largest thickest bands, when there are scattered
   small stamps it indicates rougher hill, foothill, or rough country with the occasional lone
   mountain, mesa, or butte."

So three terrain classes come straight off the art:

  RANGE      dense, thick band of stamps. Height and breadth scale with band WIDTH, stamp SIZE
             and stamp DENSITY together. The largest thickest bands carry the highest peaks.
  PASS       a gap inside an otherwise solid range -- a col, not a break in the range.
  ROUGH      scattered small stamps: hill country, foothills, broken ground, with the occasional
             lone mountain, mesa or butte standing out of it.

Detection: on these sheets plain land is green and a mountain stamp is grey or snow-white, so
the discriminant is GREENNESS (G - R), not brightness -- a snow cap and a shadowed grey face
have very different values but the same low greenness.

Every measurement that involves a distance or a width uses a SPHERICAL metric. A plain raster
distance transform on a lat/lon grid treats a degree of longitude as constant and is wrong by
1/cos(lat) -- at 60N that is a factor of two on every band width, which would feed straight
into peak height.
"""
import json, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

ART = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"
REG = json.load(open("v11_registration.json"))
LAT, LON = latlon_grids()
t0 = time.time()

# sheets that actually carry terrain art, and the region each is authoritative for
SHEETS = [
    ("back_side",        None),
    ("ela_tarem",        ("lonband", 318.9, 362.7, -40.6, 28.2)),
    ("lishan_palantine", ("comp", -5.0)),
    ("ulthwain_arisca",  ("comp_s", -5.0)),
    ("alturasia",        None),
    ("kal_ushar",        ("box", 5.0, 52.0, 100.0, 162.0)),
]

def glyph_mask(path):
    """Mountain-stamp mask: on land, and desaturated (grey or snow) rather than green."""
    a = np.array(Image.open(ART + path).convert("RGB")).astype(int)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    water = (B - R) > 15
    greenness = G - R
    stamp = (~water) & (greenness < 8)
    return ndimage.binary_opening(stamp, np.ones((2, 2))), (~water)

land = np.load("g9_land_v11b.npy")
glyph = np.zeros((NROW, NCOL), bool)
print("extracting mountain glyphs")
for key, scope in SHEETS:
    r = REG[key]
    gm, lm = glyph_mask(r["file"])
    v, ins = rect_sample(gm, LAT, LON, r["lat_top"], r["lon_left"], r["deg_per_px"])
    m = v & ins & land
    if scope and scope[0] == "lonband":
        _, lo0, lo1, la0, la1 = scope
        b = ((LON >= lo0 % 360) | (LON <= lo1 % 360)) if (lo1 % 360) < (lo0 % 360) else \
            ((LON >= lo0) & (LON <= lo1))
        m &= b & (LAT >= la0) & (LAT <= la1)
    elif scope and scope[0] == "box":
        _, la0, la1, lo0, lo1 = scope
        m &= (LAT >= la0) & (LAT <= la1) & (LON >= lo0) & (LON <= lo1)
    glyph |= m
    print("   %-20s %8d glyph cells" % (key, int(m.sum())))
# polar sheets
for key, latsel in (("_polar_north", LAT > 45), ("_polar_south", LAT < -45)):
    r = REG[key]
    gm, lm = glyph_mask(r["file"])
    v, ins = polar_sample(gm, LAT, LON, r["cx"], r["cy"], r["k"], r["A"], r["sign"])
    m = v & ins & land & latsel
    glyph |= m
    print("   %-20s %8d glyph cells" % (key, int(m.sum())))
print("   total %d glyph cells = %.1f%% of land  [%.0fs]"
      % (glyph.sum(), 100 * glyph.sum() / land.sum(), time.time() - t0))

# ---- density: what fraction of the neighbourhood is stamp? --------------------------------
# latitude-scaled kernel so the window is the same GROUND area at every latitude.
print("\nclassifying (spherical, latitude-scaled kernels)")
WIN_DEG = 1.6
rad_r = max(int(WIN_DEG / DEG_PER_ROW), 1)
dens = np.zeros((NROW, NCOL), np.float32)
gl_f = glyph.astype(np.float32); ld_f = land.astype(np.float32)
for r0 in range(0, NROW, 64):
    r1 = min(r0 + 64, NROW)
    latc = np.abs(lat_of_row((r0 + r1) / 2.0))
    rad_c = max(int(WIN_DEG / DEG_PER_COL / max(np.cos(np.radians(min(latc, 85.0))), 0.09)), 1)
    sl = slice(max(r0 - rad_r, 0), min(r1 + rad_r, NROW))
    num = ndimage.uniform_filter(gl_f[sl], size=(2 * rad_r + 1, 2 * rad_c + 1), mode="nearest")
    den = ndimage.uniform_filter(ld_f[sl], size=(2 * rad_r + 1, 2 * rad_c + 1), mode="nearest")
    off = r0 - sl.start
    dens[r0:r1] = np.where(den[off:off + (r1 - r0)] > 0.05,
                           num[off:off + (r1 - r0)] / np.maximum(den[off:off + (r1 - r0)], 1e-6), 0)
print("   density field done  [%.0fs]" % (time.time() - t0))

# ---- band width: spherical distance to the edge of the stamped area ------------------------
from scipy.spatial import cKDTree
def sph_dist_to(mask_from, mask_to):
    """Great-circle degrees from every cell of mask_from to the nearest cell of mask_to."""
    tr, tc = np.where(mask_to)
    if len(tr) == 0: return np.full((NROW, NCOL), 99.0, np.float32)
    la, lo = np.radians(lat_of_row(tr)), np.radians(lon_of_col(tc))
    tree = cKDTree(np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1))
    sr, sc = np.where(mask_from)
    out = np.zeros((NROW, NCOL), np.float32)
    for i in range(0, len(sr), 1_000_000):
        la2 = np.radians(lat_of_row(sr[i:i+1_000_000])); lo2 = np.radians(lon_of_col(sc[i:i+1_000_000]))
        P = np.stack([np.cos(la2)*np.cos(lo2), np.cos(la2)*np.sin(lo2), np.sin(la2)], 1)
        d, _ = tree.query(P, k=1, workers=-1)
        out[sr[i:i+1_000_000], sc[i:i+1_000_000]] = np.degrees(2*np.arcsin(np.clip(d/2, 0, 1)))
    return out

stamped = dens > 0.18
edge_of_stamped = (~stamped) | ~land
WIDTH = sph_dist_to(stamped, edge_of_stamped)       # half-width of the band, degrees
print("   band width done, max %.2f deg (%.0f mi)  [%.0fs]"
      % (WIDTH.max(), WIDTH.max() * MI_PER_DEG, time.time() - t0))

# ---- classify -------------------------------------------------------------------------------
RANGE  = stamped & (dens >= 0.34)
ROUGH  = land & (dens >= 0.06) & (dens < 0.34)
# passes: gaps INSIDE an otherwise solid range. Close the range mask over gaps up to ~1.25 deg
# (~142 mi, the figure prior L3 used) and call whatever the closing adds a pass.
struct = np.ones((int(1.25/DEG_PER_ROW)|1, int(1.25/DEG_PER_COL)|1))
closed = ndimage.binary_closing(RANGE, struct)
PASS = closed & ~RANGE & land
_t = np.radians(lat_of_row(np.arange(NROW))+DEG_PER_ROW/2)
_b = np.radians(lat_of_row(np.arange(NROW))-DEG_PER_ROW/2)
CA = (6530.0**2)*np.radians(DEG_PER_COL)*(np.sin(_t)-np.sin(_b))
def area(m): return float((m.sum(1)*CA).sum()/1e6)
tot = area(land)
print("\n=== terrain classes ===")
for nm, m in (("RANGE (dense bands)", RANGE), ("PASS (gaps in ranges)", PASS),
              ("ROUGH (scattered stamps)", ROUGH), ("plain", land & ~RANGE & ~PASS & ~ROUGH)):
    print("   %-26s %8.2f M sq mi  %5.1f%% of land" % (nm, area(m), 100*area(m)/tot))
print("   canon: passes 2.2%% of all land")

np.savez_compressed("l3_glyphs_v13.npz", glyph=glyph, density=dens.astype(np.float32),
                    width=WIDTH.astype(np.float32), RANGE=RANGE, PASS=PASS, ROUGH=ROUGH,
                    _meta=np.array(["Mountain-glyph classification per the author's 2026-09-14 "
                                    "semantics: dense bands = ranges (width/size/density -> height), "
                                    "gaps in ranges = passes, scattered stamps = rough/foothill. "
                                    "Density uses a latitude-scaled kernel; width is spherical."]))
print("\nwrote l3_glyphs_v13.npz  [%.0fs]" % (time.time() - t0))
