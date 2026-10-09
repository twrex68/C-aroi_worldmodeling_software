import numpy as np
from pathlib import Path
from scipy import ndimage
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
H = RF / "heights_v16_20260923_v8"
y0, x0, y1, x1 = 2254, 4537, 3643, 5926
nat = np.unpackbits(np.load(H / "authored_floor_outline_native.npy"))[:1389 * 1389].reshape(1389, 1389).astype(bool)
cls = np.load(RF / "partition_20260920_v3/lp_partition.npz")["cls"][y0:y1, x0:x1]
z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy")[y0:y1, x0:x1]
f = z < -100; lb, _ = ndimage.label(f); f15 = ndimage.binary_fill_holes(lb == lb[2948 - y0, 5231 - x0])
names = {4: "range", 5: "lone", 6: "hill", 7: "pass_auth", 8: "valley", 9: "pass_corr"}
for nm, m in (("authored region beyond v15 floor", nat & ~f15), ("v15 floor outside authored region (vacated)", f15 & ~nat)):
    c = cls[m]
    print(f"{nm}: {int(m.sum()):,} px; mountain-class px: " +
          ", ".join(f"{names[k]} {int((c == k).sum()):,}" for k in names if (c == k).any()))
mt = np.isin(cls, list(names))
print("authored region contains mountain px:", int((nat & mt).sum()))
