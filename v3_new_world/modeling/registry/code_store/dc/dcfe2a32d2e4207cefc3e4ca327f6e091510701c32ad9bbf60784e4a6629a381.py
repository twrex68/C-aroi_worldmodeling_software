"""agent C diagnostic: where are the largest steps between v16 upland cells and the receiving plain in window 1?
python diag_edge.py <v16 field> <v16 lem dir>"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
y0, x0, h, w = 2700, 2950, 500, 650
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
F = np.load(Path(sys.argv[1]) / "ela_tarem_uplift_field.npz")
d = Path(sys.argv[2])
z = np.load(d / "ela_tarem_lem.npy").astype(np.float64); zs = np.load(d / "ela_tarem_lem_start.npy").astype(np.float64); dom = np.load(d / "ela_tarem_lem_domain.npy")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz"); cls = P["cls"][sw]
zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
t = F["upl_type"][sw]; g = F["upl_group"][sw]; m = F["region_m"][sw]; up = F["upl_peak"][sw]; um = F["upl_mean"][sw]
upm = t == 2
land_non = ~upm & ~np.isin(cls, (0, 1, 2, 3, 4, 5, 11)) & ~dom
edge = upm & ndimage.binary_dilation(land_non, np.ones((3, 3), bool))
rise = z - zr
ys, xs = np.nonzero(edge)
o = np.argsort(-rise[edge])[:12]
for i in o:
    yy, xx = ys[i], xs[i]
    nb = land_non[max(0, yy - 1):yy + 2, max(0, xx - 1):xx + 2]
    print(dict(y=int(yy + y0), x=int(xx + x0), rise_final=round(float(rise[yy, xx]), 1), rise_start=round(float(zs[yy, xx] - zr[yy, xx]), 1), m=round(float(m[yy, xx]), 3),
               group=int(g[yy, xx]), cls=int(cls[yy, xx]), peak_rise=round(float(up[yy, xx] - zr[yy, xx]), 1), mean_rise=round(float(um[yy, xx] - zr[yy, xx]), 1),
               plain_nb_cls=sorted(set(cls[max(0, yy - 1):yy + 2, max(0, xx - 1):xx + 2][nb].tolist())), at_window_edge=bool(yy in (0, h - 1) or xx in (0, w - 1))))
