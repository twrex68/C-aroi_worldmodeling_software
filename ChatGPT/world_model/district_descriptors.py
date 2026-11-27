"""district_descriptors: morphology descriptors a district carver consumes.

REUSE CHECK: integrate Claude's retained study with reference_use's qualified
support boundary. The predecessor code and measurements remain in cdc12 and
descriptor_integration_checkpoint_20261112. This module never generates or
alters terrain and reads no world profile.

Contract: ChatGPT/world_model/DISTRICT_CARVER_INPUT_CONTRACT_2026-11-12.md.

All descriptors are measured on a common analysis spacing (default 50 m, the
11 November global land target) built by exact block means of the source grid.
Units are stated in each descriptor name. Masks select which cells are
measured. Every window and segment is complete. Flow routing uses eligible
cells only, so its drainage quantities are truncated-mask diagnostics, never
complete-catchment targets. Missing complete-window support remains missing.
"""

from __future__ import annotations

import heapq
import math

import numpy as np
from scipy import ndimage
from .reference_use import _comparison_support, _span_mask

try:  # numba is pinned in requirements-ci.txt and the project environment
    from numba import njit
except ImportError:  # pragma: no cover - exercised only without numba
    def njit(*args, **kwargs):
        if args and callable(args[0]):
            return args[0]
        return lambda f: f


SCHEMA = "district-descriptors-v3"

# Pre-registered stability floors (absolute units) so near-zero descriptors do
# not inflate relative split-half differences. Fixed before any Earth run.
FLOORS = {
    "slope_p50_deg": 0.2,
    "slope_p90_deg": 0.2,
    "relief_1km_m": 2.0,
    "relief_4km_m": 2.0,
    "hypsometric_4km": 0.05,
    "spectral_beta": 0.2,
    "drainage_density_0p1_km_per_km2": 0.05,
    "drainage_density_1_km_per_km2": 0.05,
    "depression_fraction": 0.01,
    "laplacian_iqr_per_km": 0.5,
    "anisotropy": 0.05,
    "slope_area_theta": 0.1,
}

# Core descriptors the minimal carver must condition on (contract section 3).
CORE = (
    "slope_p50_deg",
    "slope_p90_deg",
    "relief_1km_m",
    "relief_4km_m",
    "spectral_beta",
    "drainage_density_0p1_km_per_km2",
    "drainage_density_1_km_per_km2",
)
STABILITY_LIMIT = 0.25

# Version 2 (contract section 8, pre-registered): mask-robust forms.
FLOORS_V2 = {
    "slope_p50_deg": 0.2,
    "slope_p90_deg": 0.2,
    "relief_1km_mw_m": 2.0,
    "relief_4km_mw_m": 2.0,
    "hypsometric_4km_mw": 0.05,
    "structure_hurst": 0.05,
    "drainage_density_0p1_km_per_km2": 0.05,
    "drainage_density_1_km_per_km2": 0.05,
    "depression_fraction": 0.01,
    "laplacian_iqr_per_km": 0.5,
    "anisotropy": 0.05,
    "slope_area_theta": 0.1,
}
CORE_V2 = (
    "slope_p50_deg",
    "slope_p90_deg",
    "relief_1km_mw_m",
    "relief_4km_mw_m",
    "structure_hurst",
    "drainage_density_0p1_km_per_km2",
    "drainage_density_1_km_per_km2",
)
MW_WINDOWS = ((1000.0, 250.0), (4000.0, 1000.0))   # window size, centre stride (m)
MW_MIN_COVERAGE = 1.0
HURST_LAGS_M = (100.0, 200.0, 400.0, 800.0, 1600.0)
CONDITIONING_KEYS = ("slope_p50_deg", "slope_p90_deg", "relief_1km_mw_m",
                     "relief_4km_mw_m", "hypsometric_4km_mw", "structure_hurst")
ROUTING_DIAGNOSTICS = ("drainage_density_0p1_km_per_km2", "drainage_density_1_km_per_km2",
                       "depression_fraction", "slope_area_theta", "slope_area_ks", "slope_area_bins")


# ---------------------------------------------------------------- resampling

