"""agent_H2: the diffusion-substep cost of finished PRODUCTION tiles (read-only: the rollouts' report.json tile ledgers and
their Stage C fields). Per tile: the model grid as the driver built it (v32: iso_factor >= 1.25 & 'fine' -> rows up by fiso;
'coarse' -> columns down; else native), the minimum cell length over the model grid (the bbox corners: the lengths depend on
the latitude only), n_sub = cearoi_erosion_v4.derive_diff_substeps(D x max d_mult over the bbox, dt, L_min), and the
measured seconds per (cell x step) and per (cell x step x n_sub).
python refcost.py GEN:TILE [GEN:TILE ...]   (GEN = an rf1 mountain_lem generation)"""
import json
import sys
from pathlib import Path

import numpy as np

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import os  # noqa: E402

os.chdir(SCRIPTS)
import l3_mountain_lem_v33 as D  # noqa: E402
import cearoi_erosion_v4 as E4  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"


def lens(slug, bb):
    nt = D.G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape; J = nt.jacobian()
    y0, y1, x0, x1 = bb
    lat = c0 + np.add.outer(cy * np.array([y0, y1 - 1], np.float64), cx * np.array([x0, x1 - 1], np.float64))
    g = D.E5.geom_from_affine(J, (2 * D.M.WORLD_LAT_MAX / WH) * D.M.KM_PER_DEG, (360.0 / WW) * D.M.KM_PER_DEG, lat)
    ly = np.hypot(g['gyy'].astype(np.float64), g['gxy'].astype(np.float64)); lx = np.hypot(g['gyx'].astype(np.float64), g['gxx'].astype(np.float64))
    # the angle between the step vectors (90 = orthogonal cells)
    ang = np.degrees(np.arccos(np.clip((g['gyy'] * g['gyx'] + g['gxy'] * g['gxx']) / (ly * lx), -1, 1)))
    return ly, lx, ang


def main():
    out = []
    for spec in sys.argv[1:]:
        gen, ti = spec.split(":"); ti = int(ti)
        rep = json.loads((RF / gen / "report.json").read_text(encoding="utf-8"))
        prov = json.loads((RF / gen / "PROVENANCE.json").read_text(encoding="utf-8"))
        cmd = prov["run"]["command"]
        slug = cmd[cmd.index("--slug") + 1]; field = cmd[cmd.index("--field") + 1]; Dd = float(cmd[cmd.index("--D") + 1])
        workers = cmd[cmd.index("--workers") + 1] if "--workers" in cmd else None
        t = [r for r in rep["tile_ledger"] if r["tile"] == ti][0]
        bb = t["bbox"]
        Ht, Wt = bb[1] - bb[0], bb[3] - bb[2]
        f = t["iso_factor"]; mode = t["iso_mode"]
        ly, lx, ang = lens(slug, bb)
        if t["resampled"] and mode == "fine" and f >= 1.25:
            Hc = max(8, int(round(Ht * f))); ly = ly / (Hc / Ht); cells = Hc * Wt; grid = f"rows up {Hc}x{Wt}"
        elif t["resampled"] and f >= 1.25:
            Wc = max(8, int(round(Wt / f))); lx = lx / (Wc / Wt); cells = Ht * Wc; grid = f"cols down {Ht}x{Wc}"
        else:
            cells = Ht * Wt; grid = f"native {Ht}x{Wt}"
        F = np.load((SCRIPTS / field).resolve() / f"{slug}_uplift_field.npz")
        dmax = Dd * float(F["d_mult"][bb[0]:bb[1], bb[2]:bb[3]].max())
        lmin = float(min(ly.min(), lx.min()))
        n_ = int(E4.derive_diff_substeps(dmax, 0.0, 1e5, lmin))
        r = dict(gen=gen, tile=ti, slug=slug, workers=workers, grid=grid, cells=cells, steps=t["steps"], seconds=t["seconds"], iso_factor=f,
                 len_y_range=[round(float(ly.min()), 4), round(float(ly.max()), 4)], len_x_range=[round(float(lx.min()), 4), round(float(lx.max()), 4)],
                 cell_angle_deg_range=[round(float(ang.min()), 1), round(float(ang.max()), 1)], dmax=round(dmax, 4), lmin_km=round(lmin, 4), n_sub=n_,
                 us_per_cell_step=round(1e6 * t["seconds"] / (t["steps"] * cells), 3),
                 us_per_cell_substep=round(1e6 * t["seconds"] / (t["steps"] * cells * n_), 5))
        out.append(r)
        print(json.dumps(r))
    Path(__file__).with_name("logs").joinpath("refcost.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
