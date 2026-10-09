"""agent_H2: (1) the cell aspect fiso of a sheet box by the installed v33's planner (_iso33_plan) and (2) the planner's
exactness: the same box measured with _tile_job's own lines (v32 lines 860-870, copied verbatim: the full-box latitude,
geom_from_affine, the float32 step lengths, np.median) -- the two fiso values and the step-length arrays compared bit for bit.
python fiso_check.py SLUG Y0 Y1 X0 X1 [MODE] [--exact]"""
import sys
import time
from pathlib import Path

import numpy as np

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import os  # noqa: E402

os.chdir(SCRIPTS)
import l3_mountain_lem_v33 as D  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"


def main():
    slug = sys.argv[1]
    y0, y1, x0, x1 = (int(v) for v in sys.argv[2:6])
    mode = sys.argv[6] if len(sys.argv) > 6 and not sys.argv[6].startswith("--") else "coarse"
    nt = D.G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    WH, WW = nt.world_shape
    J = nt.jacobian()
    dlat_km, dlon_km = (2 * D.M.WORLD_LAT_MAX / WH) * D.M.KM_PER_DEG, (360.0 / WW) * D.M.KM_PER_DEG
    t0 = time.time()
    pl = D._iso33_plan((y0, y1, x0, x1), (0, 0), (c0, cy, cx), J, (dlat_km, dlon_km), mode)
    print(slug, [y0, y1, x0, x1], "mode", mode, "plan", {k: v for k, v in pl.items()}, f"{time.time() - t0:.1f} s", flush=True)
    if "--exact" in sys.argv:
        # _tile_job's own lines (v32 860-870), origin (0, 0)
        y0w = x0w = 0
        lat = c0 + np.add.outer(cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))
        geom = D.E5.geom_from_affine(J, dlat_km, dlon_km, lat)
        del lat
        hy = np.hypot(geom['gyy'], geom['gxy']); hx = np.hypot(geom['gyx'], geom['gxx'])
        len_y = float(np.median(hy)); len_x = float(np.median(hx))
        fiso = len_y / max(len_x, 1e-9)
        print("job lines: len_y", repr(len_y), "len_x", repr(len_x), "fiso", repr(fiso), "== plan:", fiso == pl["fiso"],
              len_y == pl["len_y_km"], len_x == pl["len_x_km"], flush=True)


if __name__ == "__main__":
    main()
