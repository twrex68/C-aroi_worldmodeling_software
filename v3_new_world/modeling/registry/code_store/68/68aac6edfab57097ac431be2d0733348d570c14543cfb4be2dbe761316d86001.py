"""agent_G2: D31 diagnosis part 3 (read-only): the tall cells far from the stamps -- what are they next to?"""
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
ug = F["upl_group"]; ut = F["upl_type"]
sel = dom & (ut == 2) & (ug == 40001)
ys, xs = np.nonzero(sel)
y0, y1, x0, x1 = ys.min() - 60, ys.max() + 61, xs.min() - 60, xs.max() + 61
S = (slice(y0, y1), slice(x0, x1))
m = sel[S]; cS = cls[S]; dS = dom[S]; uS = ut[S]; gS = ug[S]
zr = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")[S].astype(np.float64)
zst = np.load(LEM / "kal_torith_lem_start.npy", mmap_mode="r")[S].astype(np.float64)
zs0 = F["z_start"][S].astype(np.float64)
tm = F["upl_mean"][S].astype(np.float64)
step = 0.7279
other = ~m & (dS | ~np.isin(cS, (0, 1, 2)))      # anything not the region and not water
d_oth = ndimage.distance_transform_edt(~(~m & dS)) * step       # distance to a non-region DOMAIN cell
_, (iy, ix) = ndimage.distance_transform_edt(~(~m & dS), return_indices=True)
rise = np.maximum(tm - zs0, 0.0)
lam = (tm[m].mean() - zr[m].mean()) / rise[m].mean()
exc = np.where(m, zr + lam * rise - tm, np.nan)
tall = m & (exc > 500)
print("tall (excess > 500 m):", int(tall.sum()), f"({tall.sum() / m.sum():.4f})")
print("  distance to a non-region domain cell km p10/p50/p90/p99:", [round(float(np.percentile(d_oth[tall], q)), 1) for q in (10, 50, 90, 99)])
ncls = cS[iy, ix]; nut = uS[iy, ix]; ngr = gS[iy, ix]
v, c = np.unique(ncls[tall], return_counts=True); print("  nearest non-region domain cell class:", dict(zip(v.tolist(), c.tolist())))
v, c = np.unique(nut[tall], return_counts=True); print("  its upl_type:", dict(zip(v.tolist(), c.tolist())))
v, c = np.unique(ngr[tall], return_counts=True); print("  its upl_group:", dict(zip(v.tolist()[:12], c.tolist()[:12])))
v, c = np.unique(cS[tall], return_counts=True); print("  the tall cells' own class:", dict(zip(v.tolist(), c.tolist())))
far = tall & (d_oth > 20)
print("  tall AND > 20 km from any other domain cell:", int(far.sum()))
if far.any():
    print("    growth raw - start p10/p50/p90:", [round(float(np.percentile((zr - zst)[far], q)), 1) for q in (10, 50, 90)],
          "start raise:", [round(float(np.percentile((zst - zs0)[far], q)), 1) for q in (10, 50, 90)])
    lab, n = ndimage.label(far, np.ones((3, 3), bool))
    sz = ndimage.sum(np.ones_like(lab), lab, np.arange(1, n + 1))
    o = np.argsort(-sz)[:6]
    for k in o:
        yy, xx = np.nonzero(lab == k + 1)
        print(f"    blob {k + 1}: {int(sz[k])} px at y{int(yy.mean()) + y0} x{int(xx.mean()) + x0}, excess max {np.nanmax(exc[lab == k + 1]):.0f}")
# whole region: the excess tail by distance to non-region domain cells
for dk in (3, 10, 30):
    nr = m & (d_oth <= dk)
    print(f"within {dk} km of a non-region domain cell: {nr.sum() / m.sum():.3f} of the region; its share of the tall cells {(tall & nr).sum() / max(tall.sum(), 1):.3f}")
