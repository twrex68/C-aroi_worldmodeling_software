#!/usr/bin/env python3
r"""cearoi_diag_render_v1.py -- Worker A1, Cëaroi medium update (R120-2): THE SHARED DIAGNOSTIC RENDERER.

PROPOSED for installation in v3_new_world/modeling/scripts/ (written here, in the workspace, pending the
integrator's review -- the same convention other proposed producers use, e.g. plates_fjord_extension_v1.py).

Fixes the two defects named in ChatGPT/s12v2 audit/AUDIT_REPORT_v1.md finding 1 (plates_fjord_review_v1.py
~l.214-218: independent per-panel fitting; plates_review_v1.py: smaller-reference enlargement) and finding 2
(no common diagnostic colour range) WITHOUT editing either file. Implements the handoff's "Diagnostics and
stage-specific checks" and R117-2 / R117-8 plate rules:

  * EQUAL PHYSICAL FOOTPRINT, SAME FINAL KM/PX. A model window and one or more Earth (ETOPO) reference windows are
    each resampled onto their OWN local north-up equirectangular grid of identical physical size (height_km x
    width_km) and identical km/px -- never a native-pixel crop stretched to fit a panel. Missing reference coverage
    (the target grid falls outside the cached ETOPO window) is left NaN and hatched, never filled by stretching.
  * ONE declared land colour table, 0-6,500 m, with an explicit magenta over-range colour above 6,500 m; one
    declared bathymetric range for water. No per-crop autoscaling.
  * Identical illumination (az=315 deg, alt=45 deg) on every panel. An UNEXAGGERATED grayscale hillshade (z-factor
    1, physical gradients in m/m) is always produced; an EXAGGERATED presentation view (z-factor labelled) is a
    clearly separate, clearly labelled panel.
  * Plate furniture on every plate: a scale bar, lat/lon graticule, a world locator, and a caption stating the
    footprint, km/px, palette and what is shown (R117-2). world_locator()/load_world() are COPIED from
    ...\scratchpad\agent_F4\plates_fjord_extension_v1.py (F3/F4 fixes), unmodified in logic, with a thin adapter
    (EtopoWindowGeo) so the same function serves both Cëaroi sheets and Earth ETOPO windows.
  * Physical km on Cëaroi's rotated/anisotropic sheets: cearoi_s12_sheet_geom_v2.py (the sheet geometry: AffineSheet
    / AzeqSheet / LatLonSheet), and cearoi_s12_sheet_geom_v3.py for the INVERSE (lat, lon) -> native (y, x), which is
    what lets a crop be built in true north-up kilometres on a rotated/anisotropic native grid. Cëaroi's own
    km-per-degree (cearoi_metric_v1.KM_PER_DEG, the PLANET's own circumference / 360 -- NOT Earth's 111.195 km/deg)
    is used to build the Cëaroi-side target lat/lon grid from a desired physical footprint; Earth's own
    111.195 km/deg is used for the ETOPO side. These are two different worlds and must not share one constant.

THIS LIBRARY ONLY READS rf1 (heights .npy, partition .npz, the ETOPO window .npz files, the base-stitch world
npz for the locator). It writes nothing under rf1 and changes no terrain -- every CLI call that uses it should
log a before/after sha256 of every array it reads, proving the read was non-destructive (see
`sha256_of_npy`/`unchanged_height_proof` below and plates_diagnostic_v1.py's own proof block).
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
from matplotlib.patches import Rectangle            # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ETOPO_DIR = RF / "etopo2022_windows_20260924_v1"
WORLD_STITCH_DEFAULT = RF / "world_stitch_20261001_b1_v2" / "world_stitch_v2.npz"

import sys
if str(SCRIPTS) not in sys.path:
    sys.path.append(str(SCRIPTS))
import cearoi_metric_v1 as M                        # noqa: E402
import cearoi_s12_sheet_geom_v3 as G3               # noqa: E402

VERSION = "cearoi_diag_render_v1"

# ===================================================================================================================
# DECLARED CONSTANTS (audit findings 1 & 2): one palette, one bathymetric range, one illumination, for every plate.
# ===================================================================================================================
LAND_VMAX_M = 6500.0                      # the audit's own comparison scale (finding 2)
OVER_RANGE_LAND_COLOR = (0.93, 0.0, 0.93)  # magenta: explicitly flagged as NOT part of the continuous land scale
BATHY_VMIN_M = -6000.0                    # one declared bathymetric range; deeper water clamps to the same colour
MODEL_WATER_PLACEHOLDER_COLOR = (0.62, 0.74, 0.86)  # flat "no bathymetry joined yet" tint for Cëaroi land-model water
AZIMUTH_DEG = 315.0
ALTITUDE_DEG = 45.0
EARTH_KM_PER_DEG_LAT = 111.195            # standard Earth value (ETOPO 2022 is a real-Earth product)
CEAROI_KM_PER_DEG_LAT = M.KM_PER_DEG      # Cëaroi's OWN planet circumference / 360 -- not Earth's

_LAND_STOPS = [
    (0 / LAND_VMAX_M, "#1a6b33"), (200 / LAND_VMAX_M, "#3f8f3c"), (600 / LAND_VMAX_M, "#8fb33c"),
    (1200 / LAND_VMAX_M, "#cdbb4e"), (2000 / LAND_VMAX_M, "#c99a4f"), (3200 / LAND_VMAX_M, "#a9754a"),
    (4500 / LAND_VMAX_M, "#8a6a62"), (5600 / LAND_VMAX_M, "#b9b2ad"), (1.0, "#f2f0ee"),
]
_BATHY_STOPS = [(0.0, "#bfe3f0"), (0.15, "#6fb3d2"), (0.45, "#2e74a6"), (0.75, "#154a76"), (1.0, "#081c33")]

LAND_CMAP = LinearSegmentedColormap.from_list("cearoi_diag_land_v1", _LAND_STOPS, N=512)
BATHY_CMAP = LinearSegmentedColormap.from_list("cearoi_diag_bathy_v1", _BATHY_STOPS, N=256)


def colorize_land(z_m):
    """z_m: elevation in metres (any shape). Returns RGB in [0,1] on the ONE declared 0-6500 m table, with the
    explicit over-range colour above LAND_VMAX_M. NaN -> (0,0,0) with alpha handled by the caller's coverage mask."""
    z = np.asarray(z_m, np.float64)
    t = np.clip(z, 0.0, LAND_VMAX_M) / LAND_VMAX_M
    rgb = LAND_CMAP(t)[..., :3]
    over = z > LAND_VMAX_M
    rgb[over] = OVER_RANGE_LAND_COLOR
    return rgb


