"""agent_H: the same measures on any window run (v31 or v32), read-only.
python measure.py NAME [GROUP ...]  -> prints JSON, writes logs/NAME.measure.json
Per hill-kind group in the window: mean vs ruled mean (all / kept = beyond 10 km of a lone stamp), the shares within 5 m of
the v32 cap tm + 1.4 max(tp - tm, 150), of the ruled cap tm + 1.4 (tp - tm), of the field peak; the driver's own ceiling
shares from report.json; plain (non-hill, non-stamp, kept) and hill 5-cell relief p10/p50/p90, ~9 km relief p50, smooth
share (< 10 m); the texture coherence over the kept region cells (the probe's measure, region mask); closed depressions
> 1 m (priority flood from the window border and the water cells); the 4-neighbour step across the excluded / kept edge."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
HP_KM, WIN_KM = 6.0, 8.0


def coherence(zb, mb, dy, dx):
    s = max(dy, dx)
    sig = (max(0.0, 0.5 * s / dy - 0.25), max(0.0, 0.5 * s / dx - 0.25))
    zf = ndimage.gaussian_filter(zb.astype(np.float64), sig) if max(sig) > 0 else zb.astype(np.float64)
    zi = ndimage.zoom(zf, (dy / s, dx / s), order=1)
    mi = ndimage.zoom(mb.astype(np.float64), (dy / s, dx / s), order=1) > 0.5
    hp = zi - ndimage.gaussian_filter(zi, HP_KM / s)
    gy, gx = np.gradient(hp)
    w = WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    b = max(3, int(round(WIN_KM / s)))
    mi = ndimage.binary_erosion(mi, iterations=b, border_value=0)
    if mi.sum() < 200:
        return None
    q = np.percentile(coh[mi], [25, 50, 75])
    return dict(p25=round(float(q[0]), 3), p50=round(float(q[1]), 3), p75=round(float(q[2]), 3), px_iso=int(mi.sum()), s_km=round(s, 3))


def load(name):
    cmd = json.loads((AG / "logs" / f"{name}.cmd.json").read_text(encoding="utf-8"))["cmd"]
    slug = cmd[cmd.index("--slug") + 1]; field = cmd[cmd.index("--field") + 1]
    wi = cmd.index("--window"); y0, x0, h, w = (int(v) for v in cmd[wi + 1:wi + 5])
    run = AG / "runs" / name
    rep = json.loads((run / "report.json").read_text(encoding="utf-8"))
    fdir = (SCRIPTS / field).resolve()
    return cmd, slug, fdir, (y0, x0, h, w), run, rep


def main():
    name = sys.argv[1]
    cmd, slug, fdir, (y0, x0, h, w), run, rep = load(name)
    F = np.load(fdir / f"{slug}_uplift_field.npz")
    Hf, Wf = F["u_shape"].shape
    y1, x1 = min(Hf, y0 + h), min(Wf, x0 + w)
    sw = (slice(y0, y1), slice(x0, x1))
    table = json.loads((fdir / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    clsF = P["cls"]; cls = clsF[sw]
    zrec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    upl = F["upl_type"][sw]; ug = F["upl_group"][sw]; tm = F["upl_mean"][sw].astype(np.float64); tp = F["upl_peak"][sw].astype(np.float64)
    z = np.load(run / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(run / f"{slug}_lem_domain.npy")
    raw = np.load(run / f"{slug}_lem_raw.npy").astype(np.float64)
    zs = np.load(run / f"{slug}_lem_start.npy").astype(np.float64)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    dyx = nt.mean_step_km()
    lat = float(np.asarray(nt.latlon((y0 + y1) / 2.0, (x0 + x1) / 2.0)[0]))
    dyk, dxk = (float(v) for v in nt.step_km(lat))
    step = float(np.mean(dyx))
    pad = int(np.ceil(10.0 / min(dyx))) + 2
    ya, yb, xa, xb = max(0, y0 - pad), min(Hf, y1 + pad), max(0, x0 - pad), min(Wf, x1 + pad)
    ln = clsF[ya:yb, xa:xb] == 5
    near = np.zeros(z.shape, bool)
    if ln.any():
        near = (ndimage.distance_transform_edt(~ln, sampling=dyx) <= 10.0)[y0 - ya:y0 - ya + z.shape[0], x0 - xa:x0 - xa + z.shape[1]]
    groups = [int(g) for g in sys.argv[2:]] or sorted({int(r["group"]) for r in (rep.get("region_kinds_v25") or {}).get("regions", [])
                                                       if r.get("kind") in ("hill and valley", "rolling") and r.get("px", 0) > 0})
    r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
    n9 = max(5, int(round(9.0 / step)) | 1)
    r9 = ndimage.maximum_filter(z, n9) - ndimage.minimum_filter(z, n9)
    r5raw = ndimage.maximum_filter(raw, 5) - ndimage.minimum_filter(raw, 5)
    # closed depressions: priority flood from the window border and the water cells (as agent_G2's pits)
    seeds = np.zeros(z.shape, bool); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
    seeds |= np.isin(cls, (0, 1, 2))
    zf = E5.fill_epsilon(np.ascontiguousarray(z, np.float64), seeds, 0.0, np.ones(8), False).reshape(z.shape)
    dep = zf - z
    depraw = E5.fill_epsilon(np.ascontiguousarray(raw, np.float64), seeds, 0.0, np.ones(8), False).reshape(z.shape) - raw
    out = dict(name=name, slug=slug, window=[y0, x0, y1 - y0, x1 - x0], steps_km_window=[round(dyk, 4), round(dxk, 4)], n9=n9, groups={})
    v32 = rep.get("hill_headroom_v32") or {}
    v32g = {int(r["group"]): r for r in v32.get("groups", [])}
    upf = {int(r["group"]): r for r in ((rep.get("upland_peak_fit_v21") or {}).get("final") or {}).get("groups", [])}
    for g in groups:
        sel = dom & (upl == 2) & (ug == g)
        if not sel.any():
            continue
        ex = sel & near; kp = sel & ~ex
        capw = tm + 1.4 * np.maximum(tp - tm, 150.0); capr = tm + 1.4 * (tp - tm)
        o = dict(px=int(sel.sum()), excluded_px=int(ex.sum()),
                 mean_m=round(float(z[sel].mean()), 1), ruled_mean_m=round(float(tm[sel].mean()), 1),
                 rel_err_all=round(float(z[sel].mean() - tm[sel].mean()) / max(float(tm[sel].mean()), 1.0), 4),
                 rel_err_kept=round(float(z[kp].mean() - tm[kp].mean()) / max(float(tm[kp].mean()), 1.0), 4) if kp.any() else None,
                 within5_cap_v32=round(float((z[sel] >= capw[sel] - 5).mean()), 4),
                 within5_cap_ruled=round(float((z[sel] >= capr[sel] - 5).mean()), 4),
                 within5_field_peak=round(float((z[sel] >= tp[sel] - 5).mean()), 4),
                 within5_ceiling_driver=(upf.get(g) or {}).get("within5_ceiling"),
                 raw_minus_mean_m_p10_p50_p90_p99=[round(float(np.percentile((raw - tm)[sel], q)), 1) for q in (10, 50, 90, 99)],
                 raw_relief5_plain_p50=round(float(np.median(r5raw[kp & ~np.isin(cls, (4, 5, 6, 11))])), 1) if (kp & ~np.isin(cls, (4, 5, 6, 11))).any() else None,
                 start_minus_rec_p50_p90=[round(float(np.percentile((zs - zrec)[sel], q)), 1) for q in (50, 90)],
                 pits_gt1m_share=round(float((dep[sel] > 1.0).mean()), 4), pits_p99_depth_m=round(float(np.percentile(dep[sel], 99)), 1), pits_raw_gt1m_share=round(float((depraw[sel] > 1.0).mean()), 4))
        for nm, s_ in (("plain", kp & ~np.isin(cls, (4, 5, 6, 11))), ("hills", kp & (cls == 6)), ("excluded", ex)):
            if s_.any():
                o[nm] = dict(px=int(s_.sum()), relief5_p10_p50_p90=[round(float(np.percentile(r5[s_], q)), 1) for q in (10, 50, 90)],
                             relief9km_p50=round(float(np.median(r9[s_])), 1), smooth_lt10=round(float((r5[s_] < 10).mean()), 4))
        o["coherence_kept"] = coherence(z, kp, dyk, dxk)
        if ex.any():
            acr, kk = [], []
            for ax in (0, 1):
                d = np.abs(np.diff(z, axis=ax))
                a0 = [slice(None)] * 2; a1 = [slice(None)] * 2; a0[ax] = slice(0, -1); a1[ax] = slice(1, None)
                e0, e1, k0, k1 = ex[tuple(a0)], ex[tuple(a1)], kp[tuple(a0)], kp[tuple(a1)]
                acr.append(d[(e0 & k1) | (k0 & e1)]); kk.append(d[k0 & k1])
            acr = np.concatenate(acr); kk = np.concatenate(kk)
            o["seam_step_m"] = dict(across_n=int(acr.size), across_p50_p90=[round(float(np.percentile(acr, q)), 1) for q in (50, 90)] if acr.size else None,
                                    kept_p50_p90=[round(float(np.percentile(kk, q)), 1) for q in (50, 90)])
        if g in v32g:
            r = v32g[g]
            o["v32_fit"] = {k: r.get(k) for k in ("excluded_px", "r_g_v30", "v30_fallback", "margin_ruled_m_p10_p50_p90", "margin_widened_m_p10_p50_p90",
                                                  "uplift_mult_v21_p10_p50_p90", "uplift_mult_v32_p10_p50_p90", "net_model_rise_m", "lam", "e99_prime", "s", "fit")}
        out["groups"][g] = o
    out["gates"] = rep.get("gates"); out["all_green"] = rep.get("all_green")
    out["tiles"] = rep.get("tiles"); out["seconds"] = rep.get("seconds")
    fb = rep.get("upland_fit_v30") or {}
    out["v30_rows"] = [r for r in fb.get("groups", []) if r.get("group") in groups]
    sc = rep.get("small_cell_case_v31") or {}
    if sc.get("part2"):
        out["v31_part2"] = [{k: r.get(k) for k in ("group", "fit", "gain", "within5_case_cap", "within5_ceiling", "rel_err_mean", "final")} for r in sc["part2"].get("groups", [])] if isinstance(sc["part2"].get("groups"), list) else sc["part2"]
    (AG / "logs" / f"{name}.measure.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
