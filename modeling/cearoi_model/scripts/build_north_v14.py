"""
build_north_v14.py -- P1+P2 combined northern geometry, with a variant scan.

AUTHOR RULING 2026-09-14: "run p1+2 and then see if we need elements of 3 to boost."

GEOMETRY. The naive combination -- a P1 ring at 54N with the P2 sea walled off at 57N inside
it -- would make the Marisian Sea open into the OUTER basin rather than into the world ocean,
so its inflow would be water the outer basin had already cooled, and the two cells would run
in series at reduced contrast. Built instead so both basins open DIRECTLY to the world ocean:

    * a ridge right around the polar ocean at 54N, crest -600 m, EXCEPT
    * the 40-80E stretch, left at the canon Sill crest of -427 m -- the Marisian mouth;
    * meridional walls at 25E and 125E running from 54N to the pole, crest -600 m.

That partitions the polar ocean into
    MARISIAN SEA  -- the 25-125E sector, fed over the Sill, serving Maris and L/P north;
    OUTER BASIN   -- the rest, fed over the -600 m ring, serving Sironia and Kal Torith.
Each has its own overflow channel, so the two cells run in PARALLEL, not in series.

Nothing here breaks the surface. The deepest crest is 427 m down.

The variant scan exists because the area table is the whole argument: warming goes as 1/A,
and the recommendation was to tighten toward ~5 M sq mi. Several wall placements are tried
and measured rather than one being assumed correct.
"""
import json, sys, heapq
import numpy as np
from scipy import ndimage
from PIL import Image

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

NROW, NCOL = 2625, 5250
MR, MC = 656, 1312
RHO_W, CP_W = 1027.0, 3990.0
G_CE = 1.215 * 9.81
OMEGA = 2 * np.pi / (28 * 3600)
B_DAMP = 2.09
R_M = 6530.0 * 1.60934 * 1000.0
ENTRAIN = 2.5
DERATE = 0.67                     # Earth benchmark reads ~1/3 high

land_hi = np.load("g9_land_v11b.npy")
bath_hi = np.load("g9_bathy_v13.npy")

def down(a, r=MR, c=MC):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), Image.BOX), np.float64)

land = down(land_hi.astype(np.float32)) > 0.5
ocean = ~land
S = np.load("ebm_seasonal_v13.npz")
sig_w = down(np.nan_to_num(S["sigma_winter"].astype(np.float32), nan=0.0))
T_w = down(np.nan_to_num(S["T_winter"].astype(np.float32), nan=0.0))
T_ann = down(np.load("l5_winds_v13.npz")["T"])

LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
LONm = np.linspace(0, 360, MC, endpoint=False)
CA_M2 = (R_M**2) * np.radians(360.0 / MC) * (
    np.sin(np.radians(LATm + 90.0 / MR)) - np.sin(np.radians(LATm - 90.0 / MR)))

def lonband(lo0, lo1):
    return ((LONm >= lo0) & (LONm <= lo1)) if lo1 > lo0 else ((LONm >= lo0) | (LONm <= lo1))

def ridge_lat(depth, lonmask, la_c, crest, half=1.6):
    prof = np.clip(1.0 - np.abs(LATm - la_c) / half, 0.0, 1.0)[:, None] * lonmask[None, :]
    tgt = crest + (depth - crest) * (1.0 - prof)
    return np.where((prof > 0) & ocean, np.maximum(depth, tgt), depth)

def ridge_lon(depth, lon_c, la0, la1, crest, half_deg=2.0):
    dlon = np.abs(((LONm - lon_c + 180.0) % 360.0) - 180.0)[None, :]
    hw = half_deg / np.maximum(np.cos(np.radians(LATm)), 0.15)[:, None]
    prof = np.clip(1.0 - dlon / hw, 0.0, 1.0) * ((LATm >= la0) & (LATm <= la1))[:, None]
    tgt = crest + (depth - crest) * (1.0 - prof)
    return np.where((prof > 0) & ocean, np.maximum(depth, tgt), depth)

