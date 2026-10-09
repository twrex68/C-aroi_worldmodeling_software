#!/usr/bin/env python3
r"""cearoi_comb_metrics_v1.py -- Worker B, Cëaroi medium update (R120-2/R121): the COMB/ORIENTATION METRIC SUITE.

Defines, on a physical window resampled to ONE isotropic spacing, metrics that separate ARTIFICIAL combs / raster
imprint from LEGITIMATE tectonic parallelism. Every metric is scale-matched (physical km), and every Cëaroi window
is compared to a like-terrain ETOPO window at the SAME spacing. A high score alone is never "unrealistic": the
appalachian_vr / basin_and_range references are REAL parallel terrain and anchor the legitimate end.

Metrics (all on high-pass relief, land only):
  * coherence (p25/p50/p75): structure-tensor coherence of the HP relief. Reused verbatim in spirit from the
    project's texture_coherence_probe.py (2026-09-26). High => any parallel fabric (legit OR comb).
  * axis_lock: share of oriented texture energy within +-AX_TOL deg of the RASTER axes/diagonals (0/45/90/135),
    over the uniform expectation (1 = no imprint). The discriminator: a real fold belt's grain is OBLIQUE to the
    raster, so legit terrain has axis_lock near 1; a D8 comb locks to the raster so axis_lock >> 1.
  * comb_spectral: prominence of the strongest NARROW radial peak in the HP power spectrum, after removing a
    smooth (power-law) trend, within the physical band COMB_LAMBDA_KM. Regularly spaced teeth => a tall narrow
    peak; dendritic terrain => broad spectrum => low prominence. Reports the peak spacing (km) and its angle from
    the raster axes (deg); an artificial comb peaks near 0/90 deg (raster), a fold belt at the strike angle.
  * orient_entropy: Shannon entropy (0..1) of the gradient-orientation histogram, physical frame. Low = one
    dominant direction. Reported for context only (the handoff warns against maximising entropy).

The CLI self-calibrates on the ETOPO windows and prints the reference distribution.  ONLY READS rf1.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ETOPO = RF / "etopo2022_windows_20260924_v1"
sys.path.insert(0, str(SCRIPTS))
import cearoi_metric_v1 as M            # noqa: E402
import cearoi_s12_sheet_geom_v3 as G3   # noqa: E402  (production geometry, as used by the driver and A1's renderer)

# ---- declared metric constants (physical km) ----
ATLAS_S_KM = 0.5           # ONE isotropic display/measurement spacing for every window (model and reference)
FOOTPRINT_KM = 64.0        # the brief's ~64 km measurement window
HP_KM = 6.0                # high-pass cutoff for relief texture
TENSOR_WIN_KM = 8.0        # structure-tensor smoothing window
REL_KM = 10.0              # relief neighbourhood for the rough mask
AX_TOL_DEG = 8.0           # +- tolerance around raster axes/diagonals for axis_lock
COMB_LAMBDA_KM = (1.5, 16.0)   # the physical wavelength band a comb lives in
ETOPO_DY_DEG = 1.0 / 120.0     # ETOPO 2022 is 30 arc-sec
EARTH_KM_PER_DEG = 111.195


def iso_resample(z, dy_km, dx_km, s_km):
    sig = (max(0.0, 0.5 * s_km / dy_km - 0.25), max(0.0, 0.5 * s_km / dx_km - 0.25))
    zf = ndimage.gaussian_filter(z.astype(np.float64), sig) if max(sig) > 0 else z.astype(np.float64)
    return ndimage.zoom(zf, (dy_km / s_km, dx_km / s_km), order=1)


def _hp(z, s_km):
    return z - ndimage.gaussian_filter(z, HP_KM / s_km)


def _rough_mask(z, s_km, rel_min):
    n = max(3, int(round(REL_KM / s_km)))
    rel = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
    m = (z > 0) & (rel >= rel_min)
    b = max(3, int(round(TENSOR_WIN_KM / s_km)))
    m[:b] = m[-b:] = False
    m[:, :b] = m[:, -b:] = False
    return m, rel


def coherence(z, s_km, mask):
    hp = _hp(z, s_km)
    gy, gx = np.gradient(hp)
    w = TENSOR_WIN_KM / s_km
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w)
    jxy = ndimage.gaussian_filter(gx * gy, w)
    tr = jxx + jyy
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(tr, 1e-9)
    if mask.sum() < 150:
        return None
    q = np.percentile(coh[mask], [25, 50, 75])
    return [round(float(v), 3) for v in q]


def axis_lock(z, s_km, mask):
    """Energy within +-AX_TOL of raster 0/45/90/135, over uniform expectation. 1 = no grid imprint."""
    hp = _hp(z, s_km)
    gy, gx = np.gradient(hp)
    w = TENSOR_WIN_KM / s_km
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w)
    jxy = ndimage.gaussian_filter(gx * gy, w)
    lam = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    th = (np.degrees(0.5 * np.arctan2(2 * jxy, jxx - jyy)) + 180.0) % 180.0
    d = np.abs(((th + 22.5) % 45.0) - 22.5)          # distance to nearest multiple of 45 deg
    if mask.sum() < 150:
        return None
    wgt = lam[mask]; near = (d[mask] <= AX_TOL_DEG)
    return round(float((wgt * near).sum() / max(wgt.sum(), 1e-9) / ((2 * AX_TOL_DEG * 4) / 180.0)), 3)


def orient_entropy(z, s_km, mask, nbins=18):
    hp = _hp(z, s_km)
    gy, gx = np.gradient(hp)
    w = TENSOR_WIN_KM / s_km
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w)
    jxy = ndimage.gaussian_filter(gx * gy, w)
    lam = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    th = (np.degrees(0.5 * np.arctan2(2 * jxy, jxx - jyy)) + 180.0) % 180.0
    if mask.sum() < 150:
        return None
    h, _ = np.histogram(th[mask], bins=nbins, range=(0, 180), weights=lam[mask])
    p = h / max(h.sum(), 1e-12)
    p = p[p > 0]
    return round(float(-(p * np.log(p)).sum() / np.log(nbins)), 3)


def comb_spectral(z, s_km, mask):
    """Prominence of the strongest narrow radial peak of the HP power spectrum in COMB_LAMBDA_KM, with its
    spacing (km) and angle from raster (deg). Prominence = peak / smooth-trend at that radius (>1 => a real peak)."""
    hp = _hp(z, s_km).copy()
    if mask.sum() < 200:
        return None
    hp[~mask] = 0.0
    ny, nx = hp.shape
    n = min(ny, nx)
    n -= n % 2
    if n < 48:
        return dict(prominence=None, note="window too small for spectrum (<48 px)")
    hp = hp[:n, :n]
    win = np.outer(np.hanning(n), np.hanning(n))
    F = np.fft.fftshift(np.fft.fft2(hp * win))
    P = (F.real ** 2 + F.imag ** 2)
    cy = cx = n // 2
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(yy - cy, xx - cx)
    # radial frequency (cycles/px) -> wavelength km
    kband_hi = s_km / COMB_LAMBDA_KM[0]      # cycles/px at short wavelength
    kband_lo = s_km / COMB_LAMBDA_KM[1]
    rmax = n / 2.0
    k_per_px = (r / rmax) * 0.5              # 0..0.5 cycles/px
    radial = np.zeros(int(rmax))
    cnt = np.zeros(int(rmax))
    ri = r.astype(int)
    for i in range(int(rmax)):
        sel = ri == i
        if sel.any():
            radial[i] = P[sel].mean()
            cnt[i] = sel.sum()
    kk = (np.arange(int(rmax)) / rmax) * 0.5
    band = (kk >= kband_lo) & (kk <= kband_hi) & (np.arange(int(rmax)) >= 2)
    if band.sum() < 3:
        return dict(prominence=None, note="comb band empty at this spacing")
    # smooth trend (log-log) via heavy median filter
    lr = np.log(np.maximum(radial, 1e-12))
    trend = ndimage.median_filter(lr, size=max(3, int(rmax // 6) | 1))
    resid = np.exp(lr - trend)
    idx = np.argmax(np.where(band, resid, -np.inf))
    prom = float(resid[idx])
    k_pk = kk[idx]
    lam_km = round(float(s_km / k_pk), 2) if k_pk > 0 else None
    # angle of the peak: argmax over the annulus at r=idx
    ann = (ri == idx)
    if ann.sum() > 0:
        Pa = P.copy(); Pa[~ann] = -np.inf
        yj, xj = np.unravel_index(np.argmax(Pa), Pa.shape)
        ang = (np.degrees(np.arctan2(-(yj - cy), (xj - cx)))) % 180.0
        ang_from_axis = round(float(min(abs(((ang + 22.5) % 45.0) - 22.5), 22.5)), 1)
    else:
        ang = None; ang_from_axis = None
    return dict(prominence=round(prom, 3), spacing_km=lam_km, peak_angle_deg=round(float(ang), 1) if ann.sum() else None,
                angle_from_raster_deg=ang_from_axis)


def metrics_on_iso(zi, s_km, rel_min):
    m, rel = _rough_mask(zi, s_km, rel_min)
    if m.sum() < 150:
        # relax once for low-relief families
        m, rel = _rough_mask(zi, s_km, rel_min * 0.5)
    out = dict(rough_share=round(float(m.mean()), 3),
               rel_p50=round(float(np.median(rel[m])), 0) if m.sum() else None,
               n_px=int(m.sum()),
               coherence=coherence(zi, s_km, m),
               axis_lock=axis_lock(zi, s_km, m),
               orient_entropy=orient_entropy(zi, s_km, m),
               comb_spectral=comb_spectral(zi, s_km, m))
    return out


# ---------------- model / etopo window loaders ----------------
_GEO_CACHE = {}

def _geo(slug):
    if slug not in _GEO_CACHE:
        _GEO_CACHE[slug] = G3.sheet_geom(slug)
    return _GEO_CACHE[slug]


def model_step_km(slug, cy, cx, stencil=8):
    """TRUE local cell size (km) of each NATIVE AXIS at (cy,cx), from the production sheet geometry's forward
    mapping. The sheets are rotated/skewed, so a one-row step moves in BOTH lat and lon: the physical row/col
    length is the full great-circle-ish displacement magnitude, not just its latitude component. (Decomposing to
    pure lat/lon badly under-measured Maris: 0.078 km vs the true sqrt(area)=0.49 km.) Robust for anisotropic,
    high-lat and azeq (Polnaria) sheets."""
    geo = _geo(slug)
    h = float(stencil)
    ys = np.array([cy - h, cy + h, cy, cy], np.float64)
    xs = np.array([cx, cx, cx - h, cx + h], np.float64)
    la, lo, _ = geo.forward_cells(ys, xs)
    kmpd = M.KM_PER_DEG
    cl = np.cos(np.radians(float(np.mean(la))))
    def seg(i, j):
        dlat = (la[j] - la[i]) * kmpd
        dlon = (((lo[j] - lo[i] + 180.0) % 360.0) - 180.0) * kmpd * cl
        return float(np.hypot(dlat, dlon))
    dy = seg(0, 1) / (2 * h)      # row axis
    dx = seg(2, 3) / (2 * h)      # col axis
    return float(max(dy, 1e-6)), float(max(dx, 1e-6))


def model_window(heights_path, slug, cy, cx, footprint_km=FOOTPRINT_KM, s_km=None, rel_min=400.0):
    z = np.load(heights_path, mmap_mode="r")
    dy, dx = model_step_km(slug, cy, cx)
    # NEVER UPSAMPLE: measure at the coarser native axis (like the project probe). Upsampling an anisotropic
    # native grid to a finer isotropic one imprints native-axis interpolation stripes and falsely inflates axis_lock.
    if s_km is None:
        s_km = max(dy, dx)
    hy = max(16, int(round(footprint_km / dy / 2)))
    hx = max(16, int(round(footprint_km / dx / 2)))
    y0, y1 = max(0, cy - hy), min(z.shape[0], cy + hy)
    x0, x1 = max(0, cx - hx), min(z.shape[1], cx + hx)
    zc = np.asarray(z[y0:y1, x0:x1], np.float64)
    zi = iso_resample(zc, dy, dx, s_km)
    met = metrics_on_iso(zi, s_km, rel_min)
    met["_native_step_km"] = [round(dy, 3), round(dx, 3)]
    met["_s_km"] = round(float(s_km), 3)
    met["_native_box"] = [int(y0), int(y1), int(x0), int(x1)]
    met["_iso_shape"] = list(zi.shape)
    return met, zi


def etopo_window(name, footprint_km=FOOTPRINT_KM, s_km=ATLAS_S_KM, rel_min=400.0):
    # never upsample the reference below its own native step either
    s_km = max(s_km, ETOPO_DY_DEG * EARTH_KM_PER_DEG)
    p = ETOPO / f"{name}.npz"
    with np.load(p) as d:
        z = d["z"].astype(np.float64); lat = float(np.mean(d["lat"]))
    dy = ETOPO_DY_DEG * EARTH_KM_PER_DEG
    dx = ETOPO_DY_DEG * EARTH_KM_PER_DEG * np.cos(np.radians(lat))
    cy, cx = z.shape[0] // 2, z.shape[1] // 2
    hy = int(round(footprint_km / dy / 2)); hx = int(round(footprint_km / dx / 2))
    y0, y1 = max(0, cy - hy), min(z.shape[0], cy + hy)
    x0, x1 = max(0, cx - hx), min(z.shape[1], cx + hx)
    zc = z[y0:y1, x0:x1]
    zi = iso_resample(zc, dy, dx, s_km)
    met = metrics_on_iso(zi, s_km, rel_min)
    met["_native_step_km"] = [round(dy, 3), round(dx, 3)]
    return met, zi


if __name__ == "__main__":
    # self-calibration on the ETOPO references
    out = {}
    for f in sorted(ETOPO.glob("*.npz")):
        met, _ = etopo_window(f.stem)
        cs = met.get("comb_spectral") or {}
        out[f.stem] = dict(axis_lock=met["axis_lock"], coherence=met["coherence"],
                           orient_entropy=met["orient_entropy"],
                           comb_prom=cs.get("prominence"), comb_lambda=cs.get("spacing_km"),
                           comb_ang_from_raster=cs.get("angle_from_raster_deg"),
                           rough_share=met["rough_share"], rel_p50=met["rel_p50"])
    print(json.dumps(out, indent=1))
