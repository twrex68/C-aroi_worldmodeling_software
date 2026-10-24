"""Read-only LP-cell-scale check of approved ETOPO Askja reference.

REUSE CHECK: reuse the saved 20260924 ETOPO Iceland crop and installed v50
spill-surface calculation; no Earth DEM download or new depression algorithm.
Askja at 65.033 N, 16.783 W is a natural volcanic caldera per the
Smithsonian Global Volcanism Program and Vatnajokull National Park.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(scripts))
import l3_mountain_lem_v50 as lem
import cearoi_s12_sheet_geom_v1 as geom
from s13_complete_v1 import sha256_file

rf = scripts.parent / "intermediates/rf1"
source_path = rf / "etopo2022_windows_20260924_v1/iceland.npz"
src = np.load(source_path)
lat, lon, z = src["lat"], src["lon"], src["z"]
assert lat[0] > lat[-1] and lon[0] < lon[-1]
step_y_km, step_x_km = geom.sheet_geom("lp", 7572, 8192).step_at(1650, 4525)
side = 61
offset = np.arange(side) - side // 2
lat_grid = 65.033 - (offset * step_y_km)[:, None] / 111.2
lon_grid = -16.783 + (offset * step_x_km)[None, :] / (111.2 * np.cos(np.deg2rad(65.033)))
iy = (lat[0] - lat_grid) / (lat[0] - lat[1])
ix = (lon_grid - lon[0]) / (lon[1] - lon[0])
yy = np.broadcast_to(iy, (side, side))
xx = np.broadcast_to(ix, (side, side))
assert yy.min() >= 0 and yy.max() <= z.shape[0] - 1
assert xx.min() >= 0 and xx.max() <= z.shape[1] - 1
assert np.isfinite(z).all()
sample = ndimage.map_coordinates(z, [yy, xx], order=1, mode="nearest")
src.close()
fill = lem._fill_from_edge(sample, np.ones(sample.shape, bool))
dep = fill - sample
dy, dx = np.ogrid[:side, :side]
at_askja = ((dy - side // 2) * step_y_km) ** 2 + ((dx - side // 2) * step_x_km) ** 2 <= 10 ** 2
print(json.dumps({"source_sha256": sha256_file(source_path),
                  "site": "Askja caldera", "center_lat_lon": [65.033, -16.783],
                  "site_source": "https://volcano.si.edu/volcano.cfm?vn=373060",
                  "LP_step_y_x_km": [round(float(step_y_km), 4), round(float(step_x_km), 4)],
                  "cell_height_m": round(float(sample[30, 30]), 1),
                  "cell_fill_depth_m": round(float(dep[30, 30]), 1),
                  "max_fill_depth_within_10km_m": round(float(dep[at_askja].max()), 1),
                  "min_max_height_within_10km_m":
                  [round(float(sample[at_askja].min()), 1), round(float(sample[at_askja].max()), 1)]},
                 indent=2))
