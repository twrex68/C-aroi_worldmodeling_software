"""agent C synthetic unit test of c1_rough_regions_v1.geodesic_km: (1) a 1-cell water wall (straight, and a 1-cell
DIAGONAL wall, the case knight and diagonal steps could leak through) with a gap far away: the distance across the wall
must be the detour through the gap, never the straight line; (2) open ground: the chamfer error against Euclidean."""
import json
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_regions_v1 as RR  # noqa: E402

rep = {}
N = 200
# (1a) straight wall at column 100, gap at rows 190-199
passable = np.ones((N, N), bool); passable[:190, 100] = False
src = np.zeros((N, N), bool); src[100, 50] = True
d, it = RR.geodesic_km(src, passable, 1.0, 1.0, 1e9, max_iter=2000)
rep["straight_wall"] = dict(across_cell=[100, 110], straight_km=60.0, geodesic_km=round(float(d[100, 110]), 2),
                            detour_lower_bound_km=round(float(np.hypot(90, 50) + np.hypot(90, 10)), 2), iterations=it)
# (1b) diagonal 1-cell wall (8-connected water line) with a gap at the far end
passable = np.ones((N, N), bool)
for i in range(0, 180):
    passable[i, i] = False
src = np.zeros((N, N), bool); src[120, 20] = True        # below the diagonal (y > x)
d2, it2 = RR.geodesic_km(src, passable, 1.0, 1.0, 1e9, max_iter=4000)
rep["diagonal_wall"] = dict(src=[120, 20], across_cell=[20, 120], straight_km=round(float(np.hypot(100, 100)), 2),
                            geodesic_km=round(float(d2[20, 120]), 2), leaks_px=int((np.isfinite(d2) & (d2 < 150) & (np.arange(N)[:, None] < np.arange(N)[None, :] - 1) & (np.arange(N)[:, None] < 170)).sum()),
                            note="leaks = cells above the wall (y < x - 1, y < 170) reached in < 150 km (the gap is at y >= 180)", iterations=it2)
# (2) open ground, anisotropic cells (the ET native 1.934 x 1.592 km, at Q = 2)
passable = np.ones((N, N), bool); src = np.zeros((N, N), bool); src[100, 100] = True
dy, dx = 2 * 1.933952312376362, 2 * 1.5920619027190677
d3, _ = RR.geodesic_km(src, passable, dy, dx, 1e9, max_iter=2000)
Y, X = np.mgrid[0:N, 0:N]
de = np.hypot((Y - 100) * dy, (X - 100) * dx)
r = (d3 / np.maximum(de, 1e-9))[de > 50]
rep["open_ground_chamfer_over_euclid"] = dict(max=round(float(r.max()), 4), p50=round(float(np.median(r)), 4), min=round(float(r.min()), 4))
print(json.dumps(rep, indent=1))
Path(__file__).with_suffix(".json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
