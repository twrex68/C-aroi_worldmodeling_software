import numpy as np
from pathlib import Path
from scipy import ndimage
import sys

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
p = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
cls = p["cls"]
f = np.load(RF / "uplift_field_20261003_m1_ela_tarem" / "ela_tarem_uplift_field.npz")
prot = f["protect"]
upl = f["upl_type"]

y0c, x0c, hc, wc = 7186, 3691, 400, 400
core_cls = cls[y0c:y0c+hc, x0c:x0c+wc]
core_prot = prot[y0c:y0c+hc, x0c:x0c+wc]
core_upl = upl[y0c:y0c+hc, x0c:x0c+wc]

ocean = core_cls == 0
land = ~ocean
dist_to_ocean_cells = ndimage.distance_transform_edt(~ocean)  # in cells

g = G3.sheet_geom("ela_tarem")
# step size near this window
lat_c, lon_c = g.latlon(np.array([y0c+200]), np.array([x0c+200]))
print("centre lat/lon", lat_c, lon_c)
dy_vec, dx_vec = None, None
# step_at via v2 delegate
try:
    step = g.step_at(y0c+200, x0c+200)
    print("step_at centre:", step)
except Exception as e:
    print("step_at failed", e)

# print km per cell using forward_cells differences
lat1, lon1, area1 = g.forward_cells(np.array([y0c+200]), np.array([x0c+200]))
lat2, lon2, area2 = g.forward_cells(np.array([y0c+201]), np.array([x0c+200]))
lat3, lon3, area3 = g.forward_cells(np.array([y0c+200]), np.array([x0c+201]))
import math
def km_per_deg_lat():
    return 111.195
R = 6371.0
dlat_y = abs(lat2[0]-lat1[0]); dlon_y = abs(lon2[0]-lon1[0])
dlat_x = abs(lat3[0]-lat1[0]); dlon_x = abs(lon3[0]-lon1[0])
print("row step approx deg:", dlat_y, dlon_y)
print("col step approx deg:", dlat_x, dlon_x)

# candidate coastal land cells near SE, and interior cells far from ocean, restricted to upl_type==1, cls in (12,6)
valid = land & np.isin(core_cls, (12, 6)) & ~core_prot

# coastal band: land cells within 3 cells of ocean
coastal = valid & (dist_to_ocean_cells <= 3) & (dist_to_ocean_cells >= 1)
ys, xs = np.where(coastal)
print("num coastal candidates", len(ys))
# prefer coastal cells in the lower-right/lower area (y>250) matching streak zone adjacency
sel = (ys > 250) & (xs > 150)
print("subset coastal lower-right:", sel.sum())
cand_idx = np.where(sel)[0]
# print a sample
for i in cand_idx[::max(1,len(cand_idx)//20)]:
    print("coast cand", ys[i], xs[i], "dist", dist_to_ocean_cells[ys[i],xs[i]])