def build(ring_lat, wall_w, wall_e, mouth, ring_crest=-600.0, sill_crest=-427.0,
          shoal=None):
    """shoal=None -> P1+P2 (nothing breaks the surface).
       shoal=depth -> the P3 element: the two meridional walls shoal to that depth."""
    d = bath_hi_ds.copy()
    inner = lonband(wall_w, wall_e)
    d = ridge_lat(d, ~inner, ring_lat, ring_crest)                 # outer ring
    d = ridge_lat(d, inner, ring_lat, ring_crest)                  # ring across the sector too
    d = ridge_lat(d, lonband(*mouth), ring_lat, sill_crest)        # the Sill mouth
    wc = shoal if shoal is not None else ring_crest
    d = ridge_lon(d, wall_w, ring_lat, 90.0, wc)
    d = ridge_lon(d, wall_e, ring_lat, 90.0, wc)
    return d

bath_hi_ds = down(bath_hi)

def spill_field(depth, lat_s=40.0):
    INF = 1e9
    spill = np.full((MR, MC), INF)
    row_s = int(np.argmin(np.abs(LATm - lat_s)))
    heap = []
    for j in range(MC):
        if ocean[row_s, j]:
            spill[row_s, j] = depth[row_s, j]
            heapq.heappush(heap, (depth[row_s, j], row_s, j))
    while heap:
        dd, i, j = heapq.heappop(heap)
        if dd > spill[i, j]:
            continue
        for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            i2, j2 = i + di, (j + dj) % MC
            if not (row_s >= i2 >= 0) or not ocean[i2, j2]:
                continue
            nd = max(dd, depth[i2, j2])
            if nd < spill[i2, j2] - 1e-9:
                spill[i2, j2] = nd
                heapq.heappush(heap, (nd, i2, j2))
    return spill

COAST = {"L/P north fjord": (54.0, 59.3, 25.0, 78.0),
         "Maris":           (55.0, 69.6, 74.0, 116.5),
         "Sironia":         (53.0, 70.3, 330.0, 360.0),
         "Kal Torith":      (50.0, 72.4, 196.0, 227.4)}

def cell(depth, spill, basin, label):
    area = float((basin.sum(1) * CA_M2).sum())
    amb = ocean & (LATm[:, None] >= 45) & (LATm[:, None] < 52)
    d_sig = max(float(np.nanmean(sig_w[basin]) - np.nanmean(sig_w[amb])), 0.05)
    gp = G_CE * d_sig / RHO_W
    f = 2 * OMEGA * np.sin(np.radians(58.0))
    h = min(float(np.mean(np.clip(spill[basin] - depth[basin], 0, 800))), 400.0)
    Q = gp * h**2 / (2 * f)
    Qt = Q * ENTRAIN
    T_in = float(np.nanmean(T_ann[amb])); T_out = float(np.nanmean(T_w[basin]))
    dT = max(T_in - T_out, 0.5)
    flux = RHO_W * CP_W * Qt * dT / area
    warm = flux / B_DAMP * DERATE
    return dict(label=label, area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                sill_m=round(float(np.median(spill[basin]))), Q_sv=round(Q / 1e6, 2),
                Q_total_sv=round(Qt / 1e6, 1), flux_W_m2=round(flux, 1),
                warming_C=round(warm, 1))

