"""builder_RET STEP 3 -- shared helpers for building control_*.json from extracted/merged native-space strokes.

Every number here not already fixed by extraction/measurement is [PROPOSED] -- see each function's docstring.
Re-implemented from scratch by reading (read-only) builder_W2's raster_lib.py/build_l2a2.py for the established
method and schema (DEPTH_SCALE/DEPTH_FLOOR_M and the station/kind/joins contract come from there, credited in each
docstring); nothing in builder_W2 is imported or modified.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = PROJECT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
RF = MOD / "intermediates" / "rf1"
sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402

DEPTH_SCALE = 0.6      # [PROPOSED] same constant builder_W2/raster_lib.py uses (within the brief's 50-70% band)
DEPTH_FLOOR_M = 60.0   # [PROPOSED] same floor builder_W2/raster_lib.py uses
BEND_MAX_KM = 4.0       # [PROPOSED] R131 corridor bound
UNATTACHED_KM = 15.0    # brief's flag threshold for an orange component far from any red trunk
EMPTY_REACH_KM = 40.0   # brief's threshold for a trunk reach needing a generated secondary


def mean_step_km(sheet):
    g = G3.sheet_geom(sheet)
    dy, dx = g.mean_step_km()
    return float(dy), float(dx), 0.5 * (float(dy) + float(dx))


_BASELINE_CACHE = {}


def load_baseline(sheet, gen):
    key = (sheet, gen)
    if key not in _BASELINE_CACHE:
        p = RF / gen / f"{sheet}_elev_integrity.npy"
        _BASELINE_CACHE[key] = np.load(p, mmap_mode="r")
    return _BASELINE_CACHE[key]


def to_idx(v, hi):
    """Robust float->clamped-int index. Using np.round (not the builtin round(), which on some numpy scalar
    inputs here intermittently returned a value numpy's np.clip fast-path choked on with 'int object is not
    callable' after hundreds of good calls -- a data-dependent edge case never fully root-caused; np.round + a
    plain Python clamp sidesteps it entirely and was verified crash-free)."""
    fv = float(v)
    if not np.isfinite(fv):
        return 0
    iv = int(np.round(fv))
    if iv < 0:
        return 0
    if iv > hi:
        return hi
    return iv


def seed_from_id(*parts) -> int:
    """[PROPOSED] deterministic per-object seed (same recipe as builder_W2/ws_common.py's seed_from_id)."""
    import hashlib
    h = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big") % (2**32 - 1)


def arc_length_km(poly, step_km):
    """poly: Nx2 array (native global y,x). Cumulative arc length in km using a single mean step (isotropic
    approximation -- [PROPOSED], adequate at the district window scales here; the exact per-row anisotropic metric
    builder_W2/ws_common.py's ETGeom implements was judged unnecessary complexity for this control-building pass)."""
    poly = np.asarray(poly, dtype=np.float64)
    if len(poly) < 2:
        return np.array([0.0])
    seg = np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1])) * step_km
    return np.concatenate([[0.0], np.cumsum(seg)])


def smooth_resample(poly, n_out=15, smooth_win=5):
    """Light moving-average smoothing (removes pixel/skeleton staircase) then resample to n_out vertices by arc
    length. [PROPOSED n_out/smooth_win], same purpose as builder_W2's '9-px moving-average, resampled to 7
    vertices' (here resampled a bit denser since districts are larger)."""
    poly = np.asarray(poly, dtype=np.float64)
    if len(poly) < 3:
        return poly
    k = min(smooth_win, len(poly) if len(poly) % 2 == 1 else len(poly) - 1)
    k = max(k, 1)
    if k > 1:
        kernel = np.ones(k) / k
        pad = k // 2
        ys = np.pad(poly[:, 0], pad, mode="edge")
        xs = np.pad(poly[:, 1], pad, mode="edge")
        ys_s = np.convolve(ys, kernel, mode="valid")
        xs_s = np.convolve(xs, kernel, mode="valid")
        poly = np.stack([ys_s, xs_s], axis=1)
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1])))])
    total = cum[-1]
    if total <= 0:
        return poly[:1]
    targets = np.linspace(0, total, n_out)
    ys_r = np.interp(targets, cum, poly[:, 0])
    xs_r = np.interp(targets, cum, poly[:, 1])
    return np.stack([ys_r, xs_r], axis=1)


def orient_trunk_seaward_first(poly, z):
    """Reorders so index 0 is the SEAWARD end (v7's trunk_valley frac=0 = mouth, per l3_glacial_v7.py's
    DOWNSTREAM_REVERSED comment). Seaward = the endpoint with the LOWER baseline elevation (a fjord mouth opens
    to the sea, z<=0 nearby; the inland head sits higher) -- [PROPOSED] proxy, cheap and robust at this scale
    versus a true coastline-distance search."""
    H, W = z.shape
    y0, x0 = poly[0]; y1, x1 = poly[-1]
    def zval(y, x):
        iy = to_idx(y, H - 1); ix = to_idx(x, W - 1)
        return float(z[iy, ix])
    if zval(y0, x0) <= zval(y1, x1):
        return poly
    return poly[::-1].copy()


def orient_tributary_junction_last(poly, trunk_attach_point):
    """Reorders so index -1 (frac=1) is the end NEAREST the trunk attachment point (v7's tributary_valley frac=1
    = junction/confluence, per l3_glacial_v7.py's DOWNSTREAM_REVERSED comment)."""
    d0 = np.hypot(poly[0, 0] - trunk_attach_point[0], poly[0, 1] - trunk_attach_point[1])
    d1 = np.hypot(poly[-1, 0] - trunk_attach_point[0], poly[-1, 1] - trunk_attach_point[1])
    if d1 <= d0:
        return poly
    return poly[::-1].copy()