def colorize_bathy(z_m):
    """z_m <= 0 (metres, negative = below sea level). ONE declared bathymetric range, clamped at BATHY_VMIN_M."""
    z = np.asarray(z_m, np.float64)
    t = np.clip(z, BATHY_VMIN_M, 0.0)
    t = (t - BATHY_VMIN_M) / (0.0 - BATHY_VMIN_M)
    return BATHY_CMAP(t)[..., :3]


def hillshade(z_m, km_per_px, az=AZIMUTH_DEG, alt=ALTITUDE_DEG, z_factor=1.0):
    """Unexaggerated by default (z_factor=1): physical gradients in metres per metre, from a UNIFORM km/px grid
    (true after this library's resampling -- no per-cell anisotropy correction needed at this stage)."""
    cellsize_m = km_per_px * 1000.0
    gy, gx = np.gradient(np.asarray(z_m, np.float64) * z_factor, cellsize_m, cellsize_m)
    slope = np.pi / 2 - np.arctan(np.hypot(gy, gx))
    aspect = np.arctan2(-gx, gy)
    az_r, alt_r = np.radians(az), np.radians(alt)
    sh = np.sin(alt_r) * np.sin(slope) + np.cos(alt_r) * np.cos(slope) * np.cos(az_r - aspect)
    return np.clip(sh, 0.0, 1.0)


def shade_rgb(rgb, shade, coverage=None):
    out = rgb * (0.45 + 0.65 * shade[..., None])
    out = np.clip(out, 0.0, 1.0)
    if coverage is not None:
        out = out.copy()
        out[~coverage] = np.nan
    return out


