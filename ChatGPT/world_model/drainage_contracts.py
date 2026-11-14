"""Necessary cut-only constraints, not a promise of repair or realistic terrain.

Reuse the producer's D8 minimum-barrier flood. This cost field is diagnostic:
it must never replace heights, enlarge the cut cap, or become a terrain seed.
"""
import numpy as np
import cearoi_erosion_v4 as erosion
from numba import njit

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


# REUSE CHECK: fp13/graded_interval_prototype proves the closure below;
# the existing _earth_forest_bounds/reconstruct uses one-sided path bounds,
# not two-sided intervals with fixed interior outflow and local metric drops.
# Extend this contract module and the next plains producer; no new runner.
@njit(cache=True)
def _inward_up(value, drop):
    exact = np.float64(value) + drop
    rounded = np.float32(exact)
    if np.float64(rounded) < exact:
        rounded = np.nextafter(rounded, np.float32(np.inf))
    if rounded <= value:
        rounded = np.nextafter(value, np.float32(np.inf))
    return rounded


@njit(cache=True)
def _inward_down(value, drop):
    exact = np.float64(value) - drop
    rounded = np.float32(exact)
    if np.float64(rounded) > exact:
        rounded = np.nextafter(rounded, np.float32(-np.inf))
    if rounded >= value:
        rounded = np.nextafter(value, np.float32(-np.inf))
    return rounded


@njit(cache=True)
def _close_witness_intervals(lower, upper, receiver, order, drops):
    lo, hi = lower.copy(), upper.copy()
    for node in order:
        parent = receiver[node]
        if parent >= 0:
            hi[parent] = min(hi[parent], _inward_down(hi[node], drops[node]))
    for k in range(len(order)-1, -1, -1):
        node = order[k]
        parent = receiver[node]
        if parent >= 0:
            lo[node] = max(lo[node], _inward_up(lo[parent], drops[node]))
    return lo, hi


@njit(cache=True)
def _select_witness(desired, lo, hi, receiver, order, drops):
    z = desired.copy()
    for k in range(len(order)-1, -1, -1):
        node = order[k]
        parent = receiver[node]
        floor = lo[node]
        if parent >= 0:
            floor = max(floor, _inward_up(z[parent], drops[node]))
        if floor > hi[node]:
            raise ValueError('Infeasible witness interval')
        z[node] = min(max(z[node], floor), hi[node])
    return z


def _validate_witness(base, fixed, ports, receiver, order, drops):
    z, locked, outlets = _inputs(base, fixed, ports)
    _require(z.dtype == np.float32 and z.size <= 262144,
             'Witness construction is limited to float32 component fixtures')
    r, seq, d = map(np.asarray, (receiver, order, drops))
    _require(r.shape == seq.shape == d.shape == (z.size,)
             and np.issubdtype(r.dtype, np.integer)
             and np.issubdtype(seq.dtype, np.integer), 'Registered witness arrays required')
    _require(np.all((r >= -1) & (r < z.size))
             and np.array_equal(np.sort(seq), np.arange(z.size))
             and np.array_equal(r < 0, outlets.ravel()), 'Complete outlet forest required')
    ids = np.flatnonzero(r >= 0)
    y, x = np.divmod(ids, z.shape[1])
    py, px = np.divmod(r[ids], z.shape[1])
    position = np.empty(z.size, np.int64)
    position[seq] = np.arange(z.size)
    _require(np.all(np.maximum(abs(y-py), abs(x-px)) == 1)
             and np.all(position[ids] < position[r[ids]]), 'Acyclic adjacent witness required')
    _require(np.isfinite(d).all() and np.all(d[ids] > 0)
             and np.all(z.ravel()[ids].astype(float)-z.ravel()[r[ids]] >= d[ids]),
             'Positive feasible witness drops required')
    return z, locked, r, seq, d


