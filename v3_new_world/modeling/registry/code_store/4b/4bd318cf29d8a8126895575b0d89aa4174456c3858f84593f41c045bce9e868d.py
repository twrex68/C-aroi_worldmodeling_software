"""
check_l6_shadows.py -- does L6 produce rain shadows and an inland gradient?

The windward/leeward COASTAL ratio used inside l6_precip was the wrong benchmark. Bergen
(2250 mm) against Stockholm (540 mm) is not coast against coast -- it is coast against
interior ACROSS A MOUNTAIN RANGE. Halifax is a leeward coast and still takes 1400 mm, because
it has its own ocean beside it. Two tests replace it, and both are things a reader with a map
would actually notice:

  1. RAIN SHADOW. Mean precipitation within 150 km upwind of a mountain range against 150 km
     downwind of the same range. Earth: the Cascades run about 2500 mm west, 250 mm east --
     a factor near 10 at the extreme, 3-5 typical across mid-latitude ranges.
  2. INLAND GRADIENT. Precipitation against distance from the coast, for land whose nearest
     coast faces INTO the wind versus AWAY from it. The two curves should separate.
"""
import json
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy"); ocean = ~land
P = np.load("l6_precip_v23.npz")["P_cearoi_year"].astype(np.float64)
W = np.load("chain_v23/l5_winds_v23.npz")
u, v = W["u"].astype(np.float64), W["v"].astype(np.float64)
G = np.load("l3_glyphs_v13.npz")
rng_key = [k for k in G.files if "range" in k.lower() or "class" in k.lower()]
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
print("glyph keys:", G.files)
cls = G[rng_key[0]] if rng_key else None
ranges = (cls == 1) if cls is not None else None
if ranges is None or ranges.sum() < 1000:
    elev = np.load("g9_elev_v13.npz")["elev"].astype(np.float64)
    sm = ndimage.uniform_filter(np.where(land, elev, 0.0), 25)
    ranges = land & (sm > np.percentile(sm[land], 90))
    print("using the top elevation decile as the range mask (%d cells)" % ranges.sum())
else:
    print("using the L3 RANGE class (%d cells)" % ranges.sum())

def vec(la, lo):
    p, l = np.radians(la), np.radians(lo)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], -1)

S = 5
rr, rc = np.nonzero(ranges[::S, ::S])
tree = cKDTree(vec(LAT[::S][rr], LON[::S][rc]))
gr, gc = np.meshgrid(np.arange(0, NROW, S), np.arange(0, NCOL, S), indexing="ij")
d, idx = tree.query(vec(LAT[gr.ravel()], LON[gc.ravel()]), k=1)
d_km = (2 * R_M * np.arcsin(np.clip(d / 2, 0, 1)) / 1000.0).reshape(gr.shape)
# vector from the nearest range cell to this cell, in (east, north)
dlon = np.radians(LON[gc.ravel()] - LON[::S][rc][idx])
dlon = (dlon + np.pi) % (2 * np.pi) - np.pi
bx = (dlon * np.cos(np.radians(LAT[gr.ravel()]))).reshape(gr.shape)
by = np.radians(LAT[gr.ravel()] - LAT[::S][rr][idx]).reshape(gr.shape)
n = np.hypot(bx, by) + 1e-12
us, vs = u[::S, ::S], v[::S, ::S]
sp = np.hypot(us, vs) + 1e-9
side = (us * bx / n + vs * by / n) / sp      # +1 downwind of the range, -1 upwind

Ps, ls = P[::S, ::S], land[::S, ::S]
mid = ls & (np.abs(LAT[::S])[:, None] >= 30) & (np.abs(LAT[::S])[:, None] <= 65)
near = mid & (d_km > 20) & (d_km <= 150)
up = near & (side <= -0.5); dn = near & (side >= 0.5)
print("\n[1] RAIN SHADOW, mid-latitude ranges, 20-150 km either side")
print("    upwind   %6.0f mm  (%d cells)" % (Ps[up].mean(), up.sum()))
print("    downwind %6.0f mm  (%d cells)" % (Ps[dn].mean(), dn.sum()))
print("    ratio    %6.2f      Earth mid-latitude ranges: 3-5x typical, ~10x at the Cascades"
      % (Ps[up].mean() / max(Ps[dn].mean(), 1e-9)))

# [2] inland gradient, split by whether the nearest coast faces into the wind
sm2 = ndimage.uniform_filter(land.astype(np.float32), size=25)
gy, gx = np.gradient(sm2); ox, oy = -gx, gy
nn = np.hypot(ox, oy) + 1e-9; ox, oy = ox / nn, oy / nn
onsh = -(u * ox + v * oy) / (np.hypot(u, v) + 1e-9)
orc, occ = np.nonzero(ocean[::S, ::S])
ctree = cKDTree(vec(LAT[::S][orc], LON[::S][occ]))
dc, ci = ctree.query(vec(LAT[gr.ravel()], LON[gc.ravel()]), k=1)
dc_km = (2 * R_M * np.arcsin(np.clip(dc / 2, 0, 1)) / 1000.0).reshape(gr.shape)
# onshore flag of the nearest coastal water cell's neighbourhood
onsh_s = ndimage.maximum_filter(onsh, size=9)[::S, ::S]
coast_face = onsh_s.ravel()[np.ravel_multi_index(
    (np.clip(orc[ci], 0, onsh_s.shape[0] - 1), np.clip(occ[ci], 0, onsh_s.shape[1] - 1)),
    onsh_s.shape)].reshape(gr.shape)
print("\n[2] INLAND GRADIENT, mid-latitude land (mm per Cearoi year)")
print("    %-14s %12s %12s" % ("from coast", "windward", "leeward"))
for a, b in ((0, 150), (150, 400), (400, 800), (800, 1500), (1500, 9999)):
    mw = mid & (dc_km >= a) & (dc_km < b) & (coast_face >= 0.3)
    ml = mid & (dc_km >= a) & (dc_km < b) & (coast_face <= -0.3)
    if mw.sum() < 100 or ml.sum() < 100:
        continue
    print("    %5d-%-8d %12.0f %12.0f" % (a, min(b, 9999), Ps[mw].mean(), Ps[ml].mean()))
print("    Earth, 40-55N: windward coast ~2000, 500 km in ~700, 1500 km in ~400;")
print("    leeward coast ~1100 falling to ~300.")
json.dump(dict(shadow_upwind_mm=round(float(Ps[up].mean()), 0),
               shadow_downwind_mm=round(float(Ps[dn].mean()), 0),
               shadow_ratio=round(float(Ps[up].mean() / max(Ps[dn].mean(), 1e-9)), 2)),
          open("check_l6_shadows.json", "w"), indent=2)