# ===================================================================================================================
# LOCAL NORTH-UP EQUIRECTANGULAR GRID: the common footprint/km-per-px machinery (audit finding 1).
# ===================================================================================================================
def local_latlon_grid(lat0, lon0, height_km, width_km, km_per_px, km_per_deg_lat):
    """A north-up grid of lat/lon covering `height_km` x `width_km` centred at (lat0, lon0), at exactly km_per_px
    per pixel in BOTH axes (one declared scalar -- 'the same final km per displayed pixel'). Row 0 = north edge.
    Longitude spacing uses cos(lat) PER ROW (not a single centre-latitude approximation), which matters near the
    poles (Kal Torith's own frame reaches lat ~82-90 at this scale -- see the worker report)."""
    ny = max(2, int(round(height_km / km_per_px)))
    nx = max(2, int(round(width_km / km_per_px)))
    y_km = (np.arange(ny) + 0.5) * km_per_px - height_km / 2.0
    x_km = (np.arange(nx) + 0.5) * km_per_px - width_km / 2.0
    lat_row = lat0 - y_km / km_per_deg_lat                      # (ny,)
    cosr = np.clip(np.cos(np.radians(lat_row)), 1e-6, None)
    lon2d = lon0 + x_km[None, :] / (km_per_deg_lat * cosr[:, None])
    lat2d = np.broadcast_to(lat_row[:, None], (ny, nx))
    return np.asarray(lat2d, np.float64), np.asarray(lon2d, np.float64), y_km, x_km, (ny, nx)


def sample_etopo_window(window_name_or_path, lat2d, lon2d):
    """Bilinear sample of a cached ETOPO window (rf1/etopo2022_windows_20260924_v1/<name>.npz) at (lat2d, lon2d).
    Returns (z2d with NaN outside the window's own coverage, coverage2d bool). Never stretches the window --
    points outside its bounds are left NaN (pad + hatch, per the audit)."""
    p = Path(window_name_or_path)
    if not p.suffix:
        p = ETOPO_DIR / f"{window_name_or_path}.npz"
    with np.load(p) as d:
        lat = np.asarray(d["lat"], np.float64)
        lon = np.asarray(d["lon"], np.float64)
        z = np.asarray(d["z"], np.float64)
    order_lat = np.argsort(lat)
    interp = RegularGridInterpolator((lat[order_lat], lon), z[order_lat, :], method="linear",
                                      bounds_error=False, fill_value=np.nan)
    pts = np.stack([lat2d.ravel(), lon2d.ravel()], axis=-1)
    z2d = interp(pts).reshape(lat2d.shape)
    coverage = ~np.isnan(z2d)
    return z2d, coverage


def sample_sheet_elevation(geo, z_native, lat2d, lon2d, order=1):
    """Bilinear (order=1) sample of a Cëaroi native height array at (lat2d, lon2d), via geo.inverse (v3) ->
    fractional native (y, x) -> scipy.ndimage.map_coordinates. Returns (z2d NaN outside the frame, coverage2d)."""
    y, x = geo.inverse(lat2d.ravel(), lon2d.ravel())
    y = y.reshape(lat2d.shape); x = x.reshape(lat2d.shape)
    coverage = geo.inside(y, x, margin=0.5)
    z2d = ndimage.map_coordinates(np.asarray(z_native, np.float64), [np.clip(y, 0, z_native.shape[0] - 1.001),
                                                                      np.clip(x, 0, z_native.shape[1] - 1.001)],
                                   order=order, mode="nearest")
    z2d = np.where(coverage, z2d, np.nan)
    return z2d, coverage, y, x


def sample_sheet_nearest(geo, arr_native, y, x, coverage):
    """Nearest-neighbour sample of a classification array (cls / land_final) at already-computed fractional
    native (y, x) (from sample_sheet_elevation, so both calls agree pixel-for-pixel)."""
    yi = np.clip(np.round(y).astype(np.int64), 0, arr_native.shape[0] - 1)
    xi = np.clip(np.round(x).astype(np.int64), 0, arr_native.shape[1] - 1)
    out = arr_native[yi, xi]
    return out


def hatch_missing(ax, coverage, extent_px):
    """Pad+hatch any area outside `coverage` (R117 / audit finding 1: never stretch a smaller reference)."""
    missing = ~coverage
    if not missing.any():
        return
    ax.contourf(missing.astype(float), levels=[0.5, 1.5], colors="none", hatches=["////"],
                extend="neither", alpha=0.0)
    ax.contour(missing.astype(float), levels=[0.5], colors="#444444", linewidths=0.6)


