"""agent_G2: locate W1 (range comp 32) and W2 (KT-1 away from the ranges) on Kal Torith; read-only."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
print("cls shape", cls.shape, "classes", np.unique(cls))
lab, n = ndimage.label(cls == 4, np.ones((3, 3), bool))
objs = ndimage.find_objects(lab)
sizes = ndimage.sum(np.ones_like(lab), lab, np.arange(n + 1))
for i in (32, 33, 8, 43, 60, 77, 2):
    sl = objs[i - 1]
    print("comp", i, "px", int(sizes[i]), "bbox y", sl[0].start, sl[0].stop, "x", sl[1].start, sl[1].stop)
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
ug = F["upl_group"]; ut = F["upl_type"]
fam = F["family"]
# family of comp 32
m32 = lab == 32
fv, fc = np.unique(fam[m32], return_counts=True)
print("comp32 families", dict(zip(fv.tolist(), fc.tolist())))
# density of comp 32 in 500x500 windows (step 50)
sl = objs[31]
y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
best = []
ii = ndimage.uniform_filter(m32.astype(np.float32), 500, mode="constant")
for yc in range(y0 + 250, y1 - 250 + 1, 25):
    for xc in range(x0 + 250, x1 - 250 + 1, 25):
        best.append((float(ii[yc, xc]), yc, xc))
best.sort(reverse=True)
print("best 500x500 windows by comp32 share (share, yc, xc):", best[:8])
# for the best: class mix
for s_, yc, xc in best[:3]:
    w = (slice(yc - 250, yc + 250), slice(xc - 250, xc + 250))
    v, c = np.unique(cls[w], return_counts=True)
    print("  win", yc - 250, xc - 250, dict(zip(v.tolist(), c.tolist())), "fam1 share in comp32", float(((fam[w] == 1) & m32[w]).sum() / max(m32[w].sum(), 1)))
# KT-1
k1 = ug == 40001
ys, xs = np.nonzero(k1)
print("KT-1 px", int(k1.sum()), "bbox", ys.min(), ys.max(), xs.min(), xs.max())
rng = ndimage.distance_transform_edt(~np.isin(cls, (4,)))
kd = ndimage.uniform_filter(k1.astype(np.float32), 400, mode="constant")
st = ndimage.uniform_filter(np.isin(cls, (4, 5, 11)).astype(np.float32), 400, mode="constant")
cand = []
for yc in range(3230, 4820, 20):
    for xc in range(1180, 5980, 20):
        if kd[yc, xc] > 0.97:
            cand.append((float(st[yc, xc]), -float(kd[yc, xc]), abs(yc - 3972) + abs(xc - 2969), yc, xc))
cand.sort()
print("KT-1 400x400 windows (range/lone/margin share, -KT1 share, dist to crop5, yc, xc):", cand[:10])
w = (slice(3972 - 200, 3972 + 200), slice(2969 - 200, 2969 + 200))
v, c = np.unique(cls[w], return_counts=True)
print("crop5-centred window cls mix", dict(zip(v.tolist(), c.tolist())), "KT1 share", float(k1[w].mean()))
