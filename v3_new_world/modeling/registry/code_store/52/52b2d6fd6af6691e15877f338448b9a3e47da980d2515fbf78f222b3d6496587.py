"""agent_G step 3: the Kethara WINDOW measures -- each run's Stage D surface (or a Stage E file) on the window's fjord interior
(upl_type 1 & w >= 0.8 & > 30 km from water, full-sheet distance) and coast (type 1 & <= 30 km from water), both >= 30 km from
the window edge (the window runs drain to their border), against Norway ETOPO at the window's own native sampling; plus the R94
means per fit group (axis band) against the reference run, the gates, and the driver's carve / detail reports.

    python measure_windows.py OUT.json REF_RUN RUN[=path/to/surface.npy] ...
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_lib as ML  # noqa: E402

RF = ML.RF
slug = "kethara"
out_json = Path(sys.argv[1]); ref = sys.argv[2]; specs = sys.argv[3:]
MK = np.load(HERE / "kethara_masks.npz")
F = np.load(RF / "uplift_field_20260927_v1_kethara" / "kethara_uplift_field.npz")
FR = np.load(RF / "fjord_regions_20260927_v1_kethara" / "kethara_fjord_regions.npz")
nt = ML.nt_of(slug)
rows, means, info = {}, {}, {}
norway_done = {}


def window_of(run):
    r = json.loads((HERE / "runs" / run / "report.json").read_text(encoding="utf-8"))
    return r, tuple(r["window"])


def group_means(z, run_rep, y0, x0, h, w):
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    dom = np.load(HERE / "runs" / run_rep / f"{slug}_lem_domain.npy")
    g = F["upl_group"][sw]; t1 = (F["upl_type"][sw] == 1) & dom
    res = {}
    for gv in np.unique(g[t1]):
        m = t1 & (g == gv)
        if m.sum() >= 200:
            tmf = np.minimum(F["upl_mean"][sw][m].astype(np.float64) * 1.10, 0.97 * F["upl_peak"][sw][m].astype(np.float64))   # the driver's fjord target (FJ_E_COMP)
            res[int(gv)] = dict(px=int(m.sum()), mean=float(z[m].astype(np.float64).mean()),
                                target_mean=float(F["upl_mean"][sw][m].astype(np.float64).mean()), target_fit=float(tmf.mean()))
    return res


ref_means = None
for spec in [ref] + [s for s in specs if s != ref]:
    name, _, path = spec.partition("=")
    run = name.split("@")[-1]
    rep, (y0, x0, h, w) = window_of(run)
    z = np.load(path if path else HERE / "runs" / run / f"{slug}_lem.npy").astype(np.float64)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    sy_r, sx_r = ML.row_steps(nt, y0, h, x0 + w / 2.0)
    sy = float(np.median(sy_r))
    edge = np.ones((h, w), bool); edge[1:-1, 1:-1] = False
    dedge = ndimage.distance_transform_edt(~edge, sampling=(sy, float(np.median(sx_r))))
    ok = dedge >= 30.0
    t1 = (F["upl_type"][sw] == 1) & ~MK["water"][sw]
    masks = dict(interior=MK["interior"][sw] & ok, coast=t1 & (MK["dw"][sw] <= 30.0) & ok)
    P = ML.surface_values(z, sy, sx_r, masks)
    for mk in masks:
        rows[f"{name} | {mk}"] = ML.summarize(P[mk])
    gm = group_means(z, run, y0, x0, h, w)
    if name == ref:
        ref_means = gm
    means[name] = {g_: dict(px=v["px"], mean=round(v["mean"], 1), target_mean=round(v["target_mean"], 1), target_fit=round(v["target_fit"], 1),
                            rel_diff_vs_ref=(round((v["mean"] - ref_means[g_]["mean"]) / max(ref_means[g_]["mean"], 1.0), 4) if ref_means and g_ in ref_means else None))
                   for g_, v in gm.items()}
    rd = [abs(v["rel_diff_vs_ref"]) for v in means[name].values() if v["rel_diff_vs_ref"] is not None and v["px"] >= 2000]
    rw = [(abs(v["rel_diff_vs_ref"]), v["px"]) for v in means[name].values() if v["rel_diff_vs_ref"] is not None]
    rt = [(abs(v["mean"] - v["target_fit"]) / v["target_fit"], v["px"]) for v in means[name].values()]
    info[name] = dict(window=[y0, x0, h, w], steps_km=[round(sy, 3), round(float(np.median(sx_r)), 3)],
                      r94_group_mean_max_abs_rel_diff_vs_ref=round(max(rd), 4) if rd else None,
                      r94_group_mean_pxweighted_abs_rel_diff_vs_ref=round(sum(a_ * b_ for a_, b_ in rw) / max(sum(b_ for _, b_ in rw), 1), 4) if rw else None,
                      r94_group_mean_pxweighted_abs_rel_err_vs_target_x1p10=round(sum(a_ * b_ for a_, b_ in rt) / max(sum(b_ for _, b_ in rt), 1), 4) if rt else None,
                      gates=rep.get("gates"), all_green=rep.get("all_green"), carve=rep.get("upland_carve_v12"),
                      uplands_v10=rep.get("uplands_v10"), fjord_detail_v28=rep.get("fjord_detail_v28"), seconds=rep.get("seconds"),
                      params_T=(rep.get("upland_transient_v12") or {}).get("T_myr"))
    key = (round(sy, 2), round(float(np.median(sx_r)), 2))
    if key not in norway_done:
        zn, land = ML.norway_native(*key)
        nm = ML.norway_masks(zn, land, *key)
        Pn = ML.surface_values(zn, key[0], np.full(zn.shape[0], key[1]), nm)
        for mk in ("interior", "coast"):
            rows[f"Norway ETOPO @ {key[0]} x {key[1]} km | {mk}"] = ML.summarize(Pn[mk])
        norway_done[key] = True
    print(name, "done", flush=True)
res = dict(note=__doc__, ref=ref, rows=rows, r94_group_means=means, info=info)
out_json.write_text(json.dumps(res, indent=1), encoding="utf-8")
for k, r in rows.items():
    print(k, json.dumps(r))
for k, v in info.items():
    print(k, "R94 |rel diff| vs ref: max(>=2000px)", v["r94_group_mean_max_abs_rel_diff_vs_ref"], "px-weighted", v["r94_group_mean_pxweighted_abs_rel_diff_vs_ref"], "| vs target x1.10", v["r94_group_mean_pxweighted_abs_rel_err_vs_target_x1p10"], "green", v["all_green"])