# ===================================================================================================================
# PLATE FURNITURE. world_locator() / load_world() are COPIED from
# ...\scratchpad\agent_F4\plates_fjord_extension_v1.py (the F3/F4-fixed version; R117-2's locator requirement),
# unmodified in their drawing logic. An adapter class lets the SAME function serve Earth (ETOPO) windows too.
# ===================================================================================================================
def load_world(path=WORLD_STITCH_DEFAULT):
    with np.load(path) as W:
        land = None
        for k in ("land_major", "land_any", "f_land"):
            if k in W.files:
                land = W[k]
                if k == "f_land":
                    land = land > 0.5
                break
        if land is None:
            raise SystemExit(f"REFUSED: no land field (land_major/land_any/f_land) in {path}")
        lat = np.asarray(W["lat"], np.float64)
        lon = np.asarray(W["lon"], np.float64)
    return land.astype(np.float32), lat, lon


def world_locator(fig, rect, world, geo, y0, y1, x0, x1, slug=None):
    """COPIED VERBATIM (drawing logic unchanged) from agent_F4's plates_fjord_extension_v1.py world_locator(), the
    R117-2 plate-furniture requirement ('a locator inset showing where on the continent or world'). `geo` need only
    expose `.forward_cells(ys, xs) -> (lat, lon, area_km2)`; EtopoWindowGeo below adapts an Earth ETOPO window to
    this same interface so Earth panels get the identical locator-drawing code path."""
    left, bottom, width = rect[0], rect[1], rect[2]
    land, wlat, wlon = world
    fig_w, fig_h = fig.get_size_inches()
    height = width * (fig_w / fig_h) * (land.shape[0] / land.shape[1])
    axl = fig.add_axes([left, bottom, width, height])
    axl.imshow(land, cmap="Greys", origin="lower", interpolation="nearest", vmin=0, vmax=1)
    ys = np.array([y0, y0, y1 - 1, y1 - 1, (y0 + y1 - 1) / 2.0, (y0 + y1 - 1) / 2.0, y0, y1 - 1], np.float64)
    xs = np.array([x0, x1 - 1, x0, x1 - 1, x0, x1 - 1, (x0 + x1 - 1) / 2.0, (x0 + x1 - 1) / 2.0], np.float64)
    la, lo, _ = geo.forward_cells(ys, xs)
    lon_m = np.mod(lo, 360.0)
    rr = np.interp(la, wlat, np.arange(wlat.size, dtype=np.float64))
    cc = np.interp(lon_m, wlon, np.arange(wlon.size, dtype=np.float64))
    r0, r1 = float(np.min(rr)), float(np.max(rr))
    c0, c1 = float(np.min(cc)), float(np.max(cc))
    min_h = 0.05 * land.shape[0]
    min_w = 0.05 * land.shape[1]
    if r1 - r0 < min_h:
        rc = (r0 + r1) / 2.0
        r0, r1 = rc - min_h / 2.0, rc + min_h / 2.0
    if c1 - c0 < min_w:
        cc_ = (c0 + c1) / 2.0
        c0, c1 = cc_ - min_w / 2.0, cc_ + min_w / 2.0
    axl.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, facecolor="red", alpha=0.40, edgecolor="red", lw=2.5,
                            zorder=5))
    if slug:
        lx = min(c1 + 0.02 * land.shape[1], land.shape[1] - 1.0)
        ha = "left"
        if lx + 0.22 * land.shape[1] > land.shape[1] - 0.5:
            lx = max(c0 - 0.02 * land.shape[1], 0.5)
            ha = "right"
        axl.text(lx, (r0 + r1) / 2.0, slug.upper(), color="red", fontsize=7.5, weight="bold", va="center", ha=ha,
                 zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.65))
    axl.set_xlim(-0.5, land.shape[1] - 0.5)
    axl.set_ylim(-0.5, land.shape[0] - 0.5)
    axl.set_xticks([]); axl.set_yticks([])
    axl.set_title("locator (world, 65 km grid)", fontsize=6.6)
    for sp in axl.spines.values():
        sp.set_edgecolor("0.5")


