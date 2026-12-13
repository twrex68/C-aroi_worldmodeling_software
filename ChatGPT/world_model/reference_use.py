"""Use-specific Earth reference consumption with explicit unresolved uncertainty.

REUSE CHECK: production_readiness owns bank/identity validation; extend it at
the call boundary. Existing source-context scratch measurements include held
cells, so they cannot supply mask-complete comparison targets. Plains v129
places Earth patches for historical fit tests, not this descriptor-only use.
This module is a data consumer, not a second terrain producer or runner.
"""
from __future__ import annotations

import numpy as np

from .contracts import ContractError

USE = 'relative_landform_comparison'
FORBIDDEN = ('absolute_height_fusion', 'calibrated_error_weights',
             'erosion_rate_calibration', 'earth_patch_seed')
SURFACE_SCALARS = 'level_plain_scalar_comparison'


def _require(test, message):
    if not test:
        raise ContractError(message)


def validate_scalar_surface_contract(contract):
    """Permit a canopy-screened surface model to supply level-plain numbers."""
    from .production_readiness import _bound_evidence
    _require(isinstance(contract, dict) and contract.get('schema') == 'surface-scalar-reference-v1'
             and contract.get('source_kind') == 'DSM' and contract.get('permitted_uses') == [SURFACE_SCALARS]
             and contract.get('no_raw_patch_export') is True, 'Scalar-only DSM reference contract required')
    _require(contract.get('confidence') == 'canopy_sensitive'
             and contract.get('absolute_error_sigma_m') is None
             and contract.get('mask_rule') == 'all_contributing_cells_eligible',
             'Surface scalar comparison needs complete mask support and explicit canopy uncertainty')
    _require(all(isinstance(contract.get(key), str) and contract[key].strip()
                 for key in ('licence', 'datum', 'attribution', 'works_limit', 'cover_date')),
             'Surface-model measurement needs source, mask and works lineage')
    for group in ('source_evidence', 'acceptance_evidence'):
        _bound_evidence(contract.get(group))
    return contract


def validate_use_contract(contract, requested_use=USE):
    """Require the complete conservative policy, not just a qualified label."""
    from .production_readiness import _bound_evidence
    _require(isinstance(contract, dict), 'Reference use contract required')
    _require(contract.get('schema') == 'reference-use-v1', 'Reference use schema')
    _require(requested_use == USE and contract.get('permitted_uses') == [USE],
             'Requested source use is not qualified')
    _require(contract.get('prohibited_uses') == list(FORBIDDEN), 'Source-use holds required')
    _require(contract.get('source_kind') == 'DTM', 'This qualification requires ground-model lineage')
    _require(isinstance(contract.get('datum'), str) and bool(contract['datum']), 'Source datum lineage required')
    uncertainty = contract.get('uncertainty', {})
    _require(uncertainty.get('local_absolute_error_status') == 'unmeasured',
             'This contract does not establish local absolute accuracy')
    _require('local_error_sigma_m' in uncertainty and uncertainty['local_error_sigma_m'] is None,
             'Unmeasured error must remain unknown')
    _require('inverse_variance_weight' in uncertainty and uncertainty['inverse_variance_weight'] is None,
             'Uncalibrated source weights prohibited')
    _require(uncertainty.get('provider_accuracy_is_local_measurement') is False,
             'Provider specification is not local measurement')
    _require(contract.get('mask_rule') == 'all_contributing_cells_eligible', 'Complete eligible support required')
    _require(contract.get('role_rule') == 'separate_roles_exclude_uncertain_boundaries', 'Mixed-role policy required')
    _require(contract.get('no_raw_patch_export') is True, 'No-copy boundary required')
    _require(isinstance(contract.get('limitations'), list) and bool(contract['limitations']), 'Source limitations required')
    _bound_evidence(contract.get('source_evidence'))
    _bound_evidence(contract.get('acceptance_evidence'))
    return contract


def _span_mask(mask, steps, axis):
    """Both endpoints and every intervening grid cell must be eligible."""
    values = np.moveaxis(mask, axis, -1)
    if values.shape[-1] <= steps:
        return np.empty(values.shape[:-1] + (0,), dtype=bool)
    counts = np.pad(np.cumsum(values, axis=-1, dtype=np.int32),
                    [(0, 0)] * (values.ndim - 1) + [(1, 0)])
    good = counts[..., steps + 1:] - counts[..., :-(steps + 1)] == steps + 1
    return np.moveaxis(good, -1, axis)


