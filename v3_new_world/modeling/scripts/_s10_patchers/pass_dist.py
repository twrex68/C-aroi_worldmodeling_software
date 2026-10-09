import sys
import numpy as np
from pathlib import Path
from scipy import ndimage
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_sheet_geom_v2 as SG
P = np.load(SG.partition_path("lp"))
cls, land = P["cls"], P["land_final"].astype(bool)
z = np.load(SG.elev_path("lp"))
interior = ndimage.binary_fill_holes((cls == 10) & land)
ys, xs = np.nonzero(interior)
y0, y1, x0, x1 = ys.min() - 300, ys.max() + 300, xs.min() - 300, xs.max() + 300
sub_i = interior[y0:y1, x0:x1]
d = ndimage.distance_transform_edt(~sub_i)
pas = np.isin(cls[y0:y1, x0:x1], (7, 9)) & land[y0:y1, x0:x1]
lab, n = ndimage.label(pas, np.ones((3, 3), bool))
g = SG.sheet_geom("lp")
cy, cx = ys.mean(), xs.mean()
print(f"pass components within the window: {n}")
for i in range(1, n + 1):
    m = lab == i
    dm = d[m].min()
    if dm > 150:
        continue
    k = np.argmin(np.where(m, d, np.inf))
    py, px = np.unravel_index(k, m.shape)
    la, lo = g.latlon(py + y0, px + x0)
    ang = np.degrees(np.arctan2(py + y0 - cy, px + x0 - cx))
    print(f"  pass {i}: {int(m.sum())} px, cls {np.unique(cls[y0:y1, x0:x1][m])}, nearest to interior {dm:.0f} px at ({py+y0},{px+x0}) "
          f"{la:.2f}N {lo:.2f}E theta {ang:.0f}; z there {z[py+y0, px+x0]:.0f} m")
