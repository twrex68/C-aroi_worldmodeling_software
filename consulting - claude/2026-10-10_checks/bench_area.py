import sys, time
sys.path.insert(0, sys.argv[1])
import numpy as np
from pathlib import Path
from world_model.cell_area import AreaLimits, finite_cell_area
from world_model.contracts import WorldSpec
from world_model.geometry import AffineRegistration, GeographicGrid
from world_model.safe_io import load_json

P = Path(sys.argv[1]) / "world_model" / "profiles"
for prof in ("example_world_v1.json", "cearoi_v1.json"):
    try:
        w = WorldSpec.from_dict(load_json(P / prof))
    except Exception as e:
        print(prof, "load failed:", e); continue
    R = w.planet.radius_m
    d = 0.01; nr, nc = 200, 200
    g = GeographicGrid(AffineRegistration("t", w.world_id, "r", "geographic_degrees", (nr, nc), "corner",
                                          (10., d, 0., 62., 0., -d)), R)
    L = AreaLimits(32, 1e-5, 1e-12, 256)
    cells = [(r, c) for r in range(0, nr, 10) for c in range(0, nc, 40)]
    t = time.perf_counter(); ref = {}
    for r, c in cells:
        ref[(r, c)] = finite_cell_area(g, r, c, world=w, limits=L)["area_m2"]
    dt = (time.perf_counter() - t) / len(cells)
    t = time.perf_counter()
    lat_top = 62. - d * np.arange(nr); lat_bot = lat_top - d
    band = R * R * np.radians(d) * 2 * np.cos(np.radians((lat_top + lat_bot) / 2)) * np.sin(np.radians(d) / 2)
    A = np.repeat(band[:, None], nc, axis=1)
    dt2 = (time.perf_counter() - t) / (nr * nc)
    rel = max(abs(A[r, c] - ref[(r, c)]) / ref[(r, c)] for r, c in cells)
    N = 44_744_704
    print(f"{prof}: R={R:.0f} m | interval API {dt*1e3:.3f} ms/cell | numpy closed form {dt2*1e9:.1f} ns/cell | "
          f"ratio {dt/dt2:.0f}x | max rel diff {rel:.1e} | {N:,} cells: API {N*dt/3600:.1f} h vs numpy {N*dt2:.2f} s")
