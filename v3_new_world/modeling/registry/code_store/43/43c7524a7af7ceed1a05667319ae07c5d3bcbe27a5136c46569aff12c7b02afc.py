"""agent_E scratch (ADQ-131 calibration evidence, untracked): measures of the Stage D window runs over the window's target
region cells (the run's domain & upl_type 2 & upl_group == the region's group) and its hill cells (cls 6).

    python measure.py <w1|w2|w3> <run> [<run> ...]          (runs under agent_E/runs/; writes runs/measures_<w>.json)

- mean_rel_err = |mean(z) - mean(upl_mean)| / mean(upl_mean); e99 = p99 of (z - upl_mean) / (upl_peak - upl_mean) over the
  cells above upl_mean (the driver's own definitions, v21).
- within5_ceiling: the driver's ceiling (report region_kinds_v25 final; v24: upland_peak_fit_v21 final group row, cells only).
- relief5 = 5x5 max - min (m), final and record; smooth = relief5 < 10 m (smooth remnants).
- HI = the local hypsometric integral (z - min) / (max - min) over 11 x 11 cells (~20 km); flat_top = HI >= 0.8 and
  relief5 < 20 m (high flat remnants: the plateau surface between canyons).
- drainage density = the model's channels (the engine's own epsilon fill + steepest D8 + accumulation on the surface,
  channel = accumulated area >= the field's acc_crit_km2, 12 km2 here), km of channel per km2, over the region cells
  more than 10 cells from the window edge (the window edge is an outlet).
- texture: the S12 texture-coherence probe (scratch_2026-09-26/texture_coherence_probe.py) on the whole window
  (its own mask: 10-km relief >= 400 m), and the same statistic restricted to the region cells at 400 m and at 150 m
  (hill country rarely has 400 m of 10-km relief); ETOPO anchors at the build spacing for both thresholds.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
sys.path.insert(0, str(MOD / "scripts" / "_s12_patchers" / "scratch_2026-09-26"))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
import texture_coherence_probe as TC  # noqa: E402

RF = MOD / "intermediates" / "rf1"
RUNS = HERE / "runs"
SLUG = "lp"
WINDOWS = {
    "w1": dict(y0=1942, x0=1554, h=400, w=400, group=40004, region="LP-5", kind="hill and valley"),
    "w2": dict(y0=3276, x0=3630, h=400, w=400, group=40008, region="LP-8", kind="raised plateau"),
    "w3": dict(y0=2256, x0=5964, h=400, w=400, group=40006, region="LP-2", kind="raised ridge and hill"),
}


def rel5(z):
    return ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)


def hyps(z, n=11):
    mx = ndimage.maximum_filter(z, n); mn = ndimage.minimum_filter(z, n)
    return (z - mn) / np.maximum(mx - mn, 1.0)


def pct(a, qs=(10, 50, 90), nd=1):
    return [round(float(np.percentile(a, q)), nd) for q in qs]


def geom_window(y0, x0, h, w):
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + np.add.outer(cy * np.arange(y0, y0 + h, dtype=np.float64), cx * np.arange(x0, x0 + w, dtype=np.float64))
    return E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)


def drainage_density(z, seeds, geom, acc_crit, mask):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    myy, mxy, myx, mxx = float(gyy.mean()), float(gxy.mean()), float(gyx.mean()), float(gxx.mean())
    dfac = np.empty(8, np.float64); base = np.hypot(myy, mxy)
    for d in range(8):
        dy, dx = int(E5.D8_DY[d]), int(E5.D8_DX[d])
        dfac[d] = np.hypot(dy * myy + dx * myx, dy * mxy + dx * mxx) / max(base, 1e-12)
    zf = E5.fill_epsilon(np.ascontiguousarray(z, np.float64), np.ascontiguousarray(seeds), 1e-4, dfac, False)
    recv, dist_m = E5.steepest_receivers(zf, np.ascontiguousarray(seeds).ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, area, acc)
    ch = (acc >= acc_crit.ravel()) & mask.ravel() & (recv >= 0)
    return round(float(dist_m[ch].astype(np.float64).sum() / 1000.0 / area[mask.ravel()].sum()), 4), round(float(ch.sum() / mask.sum()), 4)


def coherence_masked(zc, reg, gyy, gxx, rel_min):
    """The probe's coherence statistic (isotropic grid at the build spacing) over rough REGION cells only."""
    s = max(gxx, gyy)
    zi = TC.iso_resample(zc, gyy, gxx, s)
    ri = ndimage.zoom(reg.astype(np.float32), (gyy / s, gxx / s), order=0) > 0.5
    ri = ri[:zi.shape[0], :zi.shape[1]]
    hp = zi - ndimage.gaussian_filter(zi, TC.HP_KM / s)
    gy, gx = np.gradient(hp)
    w = TC.WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    n = max(3, int(round(TC.REL_KM / s)))
    rel = ndimage.maximum_filter(zi, n) - ndimage.minimum_filter(zi, n)
    m = ri & (rel >= rel_min)
    b = max(3, int(round(TC.WIN_KM / s)))
    m[:b] = m[-b:] = False; m[:, :b] = m[:, -b:] = False
    if m.sum() < 200:
        return dict(px=int(m.sum()))
    q = np.percentile(coh[m], [25, 50, 75])
    return dict(px=int(m.sum()), coh_p25=round(float(q[0]), 3), coh_p50=round(float(q[1]), 3), coh_p75=round(float(q[2]), 3),
                rel10_p50=round(float(np.median(rel[m])), 0))


