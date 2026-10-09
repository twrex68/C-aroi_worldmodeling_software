"""agent_A v20 (2026-09-26): the held rim of every shaped pass on a v20 run -- each rim cell's held height against its
free mountain neighbours (8-connected, not rim, not pass) on the final surface: a BENCH where the neighbours stand higher,
a WALL where they are lower (the rim stands above the range behind it) -- and the rim's height above the col.

    python rim_probe.py <driver_v20.py> <slug> <field> <run dir> <y0> <x0> <h> <w> <out.json>
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, slug, fld, rd = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    outp = sys.argv[9]
    spec = importlib.util.spec_from_file_location("drv", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"][sw]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], zr, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    z = np.load(Path(rd) / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(Path(rd) / f"{slug}_lem_domain.npy")
    out = {}
    for r in rows:
        if r["skip"]:
            continue
        bs = r["bs"]; rim = r["rim"] & ~dom[bs]          # the rim cells the run actually held (not in the domain)
        zb = z[bs]; mt = r["mtn"] & ~r["rim"] & ~r["cx"]
        ys, xs = np.nonzero(rim)
        diffs = []
        for a, b in zip(ys, xs):
            nb = mt[max(0, a - 1):a + 2, max(0, b - 1):b + 2]
            if nb.any():
                diffs.append(float(np.median(zb[max(0, a - 1):a + 2, max(0, b - 1):b + 2][nb]) - zb[a, b]))
        dd = np.array(diffs) if diffs else np.zeros(0)
        above_col = (zb[rim] - r["ctrl_med"]) if rim.any() else np.zeros(0)
        out[str(r["id"])] = dict(rim_held_px=int(rim.sum()), with_free_mountain_neighbours=int(dd.size),
                                 neighbours_minus_rim_m_p10_p50_p90=[round(float(np.percentile(dd, q)), 1) for q in (10, 50, 90)] if dd.size else None,
                                 bench_share=round(float((dd > 0).mean()), 3) if dd.size else None, wall_share=round(float((dd < 0).mean()), 3) if dd.size else None,
                                 wall_max_m=round(float(-dd.min()), 1) if dd.size and dd.min() < 0 else 0.0,
                                 rim_above_control_m_min_p50_max=[round(float(above_col.min()), 1), round(float(np.median(above_col)), 1), round(float(above_col.max()), 1)] if above_col.size else None)
        print(r["id"], out[str(r["id"])])
    Path(outp).write_text(json.dumps(out, indent=1), encoding="utf-8")


main()