def block_mean(height, mask, factor):
    """Exact factor x factor block means. A block is valid only when every
    source cell is finite; it is in-mask only when every source cell is."""
    h = np.asarray(height, dtype=np.float64)
    m = np.asarray(mask)
    if h.ndim != 2 or h.shape != m.shape or m.dtype != bool:
        raise ValueError("matching two-dimensional heights and boolean mask required")
    if type(factor) is not int or factor < 1:
        raise ValueError("positive integer block factor required")
    if not np.isfinite(h[m]).all():
        raise ValueError("nonfinite eligible observation")
    if factor == 1:
        valid = np.isfinite(h)
        return np.where(valid, h, np.nan), m & valid, valid
    ny, nx = (h.shape[0] // factor) * factor, (h.shape[1] // factor) * factor
    h = h[:ny, :nx].reshape(ny // factor, factor, nx // factor, factor)
    m = m[:ny, :nx].reshape(ny // factor, factor, nx // factor, factor)
    finite = np.isfinite(h)
    valid = finite.all(axis=(1, 3))
    with np.errstate(invalid="ignore"):
        mean = np.where(finite, h, 0.0).sum(axis=(1, 3)) / (factor * factor)
    mean = np.where(valid, mean, np.nan)
    inmask = m.all(axis=(1, 3)) & valid
    return mean, inmask, valid


# ---------------------------------------------------------------- routing

_DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], dtype=np.int64)
_DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], dtype=np.int64)


@njit(cache=False)
def _priority_flood(z, valid, eps):
    ny, nx = z.shape
    out = np.full((ny, nx), np.nan)
    closed = np.zeros((ny, nx), dtype=np.bool_)
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(ny):
        for j in range(nx):
            if not valid[i, j]:
                continue
            edge = i == 0 or j == 0 or i == ny - 1 or j == nx - 1
            if not edge:
                for k in range(8):
                    if not valid[i + _DY[k], j + _DX[k]]:
                        edge = True
                        break
            if edge:
                out[i, j] = z[i, j]
                closed[i, j] = True
                heapq.heappush(heap, (z[i, j], np.int64(i * nx + j)))
    while len(heap) > 0:
        h, idx = heapq.heappop(heap)
        i = idx // nx
        j = idx - i * nx
        for k in range(8):
            a = i + _DY[k]
            b = j + _DX[k]
            if a < 0 or b < 0 or a >= ny or b >= nx:
                continue
            if closed[a, b] or not valid[a, b]:
                continue
            closed[a, b] = True
            v = z[a, b]
            if v < h + eps:
                v = h + eps
            out[a, b] = v
            heapq.heappush(heap, (v, np.int64(a * nx + b)))
    return out


@njit(cache=False)
def _d8_receivers(f, valid, spacing):
    ny, nx = f.shape
    rec = np.full(ny * nx, -1, dtype=np.int64)
    dist = np.zeros(ny * nx)
    diag = spacing * math.sqrt(2.0)
    for i in range(ny):
        for j in range(nx):
            if not valid[i, j]:
                continue
            best = 0.0
            for k in range(8):
                a = i + _DY[k]
                b = j + _DX[k]
                if a < 0 or b < 0 or a >= ny or b >= nx or not valid[a, b]:
                    continue
                d = diag if (_DY[k] != 0 and _DX[k] != 0) else spacing
                s = (f[i, j] - f[a, b]) / d
                if s > best:
                    best = s
                    rec[i * nx + j] = a * nx + b
                    dist[i * nx + j] = d
    return rec, dist


@njit(cache=False)
def _accumulate(order, rec, cell_area):
    acc = np.full(rec.shape[0], cell_area)
    for t in range(order.shape[0]):
        c = order[t]
        r = rec[c]
        if r >= 0:
            acc[r] += acc[c]
    return acc


def route(height, valid, spacing):
    """Drainable surface, D8 receivers, step lengths and contributing area (m2).
    Cells on the frame or valid-domain edge are outlets."""
    z = np.where(valid, height, 0.0).astype(np.float64)
    v = np.ascontiguousarray(valid, dtype=np.bool_)
    filled0 = _priority_flood(z, v, 0.0)
    routed = _priority_flood(z, v, 1e-4)
    rec, dist = _d8_receivers(np.where(v, routed, np.inf), v, float(spacing))
    flat = np.where(v.ravel(), routed.ravel(), -np.inf)
    order = np.argsort(-flat, kind="stable").astype(np.int64)
    order = order[v.ravel()[order]]
    acc = _accumulate(order, rec, float(spacing) ** 2)
    acc[~v.ravel()] = 0.0
    shape = height.shape
    return dict(filled=filled0, rec=rec.reshape(shape), dist=dist.reshape(shape),
                area=acc.reshape(shape))


# ---------------------------------------------------------------- measures

def _slope_fields(h, spacing):
    gy, gx = np.gradient(h, spacing)
    return gx, -gy


def _inner(mask, r=1):
    return ndimage.minimum_filter(mask, size=2 * r + 1, mode="constant", cval=0)


