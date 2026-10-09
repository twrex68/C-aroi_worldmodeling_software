"""agent_H2: the Maris tile plan from the driver's own planning (logs/dry_ma_coarse.log: the installed v33 imported, _tile_job
stubbed; the jobs as the driver builds them) -- per tile the native cells, fiso, the model cells under 'coarse' (the job's
iso33 plan) and under 'fine' (the same planner, v33's _iso33_plan, mode 'fine', on the same bbox), the engine's diffusion
substeps on each grid (cearoi_erosion_v4.derive_diff_substeps with the tile's minimum cell length on that grid and the
field's max D multiplier over the bbox x --D), and a runtime estimate per tile from a cost model fitted on the measured
window tiles: seconds = steps x cells x (a + b x n_sub)  (a: the per-cell-step routing / incision cost, b: one diffusion
substep per cell), a and b by least squares over the measured tiles given as NAME:TILE.
python tileplan.py DRYLOG RUN:TILE [RUN:TILE ...]"""
import json
import sys
from pathlib import Path

import numpy as np

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS)); sys.path.insert(0, str(AG))
import os  # noqa: E402

os.chdir(SCRIPTS)
import l3_mountain_lem_v33 as D  # noqa: E402
import cearoi_erosion_v4 as E4  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
DD = 0.3          # --D
DT = 1e5          # --dt


def grid_lmin(slug, bbox, axis, fiso_plan, model_hw):
    """the minimum cell length (km) over the tile on the given grid: native; rows_down (len_y / fy); cols_up (len_x / fx)."""
    nt = D.G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape; J = nt.jacobian()
    y0, y1, x0, x1 = bbox
    # the lengths depend on the latitude only (an affine function of y, x): the extremes sit on the bbox corners
    lat = c0 + np.add.outer(cy * np.array([y0, y1 - 1], np.float64), cx * np.array([x0, x1 - 1], np.float64))
    g = D.E5.geom_from_affine(J, (2 * D.M.WORLD_LAT_MAX / WH) * D.M.KM_PER_DEG, (360.0 / WW) * D.M.KM_PER_DEG, lat)
    ly = np.hypot(g['gyy'].astype(np.float64), g['gxy'].astype(np.float64)); lx = np.hypot(g['gyx'].astype(np.float64), g['gxx'].astype(np.float64))
    Ht, Wt = y1 - y0, x1 - x0
    if axis == 'rows_down':
        ly = ly / (model_hw[0] / Ht)
    elif axis == 'cols_up':
        lx = lx / (model_hw[1] / Wt)
    return float(min(ly.min(), lx.min())), [round(float(ly.min()), 4), round(float(ly.max()), 4)], [round(float(lx.min()), 4), round(float(lx.max()), 4)]


def nsub(dmax, lmin):
    return int(E4.derive_diff_substeps(dmax, 0.0, DT, lmin))