class EtopoWindowGeo:
    """Adapter so an Earth ETOPO window can be passed to the COPIED world_locator() unchanged: exposes
    forward_cells(ys, xs) over the window's OWN native (row, col) grid (row0 = north, per the window's north_up
    convention), reusing the manifest's bounds/step. No Cëaroi-world land mask is available for an Earth
    comparator, so the locator for an Earth panel plots against CËAROI'S OWN world mask with the drawn box placed
    at Cëaroi-equivalent degrees -- that is deliberately NOT used (see plates_diagnostic_v1.py: Earth panels get a
    plain-text 'real-world location' caption instead of a literal world inset, since no Earth basemap is available
    offline in this project and fabricating one was judged worse than a clear text label)."""

    def __init__(self, lat0_deg, lon0_deg, step_deg, shape):
        self.lat0, self.lon0, self.step = lat0_deg, lon0_deg, step_deg
        self.frame_shape = shape

    def forward_cells(self, ys, xs):
        lat = self.lat0 - np.asarray(ys, np.float64) * self.step
        lon = self.lon0 + np.asarray(xs, np.float64) * self.step
        return lat, lon, np.full(np.shape(ys), (self.step * EARTH_KM_PER_DEG_LAT) ** 2)


def scalebar(ax, km_per_px, loc=(0.06, 0.06), txtcol="white"):
    """A uniform-grid scale bar (km/px is a single scalar after this library's resampling -- no water-seeking
    placement logic is needed the way the native-grid agent_F4 scalebar needs it)."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    wpx = abs(x1 - x0)
    target_km = wpx * km_per_px * 0.25
    nice = np.array([1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000])
    km = nice[np.argmin(np.abs(nice - target_km))]
    lpx = km / km_per_px
    xa = x0 + (x1 - x0) * loc[0]
    ya = y0 + (y1 - y0) * loc[1] if y1 > y0 else y0 - (y0 - y1) * loc[1]
    ax.plot([xa, xa + lpx], [ya, ya], color=txtcol, lw=3, solid_capstyle="butt")
    ax.text(xa + lpx / 2, ya, f"{km:g} km", color=txtcol, fontsize=8, ha="center", va="bottom", weight="bold")


def graticule(ax, lat2d, lon2d, n=5, color="0.2"):
    """Contour-based graticule directly on the PRECOMPUTED lat2d/lon2d (both Earth and Cëaroi panels already have
    these from local_latlon_grid, so no further geometry call is needed here)."""
    ny, nx = lat2d.shape
    YY, XX = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")

    def nice(lo_, hi_, k):
        rng = max(hi_ - lo_, 1e-9)
        for s in (0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1, 2, 2.5, 5, 10):
            if s >= rng / k:
                return s
        return 10.0
    step_la = nice(lat2d.min(), lat2d.max(), n)
    step_lo = nice(lon2d.min(), lon2d.max(), n)
    latl = np.arange(math.ceil(lat2d.min() / step_la) * step_la, lat2d.max() + step_la, step_la)
    lonl = np.arange(math.ceil(lon2d.min() / step_lo) * step_lo, lon2d.max() + step_lo, step_lo)
    if len(latl):
        cla = ax.contour(XX, YY, lat2d, levels=latl, colors=color, linewidths=0.5, alpha=0.7, linestyles=":")
        ax.clabel(cla, fmt=lambda v: f"{v:.2f}\u00b0", fontsize=6, inline=True)
    if len(lonl):
        clo = ax.contour(XX, YY, lon2d, levels=lonl, colors=color, linewidths=0.5, alpha=0.7, linestyles=":")
        ax.clabel(clo, fmt=lambda v: f"{v:.2f}\u00b0", fontsize=6, inline=True)


# ===================================================================================================================
# Unchanged-height proof (handoff worker table: "Produce unchanged-height proofs for render-only work").
# ===================================================================================================================
def sha256_of_array(arr):
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def sha256_of_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def unchanged_height_proof(paths):
    """Hash every input file before AND after a render call; return a dict proving the renderer is read-only.
    Call once before and once after plotting with the same `paths` list and compare -- plates_diagnostic_v1.py
    does this around every demonstration plate."""
    return {str(p): sha256_of_file(p) for p in paths}
