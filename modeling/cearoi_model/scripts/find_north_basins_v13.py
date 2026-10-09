"""
find_north_basins_v13.py -- locate northern basins capable of forming and trapping dense water.

A deep-water source needs three things at once, and a basin that has only two is not a source:

  1. DENSE WINTER SURFACE WATER   -- something to sink.
  2. A GATING SILL                -- shallow enough to trap the dense water it makes, so the
                                     basin fills and spills rather than mixing freely away;
                                     but deep enough to let warm surface water in over the
                                     top. Earth's Greenland-Scotland Ridge sits ~600 m;
                                     Cearoi's canon Sill crest is -427 m.
  3. ENOUGH AREA                  -- a small pocket cannot supply a basin-scale overturning
                                     cell however dense its water.

SILL DEPTH IS COMPUTED, NOT EYEBALLED. For every northern ocean cell, a priority-flood
(Barnes et al. 2014) gives the SPILL DEPTH: the shallowest barrier that must be crossed to
escape to the open ocean south of 40N. A basin whose floor lies far below its spill depth
is hydraulically trapped -- that is the quantitative version of "behind a sill".

SALINITY IS MISSING AND IT MATTERS MOST HERE. On Earth the North Atlantic sinks and the
North Pacific does not, and the difference is largely salinity, not temperature. v13 has no
salinity field, so this ranking is temperature-and-geometry only. It can say which basins
CAN trap dense water; it cannot say which one would actually win on salt. That last step is
an authorial call, which is why the shortlist goes to the author rather than being decided
here.
"""
import heapq, json, sys
import numpy as np
from scipy import ndimage
from PIL import Image

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

NROW, NCOL = 2625, 5250
MR, MC = 656, 1312
LAT_S = 40.0                      # southern edge of the search region
print("=" * 78)
print("NORTHERN DEEP-WATER BASIN SEARCH")
print("=" * 78)

def down(a, r=MR, c=MC, how=Image.BOX):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), how), np.float64)

land_f = np.load("g9_land_v11b.npy")
bath_f = np.load("g9_bathy_v13.npy")
S = np.load("ebm_seasonal_v13.npz")
sig_f = S["sigma_winter"].astype(np.float32)
Tw_f = S["T_winter"].astype(np.float32)

land = down(land_f.astype(np.float32)) > 0.5
depth = down(bath_f)                       # negative below sea level
sigma = down(np.nan_to_num(sig_f, nan=0.0))
Twin = down(np.nan_to_num(Tw_f, nan=0.0))
ocean = ~land

LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
LONm = np.linspace(0, 360, MC, endpoint=False)
R_MI = 6530.0
CA = (R_MI**2) * np.radians(360.0 / MC) * (
    np.sin(np.radians(LATm + 90.0 / MR)) - np.sin(np.radians(LATm - 90.0 / MR)))

north = ocean & (LATm[:, None] >= LAT_S)
print("northern ocean cells (>=%.0fN): %d" % (LAT_S, north.sum()))

# ---- priority flood: spill depth to escape south of LAT_S -------------------------------
INF = 1e9
spill = np.full((MR, MC), INF)
heap = []
row_s = int(np.argmin(np.abs(LATm - LAT_S)))
for j in range(MC):
    if ocean[row_s, j]:
        spill[row_s, j] = depth[row_s, j]
        heapq.heappush(heap, (depth[row_s, j], row_s, j))
# NOTE the sign convention: depth is NEGATIVE downward, so "shallowest barrier crossed" is
# the MAXIMUM (least negative) depth along the path. Escape cost = max of depths on the path.
while heap:
    d, i, j = heapq.heappop(heap)
    if d > spill[i, j]:
        continue
    for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        i2, j2 = i + di, (j + dj) % MC
        if not (row_s >= i2 >= 0) or not ocean[i2, j2]:
            continue
        nd = max(d, depth[i2, j2])
        if nd < spill[i2, j2] - 1e-9:
            spill[i2, j2] = nd
            heapq.heappush(heap, (nd, i2, j2))

trapped = north & (spill < INF / 2) & (depth < spill - 150.0)
print("cells lying >150 m below their own spill depth: %d (%.1f%% of northern ocean)"
      % (trapped.sum(), 100.0 * trapped.sum() / north.sum()))

# ---- group trapped cells into basins ----------------------------------------------------
lab, n = ndimage.label(trapped, structure=np.ones((3, 3)))
for i in range(MR):                       # stitch across the date line
    a, b = lab[i, 0], lab[i, -1]
    if a and b and a != b:
        lab[lab == b] = a
ids = [k for k in np.unique(lab) if k > 0]
print("%d candidate basins before filtering" % len(ids))

rows = []
for k in ids:
    m = lab == k
    area = float((m.sum(1) * CA).sum())
    if area < 150_000:                     # too small to drive a cell
        continue
    rr, cc = np.where(m)
    floor = float(depth[m].min())
    sill_d = float(spill[m].max())         # the shallowest barrier on the way out
    rows.append(dict(
        id=int(k), area_sq_mi=int(area),
        lat=(round(float(LATm[rr].min()), 1), round(float(LATm[rr].max()), 1)),
        lon=(round(float(LONm[cc].min()), 1), round(float(LONm[cc].max()), 1)),
        centroid=(round(float(LATm[rr].mean()), 1), round(float(LONm[cc].mean()), 1)),
        floor_m=round(floor), sill_m=round(sill_d),
        trap_depth_m=round(floor - sill_d),
        winter_sst_C=round(float(Twin[m].mean()), 2),
        sigma_winter=round(float(sigma[m].mean()), 3)))

rows.sort(key=lambda r: -r["sigma_winter"])
print("\n%d basins with area >= 150,000 sq mi\n" % len(rows))
print("%-4s %11s %9s %8s %8s %8s %9s %8s" %
      ("id", "area sq mi", "centroid", "sill m", "floor m", "trap m", "wint SST", "sigma"))
for r in rows:
    print("%-4d %11s %4.0fN %4.0fE %8d %8d %8d %8.2f %8.3f" %
          (r["id"], "{:,}".format(r["area_sq_mi"]), r["centroid"][0], r["centroid"][1],
           r["sill_m"], r["floor_m"], r["trap_depth_m"], r["winter_sst_C"], r["sigma_winter"]))

# ---- which of these is the canon Sill basin? -------------------------------------------
# The Sill was built at 54-63N, 60-80E (west of Maris). The basin it gates is the water
# NORTH of it.
print("\nthe canon Sill basin (gated by the ridge at 54-63N, 60-80E):")
for r in rows:
    la, lo = r["centroid"]
    if 55 <= la <= 80 and 40 <= lo <= 120:
        print("   -> basin %d at %.0fN %.0fE is inside the Sill's catchment" % (r["id"], la, lo))

json.dump(rows, open("north_basins_v13.json", "w"), indent=2)
np.savez_compressed("north_basins_v13.npz", labels=lab.astype(np.int32),
                    spill=spill.astype(np.float32), trapped=trapped,
                    _meta=np.array(["Northern deep-water basin candidates. Spill depth from a "
                                    "priority flood to open ocean south of %.0fN. Density is "
                                    "TEMPERATURE-ONLY -- no salinity field in v13." % LAT_S]))
print("\nwrote north_basins_v13.json, north_basins_v13.npz")
