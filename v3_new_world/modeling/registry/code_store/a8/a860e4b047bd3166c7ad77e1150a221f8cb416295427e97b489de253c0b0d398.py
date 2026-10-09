"""agent_G measure library (R104-8): the fjord upland's LEVELS OF DETAIL against Norway ETOPO, at the same sampling.

Every surface (a build crop on its native anisotropic grid, or the Norway ETOPO window resampled to the build's own native
sampling) goes through ONE pipeline:
  native   : the D27/D28 smooth share (5x5 native relief < 10 m) -- the measure of record on the native cells;
  iso 0.5  : the native grid mapped (linear, each row with its own E-W step) to a 0.5 km isotropic grid -> RELIEF BY SCALE
             (max - min in square windows of 2.5 / 5 / 10 / 20 / 40 km);
  iso 2.0  : gaussian prefilter per axis (sigma = 0.5 s / cell - 0.25, the probe's) then mapped to 2.0 km isotropic ->
             the DoG BANDS 2-6 / 6-15 / 15-40 km (F5.band_rms, the anchors' instrument), the 30-km HULL deficit, the smooth
             share at 2 km (5 x 5 = 10 km), the texture COHERENCE (the probe's structure tensor, HP 6 km, window 8 km) over
             rough ground (10-km relief >= 400 m) and over all mask cells.
Norway: ETOPO 2022 30" (59.5-64N, 4.5-10.5E) resampled to the build's native steps (sy, sx) with the anchors' gaussian
prefilter, sea = z <= 0 (fjords included), then treated exactly as a build crop.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
sys.path.insert(0, str(MOD / "scripts" / "_s12_patchers" / "scratch_2026-09-26"))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_f5_metrics_v1 as F5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
import texture_coherence_probe as TP  # noqa: E402

RF = MOD / "intermediates" / "rf1"
BANDS = ((2, 6), (6, 15), (15, 40))
REL_KM = (2.5, 5.0, 10.0, 20.0, 40.0)
KM05, KM2 = 0.5, 2.0
ETOPO_DY = (1.0 / 120.0) * 111.195


def nt_of(slug):
    return G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")


def row_steps(nt, y0, H, xc):
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + cy * (np.arange(H) + y0) + cx * xc
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
    sy = np.hypot(np.asarray(g["gyy"], np.float64), np.asarray(g["gxy"], np.float64))[:, 0]
    sx = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
    return sy, sx


def to_iso(z, sy, sx, kmpx, masks=(), prefilter=False):
    """native (H, W) with N-S step sy (scalar, the median) and per-row E-W steps sx (H,) -> square kmpx pixels.
    Returns z_iso, [mask_iso...], inside (bool: the output pixel maps inside the native row)."""
    H, W = z.shape
    zz = z.astype(np.float64)
    if prefilter:
        sgy = max(0.0, 0.5 * kmpx / sy - 0.25)
        sgx = max(0.0, 0.5 * kmpx / float(np.median(sx)) - 0.25)
        if max(sgy, sgx) > 0:
            zz = ndimage.gaussian_filter(zz, (sgy, sgx), mode="nearest")
    Ho = int(H * sy / kmpx); Wo = int(W * float(sx.max()) / kmpx)
    yo = (np.arange(Ho) + 0.5) * kmpx / sy - 0.5
    sxr = np.interp(yo, np.arange(H), sx)
    xo = (np.arange(Wo)[None, :] - Wo / 2.0 + 0.5) * kmpx / sxr[:, None] + W / 2.0 - 0.5
    yy = np.broadcast_to(yo[:, None], xo.shape)
    inside = (xo >= 0) & (xo <= W - 1) & (yy >= 0) & (yy <= H - 1)
    zi = ndimage.map_coordinates(zz, [yy, xo], order=1, mode="nearest")
    mi = [ndimage.map_coordinates(m.astype(np.float32), [yy, xo], order=0, mode="nearest") > 0.5 for m in masks]
    return zi, mi, inside


def coh_field(z, s):
    hp = z - ndimage.gaussian_filter(z, TP.HP_KM / s)
    gy, gx = np.gradient(hp)
    w = TP.WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    tr = jxx + jyy
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(tr, 1e-9)
    n = max(3, int(round(TP.REL_KM / s)))
    rel10 = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
    return coh, rel10


def surface_values(z, sy, sx, masks, core=None):
    """z native, masks: dict name -> bool native. core: bool native (cells whose values are kept; e.g. a crop's core).
    Returns dict name -> dict of raw value arrays (pooled later)."""
    out = {k: {} for k in masks}
    keep = {k: (m & core if core is not None else m) for k, m in masks.items()}
    r5 = ndimage.maximum_filter(z.astype(np.float64), 5) - ndimage.minimum_filter(z.astype(np.float64), 5)
    for k, m in keep.items():
        out[k]["z_native"] = z[m].astype(np.float64)
        out[k]["smooth5_native"] = (r5[m] < 10.0)
        out[k]["relief5_native"] = r5[m]
    del r5
    names = list(keep)
    # relief by scale, 0.5 km
    z05, m05, ins05 = to_iso(z, sy, sx, KM05, [keep[k] for k in names], prefilter=False)
    for L in REL_KM:
        n = max(2, int(round(L / KM05)))
        rel = ndimage.maximum_filter(z05, n) - ndimage.minimum_filter(z05, n)
        for k, mm in zip(names, m05):
            out[k][f"relief_{L:g}km"] = rel[mm & ins05]
    del z05, m05
    # 2 km: bands, hull, smooth, coherence
    z2, m2, ins2 = to_iso(z, sy, sx, KM2, [keep[k] for k in names], prefilter=True)
    bandv = {}
    for (lo, hi) in BANDS:
        s_lo = max(0.6, lo / KM2 / 4.0); s_hi = max(s_lo * 1.5, hi / KM2 / 4.0)
        bandv[f"{lo}-{hi}km"] = ndimage.gaussian_filter(z2, s_lo) - ndimage.gaussian_filter(z2, s_hi)
    n30 = max(3, int(round(30.0 / KM2)) | 1)
    hull = ndimage.grey_closing(z2, size=(n30, n30)) - z2
    r5_2 = ndimage.maximum_filter(z2, 5) - ndimage.minimum_filter(z2, 5)
    coh, rel10 = coh_field(z2, KM2)
    for k, mm in zip(names, m2):
        mm = mm & ins2
        for bk, bv in bandv.items():
            out[k][f"band_{bk}"] = bv[mm]
        out[k]["hull30"] = hull[mm]
        out[k]["smooth5_2km"] = (r5_2[mm] < 10.0)
        out[k]["coh_all"] = coh[mm]
        out[k]["coh_rough"] = coh[mm & (rel10 >= TP.REL_MIN)]
        out[k]["rough"] = (rel10[mm] >= TP.REL_MIN)
    return out


def pool(parts):
    """list of surface_values outputs -> dict name -> dict key -> concatenated array."""
    res = {}
    for p in parts:
        for k, d in p.items():
            r = res.setdefault(k, {})
            for kk, v in d.items():
                r.setdefault(kk, []).append(np.asarray(v))
    return {k: {kk: np.concatenate(v) if v else np.zeros(0) for kk, v in d.items()} for k, d in res.items()}


def summarize(vals):
    """pooled values -> the table row."""
    def pc(v, q):
        return round(float(np.percentile(v, q)), 1) if v.size else None
    r = dict(px_native=int(vals["smooth5_native"].size))
    r["smooth_share_native_5cell_lt10m"] = round(float(vals["smooth5_native"].mean()), 4) if vals["smooth5_native"].size else None
    r["smooth_share_2km_5cell_lt10m"] = round(float(vals["smooth5_2km"].mean()), 4) if vals["smooth5_2km"].size else None
    r["relief5_native_p50"] = pc(vals["relief5_native"], 50)
    if "z_native" in vals and vals["z_native"].size:
        r["mean_z"] = round(float(vals["z_native"].mean()), 1); r["p99_z"] = pc(vals["z_native"], 99)
    for L in REL_KM:
        v = vals[f"relief_{L:g}km"]
        r[f"relief_{L:g}km_p50"] = pc(v, 50); r[f"relief_{L:g}km_p90"] = pc(v, 90)
    for (lo, hi) in BANDS:
        v = vals[f"band_{lo}-{hi}km"]
        r[f"band_{lo}-{hi}km_rms"] = round(float(v.std()), 1) if v.size else None
    r["hull30_mean"] = round(float(vals["hull30"].mean()), 1) if vals["hull30"].size else None
    r["rough_share"] = round(float(vals["rough"].mean()), 3) if vals["rough"].size else None
    r["coh_rough_p50"] = round(float(np.median(vals["coh_rough"])), 3) if vals["coh_rough"].size > 200 else None
    r["coh_all_p50"] = round(float(np.median(vals["coh_all"])), 3) if vals["coh_all"].size else None
    return r


def norway_native(sy, sx):
    """Norway ETOPO at the build's native steps (sy N-S, sx E-W km), the anchors' prefilter; sea (z <= 0) -> 0."""
    e = np.load(RF / "etopo2022_windows_20260924_v1" / "norway_fjords.npz")
    z0 = e["z"].astype(np.float64); latc = float(np.mean(e["lat"]))
    ns = ETOPO_DY; ew = ns * np.cos(np.radians(latc))
    zz = ndimage.gaussian_filter(z0, (max(0.0, 0.5 * sy / ns), max(0.0, 0.5 * sx / ew)))
    z = ndimage.zoom(zz, (ns / sy, ew / sx), order=1)
    land = z > 0
    z = np.maximum(z, 0.0)
    if e["lat"][0] < e["lat"][-1]:      # north up
        z = z[::-1]; land = land[::-1]
    return z, land


def norway_masks(z, land, sy, sx, margin_km=30.0, dsea_km=30.0):
    H, W = z.shape
    dsea = ndimage.distance_transform_edt(land, sampling=(sy, sx))
    edge = np.ones((H, W), bool); edge[1:-1, 1:-1] = False
    dedge = ndimage.distance_transform_edt(~edge, sampling=(sy, sx))
    ok = land & (dedge >= margin_km)
    return dict(interior=ok & (dsea >= dsea_km), coast=ok & (dsea < dsea_km))