def _percentiles(values):
    return np.percentile(values, [5, 50, 95]).tolist() if values.size else None


def _comparison_support(height_m, eligible, source_spacing_m, contract, *,
                        roles=None, role_boundary_uncertain=None, target_spacing_m=50):
    """Internal shared measurement support, never an exported generative seed."""
    validate_use_contract(contract)
    z, mask = np.asarray(height_m), np.asarray(eligible)
    _require(z.ndim == 2 and z.shape == mask.shape and mask.dtype == np.dtype(bool),
             'Matching 2D heights and boolean eligibility required')
    _require(mask.any() and np.isfinite(z[mask]).all(), 'Eligible heights must be finite and nonempty')
    for value in (source_spacing_m, target_spacing_m):
        _require(type(value) in (int, float) and np.isfinite(value) and value > 0,
                 'Finite positive spacing required')
    ratio = target_spacing_m / source_spacing_m
    _require(ratio >= 1 and ratio.is_integer(), 'Target spacing must be an integer coarsening of source support')
    _require(target_spacing_m <= 50, 'Representative measurement support exceeds 50 m')
    factor = int(ratio)
    h, w = z.shape[0] // factor, z.shape[1] // factor
    _require(h > 0 and w > 0, 'Source smaller than target support')

    def blocks(a):
        return a[:h * factor, :w * factor].reshape(h, factor, w, factor)

    full = blocks(mask).all(axis=(1, 3))
    # Invalid values never enter an operation on the accepted data.
    safe_z = np.where(mask, z, 0).astype(np.float64)
    means = blocks(safe_z).mean(axis=(1, 3))
    masks = {'landscape_context': full}
    if roles is not None:
        roles = np.asarray(roles)
        uncertain = np.asarray(role_boundary_uncertain)
        _require(roles.shape == z.shape and np.issubdtype(roles.dtype, np.integer), 'Integer role field required')
        _require(uncertain.shape == z.shape and uncertain.dtype == np.dtype(bool), 'Role boundary uncertainty required')
        _require(np.all(roles[mask] > 0), 'Every eligible role must be explicit')
        certain = blocks(~uncertain).all(axis=(1, 3))
        for code in sorted(np.unique(roles[mask]).tolist()):
            masks['role_' + str(code)] = full & certain & blocks(roles == code).all(axis=(1, 3))
    _require(full.any(), 'No complete eligible target support')
    metadata = dict(source_spacing_m=source_spacing_m, target_spacing_m=target_spacing_m,
        source_shape=list(z.shape), target_shape=[h, w], eligible_source_cells=int(mask.sum()),
        cropped_edge_source_cells=int(mask.sum() - blocks(mask).sum()), complete_target_cells=int(full.sum()))
    return means, masks, metadata


def relative_descriptors(height_m, eligible, source_spacing_m, contract, *,
                         roles=None, role_boundary_uncertain=None,
                         target_spacing_m=50, lags_m=(50, 250, 1000)):
    """Read ground models into comparison summaries; never return Earth patches.

    Target cells require complete source blocks. Role-specific summaries also
    require a single role and no uncertain boundary. Lag differences require
    complete eligible line segments. Constant datum shifts cancel; unknown
    spatial error does not. These are not full slopes or window relief.
    """
    means, masks, metadata = _comparison_support(height_m, eligible, source_spacing_m, contract,
        roles=roles, role_boundary_uncertain=role_boundary_uncertain, target_spacing_m=target_spacing_m)
    _require(bool(lags_m) and all(type(lag) in (int, float) and np.isfinite(lag)
             and lag >= target_spacing_m and (lag / target_spacing_m).is_integer()
             for lag in lags_m), 'Lags must be positive whole target-cell steps')
    results = {}
    for role, good in masks.items():
        lag_results = {}
        for lag in lags_m:
            steps = int(lag / target_spacing_m)
            axes = {}
            for axis, direction in ((1, 'grid_x'), (0, 'grid_y')):
                if means.shape[axis] <= steps:
                    values = np.empty(0)
                else:
                    selection = _span_mask(good, steps, axis)
                    left, right = [slice(None)] * 2, [slice(None)] * 2
                    left[axis], right[axis] = slice(None, -steps), slice(steps, None)
                    values = (means[tuple(right)] - means[tuple(left)])[selection]
                axes[direction] = dict(pairs=int(values.size),
                    signed_difference_p05_p50_p95_m=_percentiles(values),
                    absolute_difference_p05_p50_p95_m=_percentiles(np.abs(values)))
            lag_results[str(lag)] = axes
        results[role] = dict(target_cells=int(good.sum()),
                            area_km2=float(good.sum() * target_spacing_m ** 2 / 1e6),
                            lags=lag_results)
    return dict(schema='relative-reference-descriptors-v1', permitted_use=USE,
                **metadata, roles=results,
                raw_source_patch_exported=False, calibrated_uncertainty=False,
                meaning='Eligible relative-height differences; not drainage topology, process rates or complete bank fidelity.')