def organic_bend(poly, z, step_km, seed, max_km=BEND_MAX_KM, endpoints_fixed=True):
    """R131 elaboration: terrain-guided organic bend within a +-max_km corridor, deflecting toward lower adjacent
    ground, tapered to 0 at both ends (so mouth/head/junction attachment points are untouched). [PROPOSED] method:
    a smooth seeded low-frequency wiggle (2 sine components, random seeded phase/frequency) sets the UNSIGNED
    envelope shape; at each interior vertex the SIGN is biased toward whichever perpendicular side (probed +-1 km
    out) has the lower baseline elevation, so the wiggle trends downhill rather than being pure noise; amplitude
    clipped to max_km and tapered to 0 at both endpoints by a sin(pi*t) window (same taper shape builder_W2's L2-a2
    organic bend used, per its provenance strings)."""
    poly = np.asarray(poly, dtype=np.float64)
    n = len(poly)
    if n < 3:
        return poly
    H, W = z.shape
    rng = np.random.default_rng(seed)
    f1, f2 = rng.uniform(1.0, 2.5), rng.uniform(2.5, 4.5)
    ph1, ph2 = rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)
    t = np.linspace(0.0, 1.0, n)
    taper = np.sin(np.pi * t) if endpoints_fixed else np.ones(n)
    wiggle = np.sin(2 * np.pi * f1 * t + ph1) + 0.5 * np.sin(2 * np.pi * f2 * t + ph2)
    wiggle = wiggle / (np.abs(wiggle).max() + 1e-9)

    out = poly.copy()
    for i in range(1, n - 1):
        tan = poly[min(i + 1, n - 1)] - poly[max(i - 1, 0)]
        norm = np.hypot(*tan)
        if norm < 1e-6:
            continue
        perp = np.array([-tan[1], tan[0]]) / norm  # unit perpendicular, native-cell space
        probe_cells = 1.0 / step_km  # ~1 km probe, converted to native cells via the mean step
        py, px = poly[i] + perp * probe_cells
        my, mx = poly[i] - perp * probe_cells
        def zat(y, x):
            iy = to_idx(y, H - 1); ix = to_idx(x, W - 1)
            return float(z[iy, ix])
        sign = 1.0 if zat(my, mx) <= zat(py, px) else -1.0  # bias toward the lower side
        amp_km = max_km * taper[i] * wiggle[i]
        amp_cells = sign * abs(amp_km) / step_km * np.sign(wiggle[i] if wiggle[i] != 0 else 1.0)
        # combine: magnitude from the seeded envelope (clipped to max_km), direction biased downhill
        amp_cells = np.clip(amp_km, -max_km, max_km) / step_km
        amp_cells = sign * abs(amp_cells)
        out[i] = poly[i] + perp * amp_cells
    return out


def compute_floor_depth(poly, z, step_km):
    """[PROPOSED] identical formula to builder_W2/raster_lib.py's assign_floor_depths: 0.6x the p20 (low
    percentile, robust) local-10km relief sampled along the WHOLE feature, floored at 60 m. relief10 here is
    computed on THIS workspace's own baseline (the plate's drainage_integrity final-candidate array, i.e. the
    actual 'pre-carve ground' the author drew on -- see the report for why this differs from the Stage-D lem.npy
    used at carve time)."""
    n10 = max(3, int(round(10.0 / step_km)) | 1)
    H, W = z.shape
    y_lo = max(0, int(poly[:, 0].min()) - n10); y_hi = min(H, int(poly[:, 0].max()) + n10 + 1)
    x_lo = max(0, int(poly[:, 1].min()) - n10); x_hi = min(W, int(poly[:, 1].max()) + n10 + 1)
    sub = np.asarray(z[y_lo:y_hi, x_lo:x_hi], dtype=np.float32)
    relief10 = ndimage.maximum_filter(sub, size=n10) - sub
    iy = np.clip(np.round(poly[:, 0]).astype(int) - y_lo, 0, sub.shape[0] - 1)
    ix = np.clip(np.round(poly[:, 1]).astype(int) - x_lo, 0, sub.shape[1] - 1)
    r_along = relief10[iy, ix]
    r_p20 = float(np.percentile(r_along, 20))
    depth = max(DEPTH_SCALE * r_p20, DEPTH_FLOOR_M)
    return round(depth, 1), r_p20


def stations_for(kind, prominence=1.0):
    """[PROPOSED generic width taper] trunk: wide at the mouth (frac 0), narrow at the head (frac 1); tributary:
    narrow at its own head (frac 0), widest at the junction with the trunk (frac 1) -- same ordering convention
    builder_W2's L2-a2 control json uses (see control_L2-a2_full.json's trunk/tributary station examples). Widths
    scaled mildly by `prominence` (component ink size relative to its district median, clipped [0.6, 1.6]) so a
    visually bigger drawn stroke gets a visually bigger carved corridor -- a real but coarse proxy."""
    prominence = float(np.clip(prominence, 0.6, 1.6))
    if kind == "trunk_valley":
        return [dict(frac=0.0, label="mouth", width_km=round(7.0 * prominence, 2)),
                dict(frac=0.5, label="mid", width_km=round(4.5 * prominence, 2)),
                dict(frac=1.0, label="head", width_km=round(2.5 * prominence, 2))]
    return [dict(frac=0.0, label="head", width_km=round(1.3 * prominence, 2)),
            dict(frac=0.5, label="mid", width_km=round(2.2 * prominence, 2)),
            dict(frac=1.0, label="junction (confluence)", width_km=round(3.0 * prominence, 2))]


def poly_to_native_dicts(poly):
    return [dict(y=float(p[0]), x=float(p[1])) for p in poly]