def main():
    drylog = Path(sys.argv[1])
    rows = None
    for ln in drylog.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("DRY_TILES "):
            rows = json.loads(ln[len("DRY_TILES "):])
    assert rows is not None, "no DRY_TILES line"
    slug = "maris"
    F = np.load(RF / "uplift_field_20260927_v1_maris" / "maris_uplift_field.npz")
    dm = F["d_mult"]
    nt = D.G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape; J = nt.jacobian()
    dl = ((2 * D.M.WORLD_LAT_MAX / WH) * D.M.KM_PER_DEG, (360.0 / WW) * D.M.KM_PER_DEG)
    # the measured window tiles -> the cost model
    meas = []
    for spec in sys.argv[2:]:
        nm, ti = spec.split(":"); ti = int(ti)
        rep = json.loads((AG / "runs" / nm / "report.json").read_text(encoding="utf-8"))
        cmd = json.loads((AG / "logs" / f"{nm}.cmd.json").read_text(encoding="utf-8"))["cmd"]
        wi = cmd.index("--window"); wy, wx = int(cmd[wi + 1]), int(cmd[wi + 2])
        t = [r for r in rep["tile_ledger"] if r["tile"] == ti][0]
        inv = t.get("iso33")
        bb = [t["bbox"][0], t["bbox"][1], t["bbox"][2], t["bbox"][3]]
        cells = inv["model_px"] if inv else t["tile_px"]
        ax_ = inv["axis"] if inv else None
        lmin, _, _ = grid_lmin(slug, bb, ax_, None, inv["model_hw"] if inv else None)
        dmax = DD * float(dm[bb[0]:bb[1], bb[2]:bb[3]].max())
        n_ = nsub(dmax, lmin)
        meas.append(dict(run=nm, tile=ti, cells=int(cells), steps=int(t["steps"]), seconds=float(t["seconds"]), lmin_km=round(lmin, 4), dmax=round(dmax, 4), n_sub=n_,
                         us_per_cell_step=round(1e6 * t["seconds"] / (t["steps"] * cells), 3)))
    A = np.array([[m["steps"] * m["cells"], m["steps"] * m["cells"] * m["n_sub"]] for m in meas], np.float64)
    y = np.array([m["seconds"] for m in meas])
    if len(meas) >= 2:
        coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    else:
        coef = np.array([y[0] / A[0, 0], 0.0])
    a_, b_ = float(coef[0]), float(coef[1])
    for m in meas:
        m["fit_seconds"] = round(a_ * m["steps"] * m["cells"] + b_ * m["steps"] * m["cells"] * m["n_sub"], 1)
    out = dict(cost_model=dict(a_us_per_cell_step=round(a_ * 1e6, 4), b_us_per_cell_substep=round(b_ * 1e6, 5), measured=meas), tiles=[])
    tot = dict(native_px=0, coarse_px=0, fine_px=0)
    for r in rows:
        bb = r["bbox"]
        pc = r["iso33"] or {}
        pf = D._iso33_plan(bb, (0, 0), (c0, cy, cx), J, dl, "fine")
        pcn = D._iso33_plan(bb, (0, 0), (c0, cy, cx), J, dl, "coarse")
        assert (not pc) or (pc["model_hw"] == pcn["model_hw"] and pc["fiso"] == pcn["fiso"]), (pc, pcn)
        dmax = DD * float(dm[bb[0]:bb[1], bb[2]:bb[3]].max())
        row = dict(tile=r["tile"], bbox=bb, native_px=r["bbox_px"], own_px=r["own_px"], fiso=round(pcn["fiso"], 4),
                   len_yx_km=[round(pcn["len_y_km"], 4), round(pcn["len_x_km"], 4)], n_steps=r["n_steps"], no_stop=r["no_stop"], suffixes=r["suffixes"], dmax=round(dmax, 4))
        for nm_, p_ in (("native", None), ("coarse", pcn), ("fine", pf)):
            ax_ = p_["axis"] if p_ else None
            hw = p_["model_hw"] if p_ else [bb[1] - bb[0], bb[3] - bb[2]]
            cells = int(hw[0] * hw[1])
            lmin, lyr, lxr = grid_lmin(slug, bb, ax_, None, hw)
            n_ = nsub(dmax, lmin)
            est = r["n_steps"] * cells * (a_ + b_ * n_)
            row[nm_] = dict(axis=ax_, model_hw=hw, cells=cells, lmin_km=round(lmin, 4), len_y_range=lyr, len_x_range=lxr, n_sub=n_,
                            est_hours_at_n_steps=round(est / 3600.0, 2), est_hours_per_50_steps=round(50 * cells * (a_ + b_ * n_) / 3600.0, 3))
            tot[f"{nm_}_px"] += cells
        out["tiles"].append(row)
    out["totals"] = tot
    (AG / "logs" / "tileplan_maris.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out["cost_model"], indent=1))
    for r in out["tiles"]:
        print(r["tile"], r["bbox"], "native", r["native_px"], "own", r["own_px"], "fiso", r["fiso"], "steps", r["n_steps"], "no_stop", r["no_stop"],
              "| native n_sub", r["native"]["n_sub"], "est h", r["native"]["est_hours_at_n_steps"],
              "| coarse", r["coarse"]["model_hw"], r["coarse"]["cells"], "n_sub", r["coarse"]["n_sub"], "est h", r["coarse"]["est_hours_at_n_steps"],
              "| fine", r["fine"]["model_hw"], r["fine"]["cells"], "n_sub", r["fine"]["n_sub"], "est h", r["fine"]["est_hours_at_n_steps"])
    print("totals", tot)


if __name__ == "__main__":
    main()
