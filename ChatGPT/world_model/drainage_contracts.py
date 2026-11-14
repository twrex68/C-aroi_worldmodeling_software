"""Necessary cut-only constraints, not a promise of repair or realistic terrain.

Reuse the producer's D8 minimum-barrier flood. This cost field is diagnostic:
it must never replace heights, enlarge the cut cap, or become a terrain seed.
"""
import numpy as np
import cearoi_erosion_v4 as erosion

from .contracts import ContractError


def _require(test, message):
    if not test:
        raise ContractError(message)


def _inputs(height, fixed, ports):
    z, locked, outlets = map(np.asarray, (height, fixed, ports))
    _require(z.ndim == 2 and min(z.shape) >= 3 and z.size <= 13_000_000
             and np.issubdtype(z.dtype, np.floating) and np.isfinite(z).all(),
             'Finite bounded drainage field required')
    _require(locked.shape == outlets.shape == z.shape
             and locked.dtype == outlets.dtype == bool and outlets.any()
             and np.all(locked[outlets]), 'Fixed receiving ports required')
    _require(locked[[0, -1], :].all() and locked[:, [0, -1]].all(),
             'Complete fixed boundary required')
    return z, locked, outlets


def cut_barrier_bound(origin, fixed, ports, *, max_cut_m, floor_m):
    """Optimistic path cost under the actual per-cell incision lower bound.

    If this cost exceeds a cell's current height, no cut-only path can drain
    that cell. Equality is inconclusive: grade, path length and fixed-cell
    ordering are deliberately absent. Use strict comparison, no metre-scale
    tolerance that could hide small but real float32 barriers.
    """
    z, locked, outlets = _inputs(origin, fixed, ports)
    floor = np.asarray(floor_m)
    _require(type(max_cut_m) in (int, float) and np.isfinite(max_cut_m)
             and max_cut_m >= 0, 'Finite nonnegative cut cap required')
    _require(floor.shape == z.shape and np.isfinite(floor).all()
             and np.all(floor <= z), 'Receiving floor exceeds incision origin')
    lower = np.maximum(z.astype(np.float64) - max_cut_m, floor)
    lower[locked] = z[locked]
    return erosion.fill_epsilon(lower, outlets, 0., np.ones(8), False).reshape(z.shape)


def fixed_outflow_check(baseline, current, fixed, ports):
    """Keep a strict downhill neighbor witnessed in the registered baseline.

    This preserves local numerical continuation, not an authored river or a
    complete catchment. A changed neighbor may remain usable, but a newly
    invented downhill neighbor cannot substitute for the baseline witness.
    """
    base, locked, outlets = _inputs(baseline, fixed, ports)
    z = np.asarray(current)
    _require(z.shape == base.shape and np.isfinite(z).all(), 'Matching finite stage required')
    _require(np.array_equal(z[locked], base[locked]), 'Fixed heights changed')
    witnessed = np.zeros(base.shape, bool)
    retained = np.zeros(base.shape, bool)
    h, w = base.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == dx == 0:
                continue
            source = (slice(max(0, -dy), min(h, h-dy)), slice(max(0, -dx), min(w, w-dx)))
            target = (slice(max(0, dy), min(h, h+dy)), slice(max(0, dx), min(w, w+dx)))
            edge = base[target] < base[source]
            witnessed[source] |= edge
            retained[source] |= edge & (z[target] < z[source])
    required = locked & ~outlets
    return dict(required_cells=int(required.sum()),
                missing_baseline_witnesses=int((required & ~witnessed).sum()),
                lost_witnesses=int((required & witnessed & ~retained).sum()),
                passed=bool(np.all(witnessed[required]) and np.all(retained[required])))


def repair_preflight(baseline, stages, fixed, ports, *, max_cut_m):
    """Check the constructed stages before attempting cut-only connectivity."""
    carved = np.asarray(stages['carved_m'])
    bound = cut_barrier_bound(carved, fixed, ports, max_cut_m=max_cut_m,
                              floor_m=stages['feasibility_floor_m'])
    blocked = bound > carved
    witnesses = {name: fixed_outflow_check(baseline, stages[name], fixed, ports)
                 for name in ('initial_m', 'carved_m')}
    return dict(schema='cut-only-preflight-v1',
                passed=not bool(blocked.any()) and all(x['passed'] for x in witnesses.values()),
                cut_infeasible_cells=int(blocked.sum()),
                maximum_barrier_excess_m=float(np.max(bound-carved)),
                fixed_outflow=witnesses, cut_cap_m=float(max_cut_m),
                sufficient_for_drainage=False, scientific_acceptance=False,
                omitted_constraints=['positive grade', 'maximum breach length', 'fixed-cell endpoint ordering'])
