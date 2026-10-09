#!/usr/bin/env python3
r"""cearoi_diag_render_v3.py -- Sonnet 5 BUILDER (S4, R123-4), Cëaroi medium update: THE SHARED DIAGNOSTIC RENDERER,
v1 + v2's title-clearance clamp + F101 (the native-step render floor).

PROPOSED for installation beside v1/v2 in v3_new_world/modeling/scripts/ (same convention). Built from, UNEDITED:
  * worker_A1\cearoi_diag_render_v1.py  -- the palette, the footprint/km-px grid machinery (local_latlon_grid), the
    model/ETOPO samplers (sample_sheet_elevation, sample_sheet_nearest, sample_etopo_window), hillshade/shade_rgb,
    scalebar/graticule/hatch_missing, world_locator() (A1's own, unclamped), the proof helpers, and the module-level
    `G3 = cearoi_s12_sheet_geom_v3` import A1's renderer already uses for sheet geometry. Pulled in WHOLESALE via
    `from cearoi_diag_render_v1 import *` -- not one line copied/retyped, so every name below that is not defined in
    THIS file is v1's own object, unchanged.
  * worker_B\cearoi_diag_render_v2.py -- re-exports v1 unchanged and overrides ONLY world_locator() with the
    top_limit title-clearance clamp. Pulled in via `from cearoi_diag_render_v2 import world_locator`, which replaces
    the star-imported v1 version above with v2's clamped one. No other v2 name differs from v1's, so nothing else is
    re-imported from v2.
Net effect: calling code that does `import cearoi_diag_render_v3 as D3` and uses D3.colorize_land / D3.hillshade /
D3.local_latlon_grid / D3.sample_sheet_elevation / D3.scalebar / D3.graticule / D3.world_locator / D3.G3 / ... gets
EXACTLY v1's objects (bit-identical by construction: the same function/class objects, not reimplementations) except
D3.world_locator, which is v2's clamped version. Nothing above is edited, and nothing above is copied into this file.

WHAT V3 ADDS (new code, F101 / the audit's LP-himalaya "lattice" finding): a plate must never resample a MODEL
surface (a Cëaroi native sheet) finer than the sheet's own coarser native axis -- doing so (A1's original, a flat
KM_PER_PX for every plate regardless of the sheet's native step) bilinearly upsamples a sparse native grid and paints
an interpolation lattice/facet pattern that is not in the data (worker_B's OWN established comb-metric module,
cearoi_comb_metrics_v1.py, already carries this exact rule for its MEASUREMENT windows -- see its model_window(),
"NEVER UPSAMPLE: measure at the coarser native axis ... upsampling an anisotropic native grid to a finer isotropic
one imprints native-axis interpolation stripes and falsely inflates axis_lock" -- this module applies the same rule
to RENDERING, independently, as the integrator's spec asks). New functions (none of this existed in v1 or v2):

    resolve_model_km_per_px(geo, cy, cx, requested_km_per_px, interp=None)
        -> (km_per_px_used, note, (native_dy_km, native_dx_km))
        Default (interp is None, 'nearest' or 'bilinear'): km_per_px_used = max(requested_km_per_px, the coarser of
        the sheet's two native-axis steps at the window centre (cy, cx), from `geo.step_at(cy, cx)` -- v1's own G3
        sheet-geometry object, the SAME per-cell native-step call cearoi_comb_metrics_v1.model_step_km and the Stage
        D producers use). `note` is None: the default path never upsamples past native, so no caption note is owed.
        interp='bicubic': an EXPLICIT opt-in to upsample anyway (the clamp is skipped, km_per_px_used =
        requested_km_per_px verbatim); `note` = CAPTION_NOTE_BICUBIC, which the caller MUST print in the plate
        caption (the function returns it for exactly that purpose; it does not print anything itself).

    sample_order_for_interp(interp)  -> the ndimage.map_coordinates `order` to pass to v1's sample_sheet_elevation:
        nearest -> 0, bilinear/None (default) -> 1 (v1's own hardcoded default), bicubic -> 3.

    local_latlon_grid_native_clamped(geo, cy, cx, lat0, lon0, height_km, width_km, requested_km_per_px,
                                       km_per_deg_lat, interp=None)
        -> v1's own local_latlon_grid(...) output (lat2d, lon2d, y_km, x_km, shape), called UNCHANGED with the
        km_per_px resolve_model_km_per_px() returns, plus (km_per_px_used, note, native_step_km) appended. v1's grid
        function itself is not modified or wrapped in logic -- it is simply called with the floored km/px.

    render_model_window(slug, cy, cx, heights_path, footprint_km, requested_km_per_px, partition_path=None,
                          interp=None, order=None)
        -> dict(z, coverage, lat2d, lon2d, geo, center, footprint_km, km_per_px, requested_km_per_px,
                 native_step_km, note, interp, native_yx_box[, water]) -- the model-side window loader every S12
        plate script needs, composed FRESH for v3 from v1's own public primitives (G3.sheet_geom, forward_cells,
        local_latlon_grid, sample_sheet_elevation, sample_sheet_nearest) plus the clamp above. This is new code
        written for this module (the natural composition of v1's existing calls); no demo/plate script's source was
        copied. Everything else a caller needs for a full plate (palette, hillshade, shade_rgb, world_locator with
        v2's clamp, scalebar, graticule, hatch_missing, the sha256 proof helpers) is used exactly as v1/v2 defined
        it, unmodified, directly from this window's z/coverage/lat2d/lon2d/km_per_px.

NOT changed: the Earth/ETOPO side (sample_etopo_window) is untouched -- F101 as specified is about resampling a
MODEL surface, and an ETOPO reference window has its own separate native step unrelated to a Cëaroi sheet's.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------------------------------------------
# Locate worker_A1/worker_B (this build's current, pre-install location: siblings of this file's own workspace
# under the session scratchpad), the same sys.path pattern v2 already uses to find v1. A direct install beside v1/v2
# in v3_new_world/modeling/scripts/ would not need this (all three already on sys.path together); it is harmless
# there (the sibling dirs simply would not exist and the inserts are skipped).
# ---------------------------------------------------------------------------------------------------------------
_SCRATCHPAD = Path(__file__).resolve().parent.parent
for _sib in ("worker_A1", "worker_B"):
    _p = _SCRATCHPAD / _sib
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

# ---------------------------------------------------------------------------------------------------------------
# v1 wholesale (palette, grid/sampling machinery, furniture, proofs, and the G3 sheet-geom import v1 already makes)
# ---------------------------------------------------------------------------------------------------------------
from cearoi_diag_render_v1 import *            # noqa: F401,F403
import cearoi_diag_render_v1 as _v1

# v2's ONE override: world_locator with the title-clearance clamp, replacing the star-imported v1 version above.
from cearoi_diag_render_v2 import world_locator   # noqa: F401
import cearoi_diag_render_v2 as _v2

VERSION = "cearoi_diag_render_v3"

# ===================================================================================================================
# F101: never resample a MODEL surface finer than the sheet's own coarser native axis, unless explicitly opted in.
# ===================================================================================================================
CAPTION_NOTE_BICUBIC = "smooth interpolant above native step"


def resolve_model_km_per_px(geo, cy, cx, requested_km_per_px, interp=None):
    """F101. `geo` = a v1/G3 sheet-geometry object (cearoi_s12_sheet_geom_v3.Geo3, the same object A1's renderer's
    sample_sheet_elevation takes). `cy, cx` = the native sheet cell the window is centred on (the convention every
    S12 window spec already uses -- cause_ladder_v1.py's SITES, plates_diagnostic_v1.py's CASES, etc.).

    Returns (km_per_px_used, note, (native_dy_km, native_dx_km)).
      * interp in (None, 'nearest', 'bilinear'): km_per_px_used = max(requested_km_per_px, the coarser native axis);
        note = None (the default path never upsamples past native, so no caption note is owed).
      * interp == 'bicubic': an explicit opt-in to upsample anyway -- the floor is skipped, km_per_px_used =
        requested_km_per_px verbatim, note = CAPTION_NOTE_BICUBIC (the caller MUST print this in the plate caption).
    """
    dy_km, dx_km = geo.step_at(cy, cx)
    native_step_km = (abs(float(dy_km)), abs(float(dx_km)))
    if interp == "bicubic":
        return float(requested_km_per_px), CAPTION_NOTE_BICUBIC, native_step_km
    coarser_km = max(native_step_km)
    return max(float(requested_km_per_px), coarser_km), None, native_step_km


def sample_order_for_interp(interp):
    """The ndimage.map_coordinates `order` for v1's sample_sheet_elevation(..., order=...)."""
    return {None: 1, "nearest": 0, "bilinear": 1, "bicubic": 3}.get(interp, 1)


