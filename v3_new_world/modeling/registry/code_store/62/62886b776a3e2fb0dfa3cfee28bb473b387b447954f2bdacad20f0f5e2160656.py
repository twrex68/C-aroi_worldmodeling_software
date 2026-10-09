"""agent_A scratch (2026-09-26): unit check of the v19 draft's pass_geometry / pass_route_proof / lone_checks on a window,
against an existing surface (e.g. the ET v4 candidate's Stage D output): no driver run.

    python unit_pass_geometry.py <driver.py> <slug> <field> <heights.npy> <y0> <x0> <h> <w>
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, slug, fld, hp = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    spec = importlib.util.spec_from_file_location("d19", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    table = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    zs = F["z_start"][sw].astype(np.float32); prot = F["protect"][sw]; pcol = F["pass_col"][sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    t0 = time.perf_counter()
    rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, y0, x0)
    print(f"geometry {time.perf_counter() - t0:.2f} s")
    z = np.load(hp, mmap_mode="r")
    z = np.asarray(z[sw] if z.shape != cls.shape else z, np.float64)
    for r in rows:
        print({k: r.get(k) for k in ("id", "px", "bbox", "classes", "flank_px", "approach_groups", "skip", "mode", "crest_px", "crest_extent_km", "side_px",
                                     "d_flank_crest_max_km", "tol", "ctrl_med", "pocket_px", "zone_px", "zones_touch_px", "crest_thickened", "crest_in_pocket_px", "L_app_km")})
        if not r["skip"]:
            t0 = time.perf_counter()
            pr, path = D.pass_route_proof(z, r)
            print("  proof", f"{time.perf_counter() - t0:.2f} s", json.dumps(pr))
            print("  drop p10/50/90", np.percentile(r["drop"][r["cx"]], (10, 50, 90)).round(1).tolist(), "q max", float(r["q"][r["cx"]].max()))


main()
