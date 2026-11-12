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


def _require(test, message):
    if not test:
        raise ContractError(message)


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
