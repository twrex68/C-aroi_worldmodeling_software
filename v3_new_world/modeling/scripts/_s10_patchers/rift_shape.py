import json
import numpy as np
from pathlib import Path
from scipy import ndimage
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
P = np.load(RF / "partition_20260920_v3/lp_partition.npz")
cls = P["cls"]
z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")
drawn = cls == 10
ys, xs = np.nonzero(drawn)
pad = 200
sl = (slice(ys.min() - pad, ys.max() + pad), slice(xs.min() - pad, xs.max() + pad))
zs = np.asarray(z[sl])
dr = drawn[sl]
cy, cx = ys.mean() - sl[0].start, xs.mean() - sl[1].start
print(f"drawn rift (cls 10): {dr.sum():,} px, bbox {ys.min()}-{ys.max()} x {xs.min()}-{xs.max()}")
floor = zs < -100
lab, n = ndimage.label(floor)
k = lab[int(cy), int(cx)]
fm = lab == k if k else floor
print(f"v15 floor (z < -100 m) connected to centre: {int(fm.sum()):,} px ({fm.sum()/dr.sum():.3f} x drawn)")


def radial_profile(m, name):
    edge = m & ~ndimage.binary_erosion(m)
    ey, ex = np.nonzero(edge)
    ang = np.arctan2(ey - cy, ex - cx)
    r = np.hypot(ey - cy, ex - cx)
    bins = np.linspace(-np.pi, np.pi, 361)
    idx = np.digitize(ang, bins)
    rmax = np.array([r[idx == i].max() if (idx == i).any() else np.nan for i in range(1, 361)])
    print(f"  {name}: mean radius {np.nanmean(rmax):.1f} px, std {np.nanstd(rmax):.2f} px ({100*np.nanstd(rmax)/np.nanmean(rmax):.2f}%), "
          f"min/max {np.nanmin(rmax):.1f}/{np.nanmax(rmax):.1f}")
    return rmax


radial_profile(dr, "drawn cls-10 circle")
radial_profile(fm, "v15 floor")
j = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
print("v15 producer:", j.get("producer"), "| base:", str(j.get("base"))[:300])
j14 = json.loads((RF / "heights_v14_20260920_v1/lp_elev_v14.json").read_text(encoding="utf-8"))
print("v14 lp producer:", j14.get("producer"), "| keys:", list(j14.keys())[:25])
for kk in j14:
    if "rift" in kk.lower():
        print("   ", kk, str(j14[kk])[:400])