def _blocks(h, mask, b):
    ny, nx = h.shape[0] // b, h.shape[1] // b
    if ny == 0 or nx == 0:
        return np.zeros((0, b * b)), np.zeros((0, 2)), np.zeros(0, dtype=bool)
    hb = h[:ny * b, :nx * b].reshape(ny, b, nx, b).transpose(0, 2, 1, 3).reshape(ny * nx, b * b)
    mb = mask[:ny * b, :nx * b].reshape(ny, b, nx, b).transpose(0, 2, 1, 3).reshape(ny * nx, b * b)
    full = mb.all(axis=1)
    ii, jj = np.meshgrid(np.arange(ny) * b + b / 2.0 - 0.5, np.arange(nx) * b + b / 2.0 - 0.5, indexing="ij")
    centres = np.stack([ii.ravel(), jj.ravel()], axis=1)
    return hb[full], centres[full], full


def _spectrum(tiles, spacing, lam_min, lam_max):
    n = tiles.shape[1]
    win = np.outer(np.hanning(n), np.hanning(n))
    yy, xx = np.mgrid[0:n, 0:n]
    a = np.stack([np.ones(n * n), yy.ravel(), xx.ravel()], axis=1)
    k = np.fft.fftfreq(n, d=spacing)
    kr = np.sqrt(k[:, None] ** 2 + k[None, :] ** 2)
    edges = np.logspace(np.log10(1.0 / lam_max), np.log10(1.0 / lam_min), 13)
    logp = []
    for t in tiles:
        coef, *_ = np.linalg.lstsq(a, t.ravel(), rcond=None)
        d = t - (a @ coef).reshape(n, n)
        p = np.abs(np.fft.fft2(d * win)) ** 2
        row = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            sel = (kr >= lo) & (kr < hi)
            row.append(np.log(p[sel].mean()) if sel.any() else np.nan)
        logp.append(row)
    centres = np.sqrt(edges[:-1] * edges[1:])
    mean = np.nanmean(np.array(logp), axis=0)
    ok = np.isfinite(mean)
    if ok.sum() < 4:
        return None
    slope = np.polyfit(np.log(centres[ok]), mean[ok], 1)[0]
    return float(-slope)


def _nanq(x, q):
    x = np.asarray(x, dtype=np.float64)
    x = x[np.isfinite(x)]
    return float(np.quantile(x, q)) if x.size else None