def etopo_refs(s):
    out = {}
    for rm in (400.0, 150.0):
        TC.REL_MIN = rm
        out[str(int(rm))] = TC.etopo(s)
    TC.REL_MIN = 400.0
    return out


def main():
    wn = sys.argv[1]; names = sys.argv[2:]
    Wd = WINDOWS[wn]
    y0, x0, h, w = Wd["y0"], Wd["x0"], Wd["h"], Wd["w"]
    s = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / "uplift_field_20260926_v6_lp" / f"{SLUG}_uplift_field.npz")
    tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]; ut = F["upl_type"][s]
    accf = F["acc_crit_km2"][s].astype(np.float64)
    P = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_partition.npz")
    cls = P["cls"][s]
    zr = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
    geom = geom_window(y0, x0, h, w)
    gyy = float(np.asarray(geom["gyy"]).mean()); gxx = float(np.asarray(geom["gxx"]).mean())
    seeds = np.isin(cls, (0, 1, 2)); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
    inner = np.zeros((h, w), bool); inner[10:-10, 10:-10] = True
    walls = {}
    wt = RUNS / "walltimes.txt"
    if wt.exists():
        for ln in wt.read_text(encoding="utf-8").splitlines():
            p_ = ln.split()
            if len(p_) >= 5 and p_[1] == "exit":
                walls[p_[0]] = int(p_[4])
    res = dict(window=[y0, x0, h, w], region=Wd["region"], kind=Wd["kind"], group=Wd["group"], km_px_y_x=[round(gyy, 3), round(gxx, 3)], runs={})
    # the record as a pseudo-run
    series = [("record", zr, None, None, None)]
    for nm in names:
        d = RUNS / nm
        rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
        series.append((nm, np.load(d / f"{SLUG}_lem.npy").astype(np.float64), np.load(d / f"{SLUG}_lem_domain.npy"),
                       np.load(d / f"{SLUG}_lem_raw.npy").astype(np.float64), rep))
    dom0 = series[1][2] if len(series) > 1 else np.ones((h, w), bool)
    reg = dom0 & (ut == 2) & (ug == Wd["group"])
    rh = reg & (cls == 6)
    ro = rel5(zr)
    s_iso = None
    for nm, z, dom, raw, rep in series:
        r5 = rel5(z); hi = hyps(z)
        row = dict(region_px=int(reg.sum()), region_hill_px=int(rh.sum()))
        for lab, m in (("cells", reg), ("hills", rh)):
            mg = np.maximum(tp - tm, 1e-3); ab = m & (z > tm)
            row[lab] = dict(mean_m=round(float(z[m].mean()), 1), target_mean_m=round(float(tm[m].mean()), 1),
                            mean_rel_err=round(abs(float(z[m].mean()) - float(tm[m].mean())) / float(tm[m].mean()), 4),
                            e99=round(float(np.percentile(((z - tm) / mg)[ab], 99)), 3) if ab.any() else None,
                            within5_field_peak=round(float((z[m] >= tp[m] - 5.0).mean()), 4),
                            relief5_p10_p50_p90=pct(r5[m]), smooth_lt10m=round(float((r5[m] < 10.0).mean()), 4),
                            hi_p50=round(float(np.median(hi[m])), 3), flat_top=round(float(((hi[m] >= 0.8) & (r5[m] < 20.0)).mean()), 4),
                            minus_record_p10_p50_p90=pct((z - zr)[m]))
        row["record_relief5_cells_p10_p50_p90"] = pct(ro[reg]); row["record_relief5_hills_p10_p50_p90"] = pct(ro[rh])
        row["drainage_density_km_per_km2"], row["channel_cell_share"] = drainage_density(z, seeds, geom, accf, reg & inner)
        if rep is not None:
            row["seconds"] = rep["seconds"]; row["wall_s"] = walls.get(nm)
            rk = rep.get("region_kinds_v25")
            if rk:
                rr = [r_ for r_ in rk["regions"] if r_["group"] == Wd["group"]][0]
                row["kind_setting"] = dict(q0=rr["q0"], T_myr=rr["T_myr"], time_factor=rr["time_factor"], px=rr["px"], px_non_default=rr["px_non_default"])
                row["driver_final"] = rr.get("final")
                row["cells"]["within5_ceiling"] = rr["final"]["cells"]["within5_ceiling"]
                if "hills" in rr["final"]:
                    row["hills"]["within5_ceiling"] = rr["final"]["hills"]["within5_ceiling"]
            else:
                g_ = [g for g in rep["upland_peak_fit_v21"]["final"]["groups"] if g["group"] == Wd["group"]]
                if g_:
                    row["cells"]["within5_ceiling"] = g_[0]["within5_ceiling"]
            ut12 = rep.get("upland_transient_v12") or {}
            row["carve"] = rep.get("upland_carve_v12")
            row["upland_fit_scale_p10_p50_p90"] = ((rep.get("uplands_v10") or {}).get("lone_cluster") or {}).get("scale_p10_p50_p90")
            row["raw_region_mean_m"] = round(float(raw[reg].mean()), 1)
            row["raw_region_relief5_p50"] = round(float(np.median(rel5(raw)[reg])), 1)
        # texture: the probe unmodified (whole window, 10-km relief >= 400 m), then restricted to the region cells
        tmp = HERE / "runs" / f"_probe_{wn}_{nm}.npy"
        np.save(tmp, z.astype(np.float32))
        b, s_iso = TC.build_crops(str(tmp), SLUG, [("win", y0 + h // 2, x0 + w // 2)], size=min(h, w), origin=(y0, x0))
        tmp.unlink()
        row["texture_probe_window"] = b["win"]
        row["texture_region_400"] = coherence_masked(z, reg, gyy, gxx, 400.0)
        row["texture_region_150"] = coherence_masked(z, reg, gyy, gxx, 150.0)
        res["runs"][nm] = row
        print(nm, "done", flush=True)
    res["etopo_at_build_spacing_km"] = round(s_iso, 3)
    res["etopo"] = etopo_refs(s_iso)
    (RUNS / f"measures_{wn}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    hdr = ("run", "q0", "T", "rel_err", "e99", "w5ceil", "w5ceil_h", "r5_p10/50/90", "r5h_p50", "smooth", "HI50", "flat_top", "dd", "coh50_150", "wall_s")
    print(" | ".join(hdr))
    for nm, row in res["runs"].items():
        ks = row.get("kind_setting") or {}
        c = row["cells"]; hh = row["hills"]
        print(" | ".join(str(v) for v in (nm, ks.get("q0"), ks.get("T_myr"), c["mean_rel_err"], c["e99"], c.get("within5_ceiling"), hh.get("within5_ceiling"),
                                           c["relief5_p10_p50_p90"], hh["relief5_p10_p50_p90"][1], c["smooth_lt10m"], c["hi_p50"], c["flat_top"],
                                           row["drainage_density_km_per_km2"], row["texture_region_150"].get("coh_p50"), row.get("wall_s"))))


if __name__ == "__main__":
    main()
