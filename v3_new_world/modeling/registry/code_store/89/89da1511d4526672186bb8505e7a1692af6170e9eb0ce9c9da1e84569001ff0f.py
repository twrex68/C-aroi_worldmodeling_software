"""agent_A v20 (2026-09-26): the given driver's pass frame and route proof on several run surfaces of one window -- so the
v18, v19 and v20 surfaces are judged by the SAME (frozen, R102-5) proof, with the 30-km bottleneck as information.

    python proof_on_runs.py <driver.py> <slug> <field> <y0> <x0> <h> <w> <out.json> <label>=<run dir> [...]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"
KEYS = ("ok", "ok_route", "ok_usable", "ok_shape", "flat_share", "flat_share_v19", "flat_share_v19_original_polygon", "usable_crest_share",
        "bottleneck_m", "bottleneck_foot_m", "bypass_foot", "bottleneck_foot30_m", "control_m", "control_min_max_m", "tol_m", "rim_px")


def main():
    drv, slug, fld = sys.argv[1:4]
    y0, x0, h, w = (int(v) for v in sys.argv[4:8])
    outp = sys.argv[8]
    runs = [s.split("=", 1) for s in sys.argv[9:]]
    spec = importlib.util.spec_from_file_location("drv", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(P["cls"][sw], F["protect"][sw], F["pass_col"][sw], zr, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    out = dict(driver=Path(drv).name, slug=slug, window=[y0, x0, h, w], complexes={})
    for r in rows:
        if r["skip"]:
            continue
        ent = {}
        for lab, rd in runs:
            z = np.load(Path(rd) / f"{slug}_lem.npy")
            pr, _ = D.pass_route_proof(z, r)
            ent[lab] = {k: pr.get(k) for k in KEYS}
            ent[lab]["route"] = pr.get("route")
            print(r["id"], lab, {k: ent[lab][k] for k in ("ok", "flat_share", "flat_share_v19", "bottleneck_foot_m", "bottleneck_foot30_m", "control_m", "tol_m")})
        out["complexes"][str(r["id"])] = ent
    Path(outp).write_text(json.dumps(out, indent=1), encoding="utf-8")


main()