def local_latlon_grid_native_clamped(geo, cy, cx, lat0, lon0, height_km, width_km, requested_km_per_px,
                                      km_per_deg_lat, interp=None):
    """v1's own local_latlon_grid(), called UNCHANGED at the F101-resolved km/px (see resolve_model_km_per_px).
    Returns v1's (lat2d, lon2d, y_km, x_km, shape) plus (km_per_px_used, note, native_step_km)."""
    km_per_px, note, native_step_km = resolve_model_km_per_px(geo, cy, cx, requested_km_per_px, interp=interp)
    lat2d, lon2d, y_km, x_km, shape = local_latlon_grid(lat0, lon0, height_km, width_km, km_per_px, km_per_deg_lat)
    return lat2d, lon2d, y_km, x_km, shape, km_per_px, note, native_step_km


def render_model_window(slug, cy, cx, heights_path, footprint_km, requested_km_per_px, partition_path=None,
                         interp=None, order=None):
    """NEW in v3: the model-side window loader, composed from v1's own public primitives (G3.sheet_geom,
    geo.forward_cells, local_latlon_grid, sample_sheet_elevation, sample_sheet_nearest -- all called exactly as v1
    defines them) plus the F101 floor above. `cy, cx` = the native window centre. `heights_path` = a .npy elevation
    array on this sheet's native grid; `partition_path` (optional) = the matching partition .npz (cls/land_final),
    for a water mask. `interp='bicubic'` opts into upsampling past native step (see resolve_model_km_per_px); the
    returned `note` must then be printed in the caller's caption (F101)."""
    geo = G3.sheet_geom(slug)
    z_native = np.load(heights_path, mmap_mode="r")
    cls_native = land_native = None
    if partition_path is not None:
        with np.load(partition_path) as P:
            cls_native = P["cls"]
            land_native = P["land_final"]
    lat0, lon0, _ = geo.forward_cells([cy], [cx])
    lat0, lon0 = float(lat0[0]), float(lon0[0])
    km_per_px, note, native_step_km = resolve_model_km_per_px(geo, cy, cx, requested_km_per_px, interp=interp)
    lat2d, lon2d, y_km, x_km, shape = local_latlon_grid(lat0, lon0, footprint_km, footprint_km, km_per_px,
                                                          CEAROI_KM_PER_DEG_LAT)
    use_order = order if order is not None else sample_order_for_interp(interp)
    z2d, cov, y, x = sample_sheet_elevation(geo, z_native, lat2d, lon2d, order=use_order)
    out = dict(z=z2d, coverage=cov, lat2d=lat2d, lon2d=lon2d, geo=geo, center=(lat0, lon0),
               footprint_km=float(footprint_km), km_per_px=km_per_px, requested_km_per_px=float(requested_km_per_px),
               native_step_km=native_step_km, note=note, interp=interp,
               native_yx_box=(float(np.nanmin(y)), float(np.nanmax(y)), float(np.nanmin(x)), float(np.nanmax(x))))
    if cls_native is not None:
        cls2d = sample_sheet_nearest(geo, cls_native, y, x, cov)
        land2d = sample_sheet_nearest(geo, land_native, y, x, cov)
        out["water"] = np.isin(cls2d, (0, 1)) & ~land2d
    return out
