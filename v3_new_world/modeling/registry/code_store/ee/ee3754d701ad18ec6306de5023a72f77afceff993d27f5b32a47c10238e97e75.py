"""agent_H2: W1 / W2 side by side (read-only on the window runs). For each run: the runtime and the model cells per tile (the
ledger), the tile's iso_factor / resampled / iso33; then on the RAW model (lem_raw: the landscape model returned to the native
grid, before the fits) and on the FINAL Stage D surface (lem): the range mean, the hypsometry (range and domain cells), the
family bands 2-6 / 6-15 / 15-40 km (the driver's report: family_bands_vs_earth; and here in PHYSICAL units -- the
difference-of-Gaussians sigmas per axis in km, so the anisotropic native cells are measured alike), the relief on an
isotropic 0.634 km grid (5 cells ~3 km; ~9 km), the texture-coherence probe (texture_coherence_probe.py's coherence_stats on
the isotropic resample at the coarser axis, the probe's rough-ground mask; and over the window's range cells) and its axis
lock, the gradient-energy anisotropy in physical units (Jxx / Jyy of the 6-km high-pass on the isotropic grid over the range
cells: E-W vs N-S gradient energy; 1 = isotropic), the pairwise comparison with the reference run (the low-pass correlation at
sigma 10 km, the high-pass RMS ratio, the difference) and an E-W and a N-S profile through the window centre.
python compare_w.py OUT_NAME REF_RUN RUN [RUN ...]   -> logs/OUT_NAME.compare.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS)); sys.path.insert(0, str(SCRIPTS / "_s12_patchers" / "scratch_2026-09-26"))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
import texture_coherence_probe as TCP  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
BANDS = ((2, 6), (6, 15), (15, 40))


def load(name):
    cmd = json.loads((AG / "logs" / f"{name}.cmd.json").read_text(encoding="utf-8"))["cmd"]
    slug = cmd[cmd.index("--slug") + 1]; field = cmd[cmd.index("--field") + 1]
    wi = cmd.index("--window"); y0, x0, h, w = (int(v) for v in cmd[wi + 1:wi + 5])
    run = AG / "runs" / name
    rep = json.loads((run / "report.json").read_text(encoding="utf-8"))
    log = (AG / "logs" / f"{name}.log").read_text(encoding="utf-8", errors="replace")
    wall = None
    for ln in log.splitlines():
        if ln.startswith("## agent_H2 runner:"):
            wall = float(ln.split(",")[1].split()[0])
    return dict(name=name, cmd=cmd, slug=slug, field=(SCRIPTS / field).resolve(), win=(y0, x0, h, w), run=run, rep=rep, wall_s=wall,
                z=np.load(run / f"{slug}_lem.npy").astype(np.float64), raw=np.load(run / f"{slug}_lem_raw.npy").astype(np.float64),
                zs=np.load(run / f"{slug}_lem_start.npy").astype(np.float64), dom=np.load(run / f"{slug}_lem_domain.npy"))


def geom_of(slug, y0, x0, h, w):
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + np.add.outer(cy * np.arange(y0, y0 + h, dtype=np.float64), cx * np.arange(x0, x0 + w, dtype=np.float64))
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    dy = float(np.median(np.hypot(g["gyy"], g["gxy"]))); dx = float(np.median(np.hypot(g["gyx"], g["gxx"])))
    return dy, dx


def bands_phys(z, dy, dx, mask):
    out = {}
    for lo, hi in BANDS:
        s_lo = (max(0.6, lo / dy / 4.0), max(0.6, lo / dx / 4.0))
        s_hi = (max(s_lo[0] * 1.5, hi / dy / 4.0), max(s_lo[1] * 1.5, hi / dx / 4.0))
        b = ndimage.gaussian_filter(z, s_lo) - ndimage.gaussian_filter(z, s_hi)
        out[f"{lo}-{hi}km"] = round(float(b[mask].std()), 1)
    return out


def iso(z, dy, dx, s):
    return TCP.iso_resample(z, dy, dx, s)


def measures(z, dom, rng, dy, dx):
    s = max(dy, dx)
    r = {}
    for nm, m in (("range", rng), ("domain", dom)):
        q = np.percentile(z[m], [1, 5, 10, 25, 50, 75, 90, 95, 99])
        r[f"hyps_{nm}_p1_5_10_25_50_75_90_95_99"] = [round(float(v), 1) for v in q]
        r[f"mean_{nm}"] = round(float(z[m].mean()), 1)
    r["bands_phys_range"] = bands_phys(z, dy, dx, rng)
    zi = iso(z, dy, dx, s)
    mi = ndimage.zoom(rng.astype(np.float64), (dy / s, dx / s), order=1) > 0.5
    di = ndimage.zoom(dom.astype(np.float64), (dy / s, dx / s), order=1) > 0.5
    r5 = ndimage.maximum_filter(zi, 5) - ndimage.minimum_filter(zi, 5)
    n9 = max(5, int(round(9.0 / s)) | 1)
    r9 = ndimage.maximum_filter(zi, n9) - ndimage.minimum_filter(zi, n9)
    mie = ndimage.binary_erosion(mi, iterations=3, border_value=0)
    r["iso_grid"] = dict(spacing_km=round(s, 4), shape=list(zi.shape))
    r["relief_iso_5cell_range_p10_p50_p90"] = [round(float(np.percentile(r5[mie], q_)), 1) for q_ in (10, 50, 90)]
    r["relief_iso_9km_range_p50"] = round(float(np.median(r9[mie])), 1)
    r["coherence_probe_rough"] = TCP.coherence_stats(zi, s)
    # the probe's measure over the window's range cells (the mask eroded by the window, as v32's hh_coherence)
    hp = zi - ndimage.gaussian_filter(zi, TCP.HP_KM / s)
    gy, gx = np.gradient(hp)
    w = TCP.WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    mc = ndimage.binary_erosion(mi, iterations=max(3, int(round(TCP.WIN_KM / s))), border_value=0)
    r["coherence_range_p25_p50_p75"] = [round(float(v), 3) for v in np.percentile(coh[mc], [25, 50, 75])] if mc.sum() > 200 else None
    # the gradient-energy anisotropy (physical units: the isotropic grid): E-W energy / N-S energy of the 6-km high-pass
    r["grad_energy_ew_over_ns_range"] = round(float((gx[mie] ** 2).sum() / max((gy[mie] ** 2).sum(), 1e-9)), 3)
    th = (np.degrees(0.5 * np.arctan2(2 * jxy, jxx - jyy)) + 180.0) % 180.0          # the gradient direction (0 = E-W gradient: N-S ridges)
    lam = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    hist, _ = np.histogram(th[mc], bins=6, range=(0, 180), weights=lam[mc])
    r["gradient_dir_energy_6bins_0_180"] = [round(float(v), 3) for v in hist / max(hist.sum(), 1e-9)]
    # the probe's axis lock (pixel space, native grid)
    n10 = max(3, int(round(TCP.REL_KM / min(dy, dx))))
    rel = ndimage.maximum_filter(z, n10) - ndimage.minimum_filter(z, n10)
    ma = (z > 0) & (rel >= TCP.REL_MIN); ma[:12] = ma[-12:] = False; ma[:, :12] = ma[:, -12:] = False
    r["axis_lock_native"] = TCP.axis_lock(z, ma) if ma.sum() > 200 else None
    return r, zi, di, mi


def main():
    out_name, names = sys.argv[1], sys.argv[2:]
    runs = [load(n) for n in names]
    y0, x0, h, w = runs[0]["win"]
    slug = runs[0]["slug"]
    dy, dx = geom_of(slug, y0, x0, h, w)
    F = np.load(runs[0]["field"] / f"{slug}_uplift_field.npz")
    table = json.loads((runs[0]["field"] / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    zrec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[y0:y0 + h, x0:x0 + w].astype(np.float64)
    res = dict(window=[y0, x0, h, w], slug=slug, step_yx_km=[round(dy, 4), round(dx, 4)], runs={})
    ref = runs[0]
    dom0 = ref["dom"]; rng0 = dom0 & (cls == 4)
    res["cells"] = dict(domain=int(dom0.sum()), range=int(rng0.sum()), window=int(dom0.size))
    res["record_range_mean"] = round(float(zrec[rng0].mean()), 1)
    zi_ref = {}
    for R in runs:
        rep = R["rep"]
        led = rep["tile_ledger"]
        rows = []
        for t in led:
            inv = t.get("iso33")
            mpx = inv["model_px"] if inv else int(t["tile_px"])
            rows.append(dict(tile=t["tile"], tile_px=t["tile_px"], own_px=t["own_px"], model_px=mpx, steps=t["steps"], stopped_at=t["stopped_at"],
                             seconds=t["seconds"], iso_factor=t["iso_factor"], resampled=t["resampled"], iso_mode=t["iso_mode"],
                             iso33=inv, us_per_cell_step=round(1e6 * t["seconds"] / max(1, t["steps"] * mpx), 3)))
        e = dict(wall_s=R["wall_s"], seconds=rep.get("seconds"), tiles=rows, model_px_total=int(sum(r_["model_px"] for r_ in rows)),
                 range_mean_report=rep.get("range_mean_m"), family_bands_vs_earth=rep.get("family_bands_vs_earth"),
                 gates=rep.get("gates"), all_green=rep.get("all_green"), steps=rep.get("steps"))
        dom = R["dom"]; rng = dom & (cls == 4)
        e["final"], zi_f, di, mi = measures(R["z"], dom, rng, dy, dx)
        e["raw"], zi_r, _, _ = measures(R["raw"], dom, rng, dy, dx)
        e["carve_start_minus_raw_range_p50"] = round(float(np.median((R["zs"] - R["raw"])[rng])), 1)
        if R is ref:
            zi_ref = dict(final=zi_f, raw=zi_r, di=di, mi=mi, z=R["z"], rawn=R["raw"])
        else:
            cmp_ = {}
            for k, zi, zn in (("final", zi_f, R["z"]), ("raw", zi_r, R["raw"])):
                s = max(dy, dx)
                a_, b_ = zi_ref[k], zi
                m_ = zi_ref["mi"] & mi
                la, lb = ndimage.gaussian_filter(a_, 10.0 / s), ndimage.gaussian_filter(b_, 10.0 / s)
                ha, hb = a_ - ndimage.gaussian_filter(a_, 6.0 / s), b_ - ndimage.gaussian_filter(b_, 6.0 / s)
                d_ = (zn - zi_ref["z" if k == "final" else "rawn"])[rng & rng0]
                cmp_[k] = dict(lowpass10km_corr_range=round(float(np.corrcoef(la[m_], lb[m_])[0, 1]), 4),
                               lowpass10km_rms_diff_m=round(float(np.sqrt(((la - lb)[m_] ** 2).mean())), 1),
                               highpass6km_rms_ratio=round(float(hb[m_].std() / max(ha[m_].std(), 1e-9)), 3),
                               highpass6km_corr=round(float(np.corrcoef(ha[m_], hb[m_])[0, 1]), 3),
                               diff_native_range_mean_p5_p50_p95=[round(float(d_.mean()), 1)] + [round(float(np.percentile(d_, q_)), 1) for q_ in (5, 50, 95)],
                               diff_native_range_rms=round(float(np.sqrt((d_ ** 2).mean())), 1))
            e["vs_ref"] = cmp_
        res["runs"][R["name"]] = e
    # profiles through the window centre (native cells; km along)
    yc, xc = h // 2, w // 2
    res["profiles"] = dict(ew_row=yc, ns_col=xc, km_per_cell_ew=round(dx, 4), km_per_cell_ns=round(dy, 4))
    for R in runs[1:]:
        for k, arr in (("final", "z"), ("raw", "raw")):
            a_ew, b_ew = ref[arr][yc, :], R[arr][yc, :]
            a_ns, b_ns = ref[arr][:, xc], R[arr][:, xc]
            res["profiles"][f"{R['name']}_{k}"] = dict(ew_corr=round(float(np.corrcoef(a_ew, b_ew)[0, 1]), 3), ew_rms_diff=round(float(np.sqrt(((a_ew - b_ew) ** 2).mean())), 1),
                                                       ns_corr=round(float(np.corrcoef(a_ns, b_ns)[0, 1]), 3), ns_rms_diff=round(float(np.sqrt(((a_ns - b_ns) ** 2).mean())), 1))
    (AG / "logs" / f"{out_name}.compare.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1)[:12000])


if __name__ == "__main__":
    main()
