import sys
import numpy as np
from pathlib import Path
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_sheet_geom_v1 as SG
RF = S.parent / "intermediates/rf1"
cls = np.load(RF / "partition_20260920_v3/lp_partition.npz")["cls"]
ys, xs = np.nonzero(cls == 10)
cy, cx, R = ys.mean(), xs.mean(), 416.8
Y, X = np.mgrid[int(cy - 600):int(cy + 600), int(cx - 600):int(cx + 600)]
r = np.hypot(Y - cy, X - cx); th = np.degrees(np.arctan2(Y - cy, X - cx))
mt = np.isin(cls[Y, X], (4, 5, 6, 7, 8, 9))
g = SG.sheet_geom("lp")
la1, lo1 = g.latlon(cy - 300, cx); la2, lo2 = g.latlon(cy, cx - 300)
print(f"orientation: 300 px 'up' -> dlat {la1 - g.latlon(cy, cx)[0]:+.2f}; 300 px 'left' -> dlon {lo2 - g.latlon(cy, cx)[1]:+.2f}")
for band in (40, 70, 100, 130):
    m = np.abs(r - R) < band
    row = []
    for a0 in range(-180, 180, 30):
        s_ = m & (th >= a0) & (th < a0 + 30)
        row.append(f"{a0:+4d}:{100 * mt[s_].mean():4.1f}")
    print(f"band +/-{band:3d} px mountain % by 30-deg sector (theta = atan2(dy,dx); -90 = up, 180 = left):")
    print("   " + "  ".join(row))