def evaluate(name, depth, wall_w, wall_e, ring_lat, surface):
    spill = spill_field(depth)
    north = ocean & (LATm[:, None] >= ring_lat - 1.0)
    trapped = north & (spill < 1e8) & (depth < spill - 100.0)
    inner = lonband(wall_w, wall_e)[None, :] & trapped
    outer = (~lonband(wall_w, wall_e))[None, :] & trapped
    if inner.sum() < 50 or outer.sum() < 50:
        print("\n%-40s FAILED to partition (inner %d, outer %d cells)"
              % (name, inner.sum(), outer.sum()))
        return None
    ci = cell(depth, spill, inner, "Marisian Sea")
    co = cell(depth, spill, outer, "outer polar basin")
    print("\n%s   %s" % (name, "SURFACE CHANGES" if surface else "no surface change"))
    for c in (ci, co):
        print("   %-19s %6.2f M sq mi  sill %5d m  %4.1f Sv  %5.1f W/m2  ->  %+5.1f C"
              % (c["label"], c["area_M_sq_mi"], c["sill_m"], c["Q_total_sv"],
                 c["flux_W_m2"], c["warming_C"]))
    # per-coast: which basin touches it
    near_i = ndimage.binary_dilation(inner, np.ones((3, 3)), iterations=10)
    near_o = ndimage.binary_dilation(outer, np.ones((3, 3)), iterations=10)
    per = {}
    for nm, (la0, la1, lo0, lo1) in COAST.items():
        box = np.zeros((MR, MC), bool)
        box[np.ix_((LATm >= la0) & (LATm <= la1), lonband(lo0, lo1))] = True
        coastline = box & ocean & ndimage.binary_dilation(land, np.ones((3, 3)), iterations=4)
        if coastline.sum() == 0:
            per[nm] = 0.0; continue
        fi = float((coastline & near_i).sum()) / coastline.sum()
        fo = float((coastline & near_o).sum()) / coastline.sum()
        per[nm] = round(fi * ci["warming_C"] + fo * co["warming_C"], 1)
    print("   per coast: " + "  ".join("%s %+.1f" % (k, v) for k, v in per.items()))
    return dict(name=name, surface_change=surface, inner=ci, outer=co, per_coast=per)

print("=" * 78)
print("P1 + P2 COMBINED -- two basins in parallel, each with its own mouth")
print("=" * 78)
out = []
VARIANTS = [
    ("V1  ring 54N, walls 25/125E  (as proposed)", 54.0, 25.0, 125.0, (40.0, 80.0), None),
    ("V2  ring 56N, walls 30/120E  (tightened)",   56.0, 30.0, 120.0, (42.0, 78.0), None),
    ("V3  ring 58N, walls 35/115E  (tighter)",     58.0, 35.0, 115.0, (45.0, 75.0), None),
    ("V4  ring 60N, walls 35/110E  (tightest)",    60.0, 35.0, 110.0, (45.0, 75.0), None),
]
for nm, rl, ww, we, mo, sh in VARIANTS:
    d = build(rl, ww, we, mo)
    r = evaluate(nm, d, ww, we, rl, False)
    if r:
        r["config"] = dict(ring_lat=rl, wall_w=ww, wall_e=we, mouth=mo, shoal=None)
        out.append((r, d))

print("\n" + "=" * 78)
print("adding the P3 element: meridional walls shoaled to -40 m (ISLAND ARCS, map changes)")
print("=" * 78)
for nm, rl, ww, we, mo, _ in VARIANTS[1:3]:
    d = build(rl, ww, we, mo, shoal=-40.0)
    r = evaluate(nm.replace("(", "+islands ("), d, ww, we, rl, True)
    if r:
        r["config"] = dict(ring_lat=rl, wall_w=ww, wall_e=we, mouth=mo, shoal=-40.0)
        out.append((r, d))

json.dump([r for r, _ in out], open("north_v14_variants.json", "w"), indent=2)
best = max((r for r, _ in out if not r["surface_change"]),
           key=lambda r: min(r["per_coast"].values()))
print("\nbest no-surface-change variant by WORST coast: %s" % best["name"])
np.savez_compressed("north_v14_variants.npz",
                    **{("depth_%d" % i): d.astype(np.float32) for i, (_, d) in enumerate(out)},
                    land=land, _meta=np.array([json.dumps([r["name"] for r, _ in out])]))
print("wrote north_v14_variants.json/.npz")