def baseline_witness(base, fixed, ports, geometry, *, minimum_grade):
    """Numerical D8 witness, not an authored river or universal grade claim."""
    z, locked, outlets = _inputs(base, fixed, ports)
    _require(z.dtype == np.float32 and z.size <= 262144,
             'Witness construction is limited to float32 component fixtures')
    _require(type(minimum_grade) in (int, float) and np.isfinite(minimum_grade)
             and minimum_grade > 0, 'Positive local grade target required')
    vectors = [np.asarray(geometry[k]) for k in ('gyy', 'gxy', 'gyx', 'gxx')]
    _require(all(v.shape == z.shape and np.isfinite(v).all() for v in vectors),
             'Registered finite geometry required')
    receiver, lengths = erosion.steepest_receivers(z.astype(float).ravel(), outlets.ravel(),
        *(v.astype(np.float32).ravel() for v in vectors), *z.shape, False)
    receiver = np.asarray(receiver)
    lengths = np.asarray(lengths, dtype=float)  # Router returns metres, not km.
    edge = receiver >= 0
    _require(np.all(lengths[edge] > 0) and np.isfinite(lengths).all(), 'Positive metric edges required')
    fall = np.zeros(z.size, float)
    fall[edge] = z.ravel()[edge].astype(float)-z.ravel()[receiver[edge]]
    drops = np.minimum(minimum_grade*lengths, .5*fall)
    order = np.argsort(-z.ravel(), kind='stable')
    _validate_witness(z, locked, outlets, receiver, order, drops)
    return receiver, order, drops, dict(target_grade=minimum_grade,
        adaptive_edges=int(np.count_nonzero(edge & (drops < minimum_grade*lengths))),
        minimum_witness_grade=float(np.min(drops[edge]/lengths[edge])),
        metric_edge_units='metres', authored_river=False, universal_target_grade=False)


def project_witness(origin, desired, fixed, ports, receiver, order, drops, *, down_m, up_m):
    """Greedy root-first feasible selection; neither optimal fitting nor erosion.

    Close inward-rounded intervals in both directions before selection. Fixed
    controls are singleton intervals. Every non-port has a strictly lower
    witness, so any strictly descending raw route must terminate at a port.
    """
    z, locked, r, seq, d = _validate_witness(origin, fixed, ports, receiver, order, drops)
    wish = np.asarray(desired)
    _require(wish.shape == z.shape and np.isfinite(wish).all(), 'Finite requested stage required')
    budgets = []
    for cap in (down_m, up_m):
        value = np.asarray(cap, dtype=float)
        _require(value.ndim == 0 or value.shape == z.shape, 'Registered adjustment budget required')
        _require(np.isfinite(value).all() and np.all(value >= 0), 'Nonnegative finite budget required')
        budgets.append(np.broadcast_to(value, z.shape).ravel())
    rawlo = z.ravel().astype(float)-budgets[0]
    rawhi = z.ravel().astype(float)+budgets[1]
    _require(np.isfinite(rawlo).all() and np.isfinite(rawhi).all(), 'Finite interval endpoints required')
    lo, hi = rawlo.astype(np.float32), rawhi.astype(np.float32)
    lo = np.where(lo.astype(float) < rawlo, np.nextafter(lo, np.float32(np.inf)), lo)
    hi = np.where(hi.astype(float) > rawhi, np.nextafter(hi, np.float32(-np.inf)), hi)
    lo[locked.ravel()] = hi[locked.ravel()] = z.ravel()[locked.ravel()]
    lo, hi = _close_witness_intervals(lo, hi, r, seq, d)
    _require(np.isfinite(lo).all() and np.isfinite(hi).all() and np.all(lo <= hi),
             'Infeasible witness intervals')
    result = _select_witness(wish.astype(np.float32).ravel(), lo, hi, r, seq, d)
    edge = r >= 0
    _require(np.all(result.astype(float) >= rawlo) and np.all(result.astype(float) <= rawhi)
             and np.array_equal(result[locked.ravel()], z.ravel()[locked.ravel()])
             and np.all(result[edge].astype(float)-result[r[edge]] >= d[edge]),
             'Witness selection violated declared bounds')
    return result.reshape(z.shape), lo.reshape(z.shape), hi.reshape(z.shape)