class FrameMeasure:
    """All per-cell and per-block quantities of one frame at analysis spacing,
    kept so any subset of the mask (full, halves) can be summarized.

    Low-level manufactured-surface interface. Ground models enter through
    reference_measures; screened surface models use level_plain_scalars, which
    exports only the four authorised level-plain measurements.
    Halves assign windows by centre and pairs by start; all physical support
    still stays in the same eligible role, including across a split axis.
    """

    def __init__(self, height, mask, transform, spacing=50.0, relief_blocks_m=(1000.0, 4000.0),
                 spectral_tile=96, smooth_sigma_m=2000.0):
        t = [float(v) for v in transform]
        if len(t) not in (6, 9) or not np.isfinite(t).all() or t[0] <= 0 or t[4] >= 0 or t[1] != 0 or t[3] != 0 or abs(t[0] + t[4]) > 1e-9:
            raise ValueError("north-up square-cell transform required")
        if not np.isfinite(spacing) or spacing <= 0 or spacing > 50:
            raise ValueError("positive analysis spacing at most 50 m required")
        src = abs(t[0])
        factor = int(round(spacing / src))
        if factor < 1 or abs(factor * src - spacing) > 1e-6:
            raise ValueError("analysis spacing must be an integer multiple of the source spacing")
        h, m, valid = block_mean(height, mask, factor)
        if min(h.shape) < 2 or not m.any():
            raise ValueError("nonempty measurable support required")
        # No excluded finite height may influence any later operation.
        valid = m
        h = np.where(m, h, np.nan)
        self.spacing = float(spacing)
        self.h, self.mask, self.valid = h, m, valid
        self.x0, self.y0 = t[2], t[5]
        ny, nx = h.shape
        self.east = self.x0 + (np.arange(nx) + 0.5) * spacing
        self.north = self.y0 - (np.arange(ny) + 0.5) * spacing
        self.cell_km2 = spacing * spacing / 1e6

        gx, gy = _slope_fields(np.where(valid, h, np.nan), spacing)
        self.slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
        self.slope_ok = _inner(m) & np.isfinite(self.slope_deg)
        lap = ndimage.laplace(np.where(valid, h, 0.0)) / spacing ** 2 * 1000.0  # 1/km
        self.lap = lap
        # high-pass gradient for orientation: remove the regional tilt
        sig = smooth_sigma_m / spacing
        w = ndimage.gaussian_filter(valid.astype(float), sig)
        s = ndimage.gaussian_filter(np.where(valid, h, 0.0), sig)
        with np.errstate(invalid="ignore", divide="ignore"):
            hp = np.where(valid & (w > 0.5), h - s / w, np.nan)
        hx, hy = _slope_fields(hp, spacing)
        orientation_ok = _inner(m, int(math.ceil(4 * sig)) + 1)
        self.hx = np.where(orientation_ok, hx, np.nan)
        self.hy = np.where(orientation_ok, hy, np.nan)

        self.blocks = {}
        for bm in relief_blocks_m:
            b = int(round(bm / spacing))
            vals, centres, _ = _blocks(h, m, b)
            self.blocks[bm] = (vals, centres)
        b = int(spectral_tile)
        vals, centres, _ = _blocks(h, m, b)
        self.spec_tiles = (vals.reshape(-1, b, b), centres)

        # Complete support, not the predecessor's 75-percent coverage rule.
        mf = m.astype(np.float64)
        self.mw = {}
        for bm, stride_m in MW_WINDOWS:
            w = int(round(bm / spacing)) + 1
            st = max(1, int(round(stride_m / spacing)))
            cov = ndimage.uniform_filter(mf, size=w, mode="constant", cval=0.0)
            hmax = ndimage.maximum_filter(np.where(m, h, -np.inf), size=w, mode="constant", cval=-np.inf)
            hmin = ndimage.minimum_filter(np.where(m, h, np.inf), size=w, mode="constant", cval=np.inf)
            hmean = ndimage.uniform_filter(np.where(m, h, 0.0), size=w, mode="constant", cval=0.0)
            grid = np.zeros_like(m)
            grid[::st, ::st] = True
            centre = grid & _inner(m, w // 2)
            with np.errstate(invalid="ignore", divide="ignore"):
                relief = np.where(centre, hmax - hmin, np.nan)
                mean = hmean / np.where(cov > 0, cov, 1.0)
                hi = np.where(centre & (relief > 0), (mean - hmin) / relief, np.nan)
            self.mw[bm] = (centre, relief, hi)

        # v2: structure function on the plane-detrended core
        self.incr = {}
        if m.sum() >= 3:
            ii, jj = np.nonzero(m)
            a_ = np.stack([np.ones(ii.size), ii, jj], axis=1).astype(np.float64)
            coef, *_ = np.linalg.lstsq(a_, h[m], rcond=None)
            yy, xx = np.mgrid[0:ny, 0:nx]
            hd = np.where(m, h - (coef[0] + coef[1] * yy + coef[2] * xx), np.nan)
            for lag_m in HURST_LAGS_M:
                L = int(round(lag_m / spacing))
                if L < 1 or L >= min(ny, nx):
                    continue
                sx = np.full((ny, nx), np.nan)
                sy = np.full((ny, nx), np.nan)
                px = _span_mask(m, L, 1)
                sx[:, :-L] = np.where(px, (hd[:, L:] - hd[:, :-L]) ** 2, np.nan)
                py = _span_mask(m, L, 0)
                sy[:-L, :] = np.where(py, (hd[L:, :] - hd[:-L, :]) ** 2, np.nan)
                self.incr[lag_m] = (sx, sy)

        r = route(h, valid, spacing)
        self.routing_edge = m & ~_inner(m)
        self.depression = (r["filled"] - np.where(valid, h, np.nan)) > 0.5
        self.area_m2 = r["area"]
        self.step = r["dist"]
        rec = r["rec"].ravel()
        zr = np.full(rec.shape, np.nan)
        hz = np.where(valid, h, np.nan).ravel()
        ok = rec >= 0
        zr[ok] = hz[rec[ok]]
        with np.errstate(invalid="ignore", divide="ignore"):
            self.chan_slope = ((hz - zr) / np.where(r["dist"].ravel() > 0, r["dist"].ravel(), np.nan)).reshape(h.shape)

    def _block_sel(self, cells):
        sel = {}
        for key, (_, centres) in list(self.blocks.items()) + [("spec", self.spec_tiles)]:
            if len(centres) == 0:
                sel[key] = np.zeros(0, dtype=bool)
                continue
            ii = np.clip(np.round(centres[:, 0]).astype(int), 0, cells.shape[0] - 1)
            jj = np.clip(np.round(centres[:, 1]).astype(int), 0, cells.shape[1] - 1)
            sel[key] = cells[ii, jj]
        return sel


def summarize_frames(measures, selections):
    """Pool frames. selections: list of boolean cell arrays aligned to measures."""
    slopes, laps, hx, hy, dep, cells_km2 = [], [], [], [], [], 0.0
    blocks = {}
    spec = []
    chan_len = {0.1: 0.0, 1.0: 0.0}
    sa_a, sa_s = [], []
    mw = {bm: ([], []) for bm, _ in MW_WINDOWS}
    incr = {}
    routing_edge_cells = 0
    for fm, sel in zip(measures, selections):
        c = sel & fm.mask
        cells_km2 += c.sum() * fm.cell_km2
        routing_edge_cells += int((c & fm.routing_edge).sum())
        for bm, (centre, relief, hi) in fm.mw.items():
            k = centre & c
            mw[bm][0].append(relief[k])
            mw[bm][1].append(hi[k])
        for lag, (sx, sy) in fm.incr.items():
            vals = np.concatenate([sx[c], sy[c]])
            vals = vals[np.isfinite(vals)]
            s, n = incr.get(lag, (0.0, 0))
            incr[lag] = (s + float(vals.sum()), n + int(vals.size))
        so = c & fm.slope_ok
        slopes.append(fm.slope_deg[so])
        laps.append(fm.lap[so])
        okh = so & np.isfinite(fm.hx) & np.isfinite(fm.hy)
        hx.append(fm.hx[okh])
        hy.append(fm.hy[okh])
        dep.append(fm.depression[c])
        bsel = fm._block_sel(c)
        for bm, (vals, _) in fm.blocks.items():
            blocks.setdefault(bm, []).append(vals[bsel[bm]])
        spec.append(fm.spec_tiles[0][bsel["spec"]])
        akm2 = fm.area_m2 / 1e6
        for thr in chan_len:
            ch = c & (akm2 >= thr)
            chan_len[thr] += fm.step[ch].sum() / 1000.0
        big = c & (akm2 >= 1.0) & np.isfinite(fm.chan_slope) & (fm.chan_slope > 0)
        sa_a.append(akm2[big])
        sa_s.append(fm.chan_slope[big])

    slopes = np.concatenate(slopes) if slopes else np.zeros(0)
    laps = np.concatenate(laps) if laps else np.zeros(0)
    out = dict(area_km2=float(cells_km2), slope_cells=int(slopes.size),
               routing_edge_cells=routing_edge_cells)
    out["slope_p50_deg"] = _nanq(slopes, 0.5)
    out["slope_p90_deg"] = _nanq(slopes, 0.9)
    for bm, key in ((1000.0, "relief_1km_m"), (4000.0, "relief_4km_m")):
        v = np.concatenate(blocks.get(bm, [np.zeros((0, 1))]), axis=0)
        out[key.replace("_m", "_blocks")] = int(v.shape[0])
        out[key] = float(np.median(v.max(axis=1) - v.min(axis=1))) if v.shape[0] >= 3 else None
        if bm == 4000.0:
            if v.shape[0] >= 3:
                rng = v.max(axis=1) - v.min(axis=1)
                hi = np.where(rng > 0, (v.mean(axis=1) - v.min(axis=1)) / np.where(rng > 0, rng, 1), np.nan)
                out["hypsometric_4km"] = _nanq(hi, 0.5)
            else:
                out["hypsometric_4km"] = None
    tiles = np.concatenate(spec, axis=0) if spec else np.zeros((0, 1, 1))
    out["spectral_tiles"] = int(tiles.shape[0])
    sp = measures[0].spacing if measures else 50.0
    out["spectral_beta"] = _spectrum(tiles, sp, 3 * sp, tiles.shape[1] * sp / 2.0) if tiles.shape[0] >= 3 else None
    for thr, key in ((0.1, "drainage_density_0p1_km_per_km2"), (1.0, "drainage_density_1_km_per_km2")):
        out[key] = float(chan_len[thr] / cells_km2) if cells_km2 > 0 else None
    d = np.concatenate(dep) if dep else np.zeros(0)
    out["depression_fraction"] = float(d.mean()) if d.size else None
    out["laplacian_iqr_per_km"] = (float(np.subtract(*np.quantile(laps, [0.75, 0.25])))
                                   if laps.size else None)
    hx = np.concatenate(hx) if hx else np.zeros(0)
    hy = np.concatenate(hy) if hy else np.zeros(0)
    if hx.size > 10:
        j = np.array([[np.sum(hx * hx), np.sum(hx * hy)], [np.sum(hx * hy), np.sum(hy * hy)]])
        w, vec = np.linalg.eigh(j)
        out["anisotropy"] = float(1.0 - w[0] / w[1]) if w[1] > 0 else None
        az = math.degrees(math.atan2(vec[0, 1], vec[1, 1])) % 180.0  # east-of-north, gradient axis
        out["gradient_axis_deg"] = float(az)
    else:
        out["anisotropy"] = None
        out["gradient_axis_deg"] = None
    a = np.concatenate(sa_a) if sa_a else np.zeros(0)
    s = np.concatenate(sa_s) if sa_s else np.zeros(0)
    out["slope_area_theta"], out["slope_area_ks"], out["slope_area_bins"] = _slope_area(a, s)

    for bm, key in ((1000.0, "relief_1km_mw_m"), (4000.0, "relief_4km_mw_m")):
        r = np.concatenate(mw[bm][0]) if mw[bm][0] else np.zeros(0)
        out[key + "_centres"] = int(r.size)
        out[key] = float(np.median(r)) if r.size >= 3 else None
    hi = np.concatenate(mw[4000.0][1]) if mw[4000.0][1] else np.zeros(0)
    out["hypsometric_4km_mw"] = _nanq(hi, 0.5) if np.isfinite(hi).sum() >= 3 else None
    lags = sorted(l for l, (_, n) in incr.items() if n >= 100)
    out["structure_increments"] = {str(l): dict(pairs=n, mean_square_m2=s / n if n else None)
                                    for l, (s, n) in sorted(incr.items())}
    out["structure_lags"] = len(lags)
    if len(lags) >= 4:
        rms = [math.sqrt(incr[l][0] / incr[l][1]) for l in lags]
        if all(v > 0 for v in rms):
            out["structure_hurst"] = float(np.polyfit(np.log(lags), np.log(rms), 1)[0])
        else:
            out["structure_hurst"] = None
    else:
        out["structure_hurst"] = None
    return out


def _slope_area(a, s):
    if a.size < 50:
        return None, None, 0
    edges = np.logspace(np.log10(a.min()), np.log10(a.max()) + 1e-9, 13)
    xa, ys = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (a >= lo) & (a < hi)
        if sel.sum() >= 20:
            xa.append(np.log(np.sqrt(lo * hi)))
            ys.append(np.log(np.median(s[sel])))
    if len(xa) < 4:
        return None, None, len(xa)
    slope, icpt = np.polyfit(xa, ys, 1)
    return float(-slope), float(math.exp(icpt)), len(xa)


# ---------------------------------------------------------------- stability

def split_halves(measures):
    """Equal-cell west/east and south/north halves of the pooled mask, split at
    the median easting/northing in the frames' shared projected coordinates."""
    e = np.concatenate([np.broadcast_to(fm.east[None, :], fm.mask.shape)[fm.mask] for fm in measures])
    n = np.concatenate([np.broadcast_to(fm.north[:, None], fm.mask.shape)[fm.mask] for fm in measures])
    me, mn = float(np.median(e)), float(np.median(n))
    west = [np.broadcast_to(fm.east[None, :] < me, fm.mask.shape) for fm in measures]
    south = [np.broadcast_to(fm.north[:, None] < mn, fm.mask.shape) for fm in measures]
    return dict(west=west, east=[~w for w in west], south=south, north=[~s for s in south])


def describe(measures, floors=None):
    floors = FLOORS if floors is None else floors
    full = summarize_frames(measures, [np.ones_like(fm.mask) for fm in measures])
    halves = {k: summarize_frames(measures, v) for k, v in split_halves(measures).items()}
    stability = {}
    for key, floor in floors.items():
        f = full.get(key)
        diffs = []
        for a, b in (("west", "east"), ("south", "north")):
            x, y = halves[a].get(key), halves[b].get(key)
            diffs.append(None if (x is None or y is None or f is None)
                         else abs(x - y) / max(abs(f), floor))
        known = [d for d in diffs if d is not None]
        stability[key] = dict(
            we=diffs[0], sn=diffs[1],
            worst=max(known) if len(known) == 2 else None,
            stable=(len(known) == 2 and max(known) <= STABILITY_LIMIT))
    return dict(schema=SCHEMA, full=full, halves=halves, stability=stability,
                routing_use="truncated_eligible_mask_diagnostic_only",
                conditioning_keys=list(CONDITIONING_KEYS),
                excluded_routing_targets=list(ROUTING_DIAGNOSTICS),
                complete_catchment_claim=False, carver_ready=False)


def reference_measures(height, eligible, transform, contract, *, roles=None,
                       role_boundary_uncertain=None, spacing=50.0):
    """Internal objects for one qualified frame; public products are summaries.

    The shared source consumer selects exactly the same complete cells and
    certain role support as the verified directional-difference measurements.
    No inference from a numeric area or a role code assigns district meaning.
    """
    t = list(transform)
    if len(t) not in (6, 9) or t[1] != 0 or t[3] != 0 or t[0] <= 0 or t[4] != -t[0]:
        raise ValueError("north-up square-cell transform required")
    h, masks, _ = _comparison_support(height, eligible, float(t[0]), contract,
        roles=roles, role_boundary_uncertain=role_boundary_uncertain, target_spacing_m=spacing)
    t[0], t[4] = spacing, -spacing
    return {key: FrameMeasure(h, mask, t, spacing=spacing)
            for key, mask in masks.items() if mask.any()}


def _hypsometric_values(samples, offsets_m):
    """Internal complete-window statistics; no source patches are exported.

    HI is Pike & Wilson (1971)'s elevation-relief ratio. Regular-window use
    follows Perez-Pena et al. (2009), DOI 10.1029/2008JF001092. Plane removal
    is a separately labelled sensitivity diagnostic, not a geomorphic datum.
    """
    values = np.asarray(samples, dtype=float)
    y, x = np.meshgrid(offsets_m, offsets_m, indexing='ij')
    x, y = x.ravel(), y.ravel()
    centred = values - values.mean(axis=1, keepdims=True)
    bx = (centred @ x) / (x @ x)
    by = (centred @ y) / (y @ y)
    residual = centred - bx[:, None]*x - by[:, None]*y
    # Roundoff only, not a physical minimum-relief threshold.
    tolerance = 64*np.finfo(float).eps*np.maximum(1., np.abs(values).max(axis=1))
    result = {}
    for name, z in (('raw', values), ('plane_removed', residual)):
        low = z.min(axis=1)
        relief = z.max(axis=1)-low
        nonflat = relief > tolerance
        u = (z-low[:, None])/np.where(nonflat, relief, 1.)[:, None]
        hi = np.where(nonflat, u.mean(axis=1), np.nan)
        curve = np.stack([(u >= t).mean(axis=1) for t in np.linspace(0, 1, 21)], axis=1)
        curve[~nonflat] = np.nan
        result[name] = (relief, hi, curve)
    result['plane_slope_m_per_km'] = np.hypot(bx, by)*1000.
    return result


def hypsometric_comparison(height, eligible, spacing_m, *, window_m=1000.,
                            sample_m=50., stride_m=1000., origin_m=(0., 0.),
                            role='qualified_support'):
    """Local area-height curves on complete metric windows, summaries only.

    ``spacing_m`` is a scalar or (meridian_step, parallel_steps_by_row).
    For the latter, each angular box has its declared width on the centre
    parallel, as in the existing spherical relief referee. A regular 50 m
    point lattice includes both window boundaries. Every native cell in the
    enclosing interpolation rectangle must be eligible. No hole filling,
    minimum-floor estimate, routing, reference qualification or gate change.

    Equal weight per complete window and equal weight per lattice sample;
    these are local geometric distributions, not complete-catchment metrics.
    Spatial quarters and a separately requested second origin expose sample
    sensitivity. They are descriptive subsets, not confidence intervals.
    """
    h, m = np.asarray(height), np.asarray(eligible)
    if h.ndim != 2 or h.shape != m.shape or m.dtype != bool or min(h.shape) < 2:
        raise ValueError('Matching 2D heights and boolean support required')
    if not np.isfinite(h[m]).all():
        raise ValueError('Eligible heights must be finite')
    if np.isscalar(spacing_m):
        dy, dx = float(spacing_m), np.full(h.shape[0], spacing_m, dtype=float)
    else:
        dy = float(spacing_m[0])
        dx = np.broadcast_to(np.asarray(spacing_m[1], dtype=float), (h.shape[0],))
    if (not np.isfinite([dy, window_m, sample_m, stride_m, *origin_m]).all()
            or not np.isfinite(dx).all() or min(dy, dx.min(), window_m, sample_m, stride_m) <= 0
            or max(dy, dx.max()) > sample_m*(1+1e-7)
            or len(origin_m) != 2 or min(origin_m) < 0 or max(origin_m) >= stride_m
            or not float(window_m/sample_m).is_integer()):
        raise ValueError('Finite supported metric lattice and in-stride origin required')
    n = int(round(window_m/sample_m))+1
    if n < 3 or n > 81:
        raise ValueError('Bounded windows need 3 to 81 samples per axis')
    offsets = np.linspace(-window_m/2, window_m/2, n)
    # Integral image counts all native cells, not only interpolation endpoints.
    integral = np.pad(m.astype(np.int32).cumsum(0, dtype=np.int64).cumsum(1), ((1, 0), (1, 0)))
    records = {'raw': [], 'plane_removed': []}
    slopes, quarters = [], []
    eligible_centres = complete = 0
    rows = np.unique(np.rint(np.arange(origin_m[0], (h.shape[0]-1)*dy+1e-8, stride_m)/dy).astype(int))
    for row in rows:
        cols = np.unique(np.rint(np.arange(origin_m[1], (h.shape[1]-1)*dx[row]+1e-8, stride_m)/dx[row]).astype(int))
        eligible_centres += int(m[row, cols].sum())
        yp = row + offsets/dy
        # Snap floating-point representations of exact native knots only.
        yp = np.where(np.abs(yp-np.rint(yp)) < 1e-10, np.rint(yp), yp)
        y0, y1 = np.floor(yp).astype(int), np.ceil(yp).astype(int)
        if y0[0] < 0 or y1[-1] >= h.shape[0]:
            continue
        for start in range(0, len(cols), 128):
            c = cols[start:start+128]
            xp = c[:, None] + offsets[None, :]/dx[row]
            xp = np.where(np.abs(xp-np.rint(xp)) < 1e-10, np.rint(xp), xp)
            x0, x1 = np.floor(xp).astype(int), np.ceil(xp).astype(int)
            inside = (x0[:, 0] >= 0) & (x1[:, -1] < h.shape[1])
            c, xp, x0, x1 = c[inside], xp[inside], x0[inside], x1[inside]
            lo, hi = x0[:, 0], x1[:, -1]+1
            count = (integral[y1[-1]+1, hi]-integral[y0[0], hi]
                     -integral[y1[-1]+1, lo]+integral[y0[0], lo])
            good = count == (y1[-1]-y0[0]+1)*(hi-lo)
            c, xp, x0, x1 = c[good], xp[good], x0[good], x1[good]
            if not len(c):
                continue
            fy, fx = (yp-y0)[None, :, None], (xp-x0)[:, None, :]
            a = h[y0[None, :, None], x0[:, None, :]].astype(float)
            b = h[y0[None, :, None], x1[:, None, :]].astype(float)
            cc = h[y1[None, :, None], x0[:, None, :]].astype(float)
            d = h[y1[None, :, None], x1[:, None, :]].astype(float)
            samples = ((1-fy)*((1-fx)*a+fx*b)+fy*((1-fx)*cc+fx*d)).reshape(len(c), -1)
            measured = _hypsometric_values(samples, offsets)
            for name in records:
                records[name].append(measured[name])
            slopes.extend(measured['plane_slope_m_per_km'].tolist())
            quarters.extend((2*int(row >= h.shape[0]/2)+(c >= h.shape[1]/2)).tolist())
            complete += len(c)
    quarters = np.asarray(quarters)
    quantiles = lambda a: np.quantile(a, [.1, .5, .9]).tolist() if len(a) else None
    summaries = {}
    for name, parts in records.items():
        relief = np.concatenate([p[0] for p in parts]) if parts else np.empty(0)
        hi = np.concatenate([p[1] for p in parts]) if parts else np.empty(0)
        curves = np.concatenate([p[2] for p in parts]) if parts else np.empty((0, 21))
        def summarize(selection):
            valid = selection & np.isfinite(hi)
            return dict(windows=int(selection.sum()), nonflat_windows=int(valid.sum()),
                numerical_flat_windows=int((selection & ~np.isfinite(hi)).sum()),
                relief_p10_p50_p90_m=quantiles(relief[selection]),
                hi_p10_p50_p90=quantiles(hi[valid]),
                mean_fraction_at_or_above=curves[valid].mean(axis=0).tolist() if valid.any() else None)
        summaries[name] = dict(all=summarize(np.ones(complete, bool)),
            quarters={str(q): summarize(quarters == q) for q in range(4)})
    return dict(schema='local-hypsometric-comparison-v1', role=role,
        window_m=float(window_m), sample_m=float(sample_m), samples_per_axis=n,
        stride_m=float(stride_m), origin_m=list(origin_m), curve_levels=np.linspace(0, 1, 21).tolist(),
        eligible_cells=int(m.sum()), eligible_centres=eligible_centres, complete_windows=complete,
        spacing_dy_m=dy, spacing_dx_min_max_m=[float(dx.min()), float(dx.max())],
        support='Every native cell in the closed interpolation rectangle; outside frame unknown',
        plane_slope_p10_p50_p90_m_per_km=quantiles(np.asarray(slopes)), summaries=summaries,
        acceptance_gate=False, raw_source_patch_exported=False)


def conditioning_ranges(report):
    """Per-example ranges without imputing missing halves or routing targets."""
    parts = {"full": report["full"], **report["halves"]}
    out = {}
    for key in CONDITIONING_KEYS:
        values = {name: part[key] for name, part in parts.items()}
        present = [v for v in values.values() if v is not None]
        out[key] = dict(parts=values, observed_range=[min(present), max(present)] if present else None,
                        missing_parts=[name for name, value in values.items() if value is None],
                        complete_split_support=len(present) == len(parts))
    return out