def shape_descriptors(height_m, eligible, spacing_m, *, core=None,
                      role='landscape_context'):
    """Shape comparators on complete observed support, never filled exclusions.

    Pass an already qualified metric grid and its selected role mask (for Earth,
    use _comparison_support first). ``core`` is (row, column, height, width) in
    that grid. Filters use the surrounding frame before selecting the core.
    Results describe supported centers, not the entire requested rectangle.

    Preserve the nf15 3 km minimum, 1.5 km Gaussian, four-sigma truncation and
    2 m floor definition. Unknown floor classifications censor distance: an
    observed floor gives an upper bound, the nearest unknown gives a lower
    bound. Never estimate a population p90 from only short witnessed distances.
    This does not qualify sources, tune terrain or change the four referee gates.
    """
    from scipy import ndimage

    z, good = np.asarray(height_m), np.asarray(eligible)
    _require(z.ndim == 2 and min(z.shape) > 0 and good.shape == z.shape
             and good.dtype == np.dtype(bool), 'Matching nonempty 2D grid and boolean mask required')
    _require(np.isfinite(z[good]).all(), 'Eligible heights must be finite')
    spacing = np.asarray(spacing_m, dtype=float)
    if spacing.ndim == 0:
        spacing = np.repeat(spacing, 2)
    _require(spacing.shape == (2,) and np.isfinite(spacing).all() and (spacing > 0).all(),
             'Positive finite row and column spacing required')
    _require(isinstance(role, str) and bool(role), 'Explicit measurement role required')
    if core is None:
        core = (0, 0, *z.shape)
    _require(len(core) == 4 and all(type(v) is int for v in core), 'Integer core rectangle required')
    row, col, h, w = core
    _require(row >= 0 and col >= 0 and h > 0 and w > 0
             and row+h <= z.shape[0] and col+w <= z.shape[1], 'Core must be inside the observed frame')
    sl = (slice(row, row+h), slice(col, col+w))
    window = tuple(max(1, int(round(3000. / step))) for step in spacing)
    sigma = tuple(k / 2. for k in window)
    radius = tuple(int(4. * s + .5) for s in sigma)
    # Substitute only for safe arithmetic. No result depending on a substitute
    # or boundary extension is eligible. Propagate the EXACT two footprints.
    safe = np.where(good, z, 0.).astype(np.float64)
    minimum = ndimage.minimum_filter(safe, size=window, mode='constant', cval=0.)
    minimum_good = ndimage.minimum_filter(good.astype(np.uint8), size=window,
                                         mode='constant', cval=0).astype(bool)
    floor = ndimage.gaussian_filter(minimum, sigma=sigma, radius=radius,
                                    mode='constant', cval=0.)
    floor_good = ndimage.minimum_filter(minimum_good.astype(np.uint8),
        size=tuple(2*r+1 for r in radius), mode='constant', cval=0).astype(bool) & good
    above = safe - np.minimum(floor, safe)
    low = floor_good & (above < 2.)
    # Padding is essential: scipy's all-true EDT alone does not represent four
    # unknown frame boundaries. Unknown classifications can be floors anywhere.
    unknown_distance = ndimage.distance_transform_edt(
        np.pad(floor_good, 1, constant_values=False), sampling=spacing)[1:-1, 1:-1]
    distance = (ndimage.distance_transform_edt(~low, sampling=spacing)
                if low.any() else np.full(z.shape, np.inf))
    witnessed = floor_good & (distance < unknown_distance)
    selected = floor_good[sl]
    heights = above[sl][selected]
    upper = distance[sl][selected & ~low[sl]]
    lower = np.minimum(distance, unknown_distance)[sl][selected & ~low[sl]]

    def quantile(values, fraction):
        return float(np.quantile(values, fraction)) if values.size else None

    # Handle infinity without numpy's inf-inf interpolation; only a genuinely
    # finite bracketing pair can establish a finite quantile upper bound.
    def bounded_quantile(values, fraction):
        if not values.size:
            return None
        ordered = np.sort(values)
        index = (ordered.size-1)*fraction
        lo, hi = int(np.floor(index)), int(np.ceil(index))
        if not np.isfinite(ordered[hi]):
            return None
        return float(ordered[lo] + (index-lo)*(ordered[hi]-ordered[lo]))

    distance_lo, distance_hi = bounded_quantile(lower, .9), bounded_quantile(upper, .9)
    exact_distance = (distance_lo if distance_hi is not None and distance_lo == distance_hi else None)
    top, median = quantile(heights, .95), quantile(heights, .5)
    krel = tuple(max(1, int(round(1000. / step))) for step in spacing)
    relief_good = ndimage.minimum_filter(good.astype(np.uint8), size=krel,
                                         mode='constant', cval=0).astype(bool)
    relief = (ndimage.maximum_filter(safe, size=krel, mode='constant', cval=0.)
              - ndimage.minimum_filter(safe, size=krel, mode='constant', cval=0.))
    # Match the old 500 m lattice inside the requested comparison window, with
    # a complete floor footprint as well as the smaller relief footprint.
    sample = np.zeros((h, w), bool)
    sample[krel[0]:h-krel[0]:max(1, krel[0]//2),
           krel[1]:w-krel[1]:max(1, krel[1]//2)] = True
    relief_values = relief[sl][sample & selected & relief_good[sl]]
    rel = quantile(relief_values, .5)
    bands = {}
    edges = (0., 100., 250., 500., 1000., 2000., 4000., np.inf)
    for lo, hi in zip(edges[:-1], edges[1:]):
        take = (witnessed[sl] & selected & ~low[sl]
                & (distance[sl] > lo) & (distance[sl] <= hi))
        value = quantile(above[sl][take], .5)
        bands[str(int(lo)) + ('+' if not np.isfinite(hi) else '-' + str(int(hi)))] = dict(
            witnessed_cells=int(take.sum()), height_m=value,
            height_over_top=value/top if value is not None and top else None)
    cells = int(selected.sum())
    metrics = dict(valley_floor_share=float(low[sl][selected].mean()) if cells else None,
        height_above_floor_p50_m=median, height_above_floor_p95_m=top,
        distance_to_valley_floor_p90_m=exact_distance, relief_1km_median_m=rel)
    return dict(schema='complete-support-shape-v1', role=role, frame_shape=list(z.shape),
        core=list(core), spacing_m=spacing.tolist(),
        definition=dict(minimum_window_cells=list(window), gaussian_sigma_cells=list(sigma),
            gaussian_radius_cells=list(radius), floor_threshold_m=2.,
            relief_window_cells=list(krel), boundary='unknown, never padded observations'),
        support=dict(requested_cells=h*w, eligible_core_cells=int(good[sl].sum()),
            complete_floor_cells=cells, complete_floor_share=cells/(h*w),
            nonfloor_cells=int(upper.size), witnessed_nonfloor_cells=int((witnessed[sl] & selected & ~low[sl]).sum()),
            censored_nonfloor_cells=int((selected & ~low[sl] & ~witnessed[sl]).sum()),
            relief_centres=int(relief_values.size)), metrics=metrics,
        distance_p90_bounds_m=dict(lower=distance_lo, upper=distance_hi,
            upper_unbounded=bool(upper.size and distance_hi is None),
            status=('exact' if exact_distance is not None else
                    'no_nonfloor_support' if not upper.size else 'censored_by_unknown_floor_support')),
        ratios=dict(median_over_top=median/top if top else None,
            top_over_relief=top/rel if top is not None and rel else None),
        witnessed_distance_bands=bands, raw_source_patch_exported=False,
        complete_contributor_support=True, scientific_acceptance=False,
        meaning='Comparators on the explicitly supported subset; not whole-window or district acceptance.')
