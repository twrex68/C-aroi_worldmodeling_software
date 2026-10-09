"""agent_G2: D31 diagnosis part 2 (read-only): WHERE are KT-1's top-excess cells? Distance to the stamps (cls 4/5/11,
not region), to the region's edge, the excess distribution, and the effect of the candidate measures."""
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
zraw = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")
zst = np.load(LEM / "kal_torith_lem_start.npy", mmap_mode="r")
ug = F["upl_group"]; ut = F["upl_type"]
sel = dom & (ut == 2) & (ug == 40001)
ys, xs = np.nonzero(sel)
y0, y1, x0, x1 = ys.min() - 60, ys.max() + 61, xs.min() - 60, xs.max() + 61
S = (slice(y0, y1), slice(x0, x1))
selS = sel[S]; clsS = cls[S]
zr = np.asarray(zraw[S]).astype(np.float64)
zs0 = F["z_start"][S].astype(np.float64)
tm = F["upl_mean"][S].astype(np.float64); tp = F["upl_peak"][S].astype(np.float64)
pre = np.asarray(zst[S]).astype(np.float64)
step = 0.7279
stamp = np.isin(clsS, (4, 5, 11)) & dom[S] & ~selS
d_st = ndimage.distance_transform_edt(~stamp) * step
d_edge = ndimage.distance_transform_edt(selS) * step
rise = np.maximum(tm - zs0, 0.0)
lam = (tm[selS].mean() - zr[selS].mean()) / rise[selS].mean()
zl = zr + lam * rise
exc = zl - tm
m = selS
plain = m & ~np.isin(clsS, (4, 5, 6, 11))
print("excess (zl - tm) over the region cells, percentiles 50/75/90/95/97/98/99/99.5:",
      [round(float(np.percentile(exc[m], q)), 1) for q in (50, 75, 90, 95, 97, 98, 99, 99.5)])
print("model growth (raw - pre-carve start) p1/p10/p50/p90/p99:", [round(float(np.percentile((zr - pre)[m], q)), 1) for q in (1, 10, 50, 90, 99)])
print("pre-carve raise (start - record) p10/p50/p90/p99:", [round(float(np.percentile((pre - zs0)[m], q)), 1) for q in (10, 50, 90, 99)])
top = m & (exc > np.percentile(exc[m], 99))
print("top 1% by excess:", int(top.sum()), "dist to stamp km p10/p50/p90", [round(float(np.percentile(d_st[top], q)), 1) for q in (10, 50, 90)],
      "dist to region edge km p10/p50/p90", [round(float(np.percentile(d_edge[top], q)), 1) for q in (10, 50, 90)])
print("all region: dist to stamp km p10/p50/p90", [round(float(np.percentile(d_st[m], q)), 1) for q in (10, 50, 90)])
for dk in (2, 5, 10, 20):
    far = m & (d_st > dk)
    print(f"  > {dk} km from a stamp: {far.sum()} cells ({far.sum() / m.sum():.3f}); excess p90/p99 {np.percentile(exc[far], 90):.1f}/{np.percentile(exc[far], 99):.1f};"
          f" near: excess p90/p99 {np.percentile(exc[m & ~far], 90):.1f}/{np.percentile(exc[m & ~far], 99):.1f}")
# which classes are the adjacent stamps of the top cells
_, (iy, ix) = ndimage.distance_transform_edt(~stamp, return_indices=True)
nc = clsS[iy, ix]
v, c = np.unique(nc[top], return_counts=True)
print("nearest stamp class of the top cells:", dict(zip(v.tolist(), c.tolist())))
# relief by distance
r5 = ndimage.maximum_filter(zr, 5) - ndimage.minimum_filter(zr, 5)
for dk in (0, 5, 10, 20):
    mm = plain & (d_st > dk)
    print(f"  raw 5-cell relief on plain cells > {dk} km from stamps: p50 {np.median(r5[mm]):.1f} m, p90 {np.percentile(r5[mm], 90):.1f}")
# margin and the excess for plain cells far from the stamps
far = plain & (d_st > 10)
for SC in (0.0, 150.0):
    mg = np.maximum(np.maximum(tp, tm + SC) - tm, 1e-3)
    e = exc / mg; ab = exc > 0
    for q in (90, 95, 99):
        print(f"  floor {SC:.0f}: e p{q} all {np.percentile(e[m & ab], q):.2f}, plain {np.percentile(e[plain & ab], q):.2f}, plain >10 km from stamps {np.percentile(e[far & ab], q):.2f}")
