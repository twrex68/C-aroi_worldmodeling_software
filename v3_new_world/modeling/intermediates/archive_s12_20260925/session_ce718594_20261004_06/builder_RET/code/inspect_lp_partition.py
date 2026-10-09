import numpy as np
from pathlib import Path
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

d = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
print("keys:", list(d.keys()))
cls = d["cls"]
print("shape:", cls.shape, "dtype:", cls.dtype)
vals, counts = np.unique(cls, return_counts=True)
for v, c in zip(vals, counts):
    print(" cls", v, "count", c)

lake_mask = cls == 2
lab, n = ndimage.label(lake_mask, structure=np.ones((3, 3), int))
print("n lake components:", n)
for i in range(1, n + 1):
    ys, xs = np.nonzero(lab == i)
    print(f"  lake {i}: size={len(ys)} centroid=({ys.mean():.1f},{xs.mean():.1f}) y_range=({ys.min()},{ys.max()}) x_range=({xs.min()},{xs.max()})")

if 3 in vals:
    ch_mask = cls == 3
    labc, nc = ndimage.label(ch_mask, structure=np.ones((3, 3), int))
    print("n channel components:", nc)
    for i in range(1, nc + 1):
        ys, xs = np.nonzero(labc == i)
        print(f"  channel {i}: size={len(ys)} centroid=({ys.mean():.1f},{xs.mean():.1f}) y_range=({ys.min()},{ys.max()}) x_range=({xs.min()},{xs.max()})")
else:
    print("NO cls==3 (channel) present in LP partition")
