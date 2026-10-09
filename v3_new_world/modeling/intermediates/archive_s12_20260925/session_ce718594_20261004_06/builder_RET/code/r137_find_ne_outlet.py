"""R137: locate the Carrand system's NE outlet to the sea. Search lake1's NE-most pixels for any nearby
non-lake/non-land water class (channel cls3, ocean cls0, or anything else), with increasing search radius, and
also inspect the 'land_final' mask (not yet examined) in case the thin connecting water is represented there but
not in 'cls'.
"""
import numpy as np
from pathlib import Path
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
land_final = part["land_final"]
print("land_final dtype:", land_final.dtype, "unique:", np.unique(land_final))

lake1 = lake_id_arr == 1
ys, xs = np.nonzero(lake1)
# NE-ness: minimize y (north), maximize x (east) -- use x - y as score, take the top 200 most-NE pixels
score = xs.astype(np.int64) - ys.astype(np.int64)
order = np.argsort(score)[::-1]
ne_ys, ne_xs = ys[order[:500]], xs[order[:500]]
print("NE-most lake1 pixel (max x-y):", ne_ys[0], ne_xs[0], "cls there:", cls[ne_ys[0], ne_xs[0]])
print("NE-most 500 px bbox: y", ne_ys.min(), ne_ys.max(), "x", ne_xs.min(), ne_xs.max())

H, W = cls.shape
for radius in (5, 15, 30, 60, 100, 200):
    y0, y1 = max(0, ne_ys.min() - radius), min(H, ne_ys.max() + radius)
    x0, x1 = max(0, ne_xs.min() - radius), min(W, ne_xs.max() + radius)
    sub = cls[y0:y1, x0:x1]
    vals, counts = np.unique(sub, return_counts=True)
    print(f"radius={radius}: window y{y0}-{y1} x{x0}-{x1} classes:", dict(zip(vals.tolist(), counts.tolist())))
    if 0 in vals or 3 in vals:
        print("  -> FOUND ocean or channel nearby at this radius")
        break

# also: what's the single closest ocean(cls0) pixel from ANY lake1 pixel, and what classes lie on the straight
# line between them?
ocean = cls == 0
ocean_dist = ndimage.distance_transform_edt(~ocean)
d_all = ocean_dist[ys, xs]
imin = np.argmin(d_all)
near_oy, near_ox = ys[imin], xs[imin]
print(f"\nclosest-to-ocean lake1 pixel overall: y={near_oy} x={near_ox}, dist_px={d_all[imin]:.1f}")
# find nearest actual ocean pixel to that point
oys, oxs = np.nonzero(ocean)
dd = np.hypot(oys - near_oy, oxs - near_ox)
j = np.argmin(dd)
oy, ox = oys[j], oxs[j]
print(f"nearest ocean pixel: y={oy} x={ox}, straight-line dist_px={dd[j]:.1f}")

# sample classes along the straight line from (near_oy,near_ox) to (oy,ox)
n = int(dd[j]) + 1
ys_line = np.linspace(near_oy, oy, n).astype(int)
xs_line = np.linspace(near_ox, ox, n).astype(int)
line_classes = cls[ys_line, xs_line]
# run-length encode
segs = []
cur = line_classes[0]; start = 0
for i in range(1, len(line_classes)):
    if line_classes[i] != cur:
        segs.append((cur, start, i - 1))
        cur = line_classes[i]; start = i
segs.append((cur, start, len(line_classes) - 1))
print("classes along the straight line from lake1's closest-to-ocean point to the nearest ocean pixel:")
for c, s, e in segs:
    print(f"  cls={c}  idx {s}-{e}  ({e - s + 1} px)  at y={ys_line[s]}-{ys_line[e]} x={xs_line[s]}-{xs_line[e]}")
