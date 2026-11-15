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
    # The float64 sum can itself round away a sub-ULP part of drop.
    # Judge the represented difference, not only the rounded sum.
    if np.float64(rounded) - np.float64(value) < drop:
        rounded = np.nextafter(rounded, np.float32(np.inf))
    return rounded


@njit(cache=True)
def _inward_down(value, drop):
    exact = np.float64(value) - drop
    rounded = np.float32(exact)
    if np.float64(rounded) > exact:
        rounded = np.nextafter(rounded, np.float32(-np.inf))
    if rounded >= value:
        rounded = np.nextafter(value, np.float32(-np.inf))
    if np.float64(value) - np.float64(rounded) < drop:
        rounded = np.nextafter(rounded, np.float32(-np.inf))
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


@njit(cache=True)
def _meld_selection_heap(a, b, left, right, rank, value, stack):
    depth = 0
    while a >= 0 and b >= 0:
        if value[a] > value[b] or (value[a] == value[b] and a > b):
            a, b = b, a
        if depth == len(stack):
            raise ValueError('Selection heap spine exceeds bounded workspace')
        stack[depth] = a
        depth += 1
        a = right[a]
    root = a if a >= 0 else b
    while depth:
        depth -= 1
        node = stack[depth]
        right[node] = root
        lrank = rank[left[node]] if left[node] >= 0 else 0
        rrank = rank[right[node]] if right[node] >= 0 else 0
        if lrank < rrank:
            left[node], right[node] = right[node], left[node]
        rank[node] = (rank[right[node]] if right[node] >= 0 else 0) + 1
        root = node
    return root


@njit(cache=True)
def _least_squares_forest(desired, lower, upper, receiver, order, drops):
    """Continuous bounded L2 selection on one rooted forest, before rounding.

    Original target sums are retained even when a bound clips the block mean.
    Pool only the least-valued adjacent child block. Arbitrary pooling order
    is invalid on a branching tree. All keys are immutable while in a heap.
    Named arrays plus return use 72*N+256 bytes, excluding caller/runtime.
    Priority pooling follows the tree algorithm discussed in section 4.1 of
    https://web.eecs.umich.edu/~qstout/pap/StrictIso.pdf; hard interval bounds
    are handled by minimizing each block's original quadratic on their union
    of constraints (the intersection of intervals).
    """
    n = len(desired)
    offset = np.zeros(n, np.float64)
    for k in range(n-1, -1, -1):
        node = order[k]
        parent = receiver[node]
        if parent >= 0:
            offset[node] = offset[parent] + drops[node]
    sums = desired.astype(np.float64) - offset
    lo = lower.astype(np.float64) - offset
    hi = upper.astype(np.float64) - offset
    value = np.minimum(np.maximum(sums, lo), hi)
    count = np.ones(n, np.int32)
    representative = np.arange(n, dtype=np.int32)
    frontier = np.full(n, -1, np.int32)
    left = np.full(n, -1, np.int32)
    right = np.full(n, -1, np.int32)
    rank = np.ones(n, np.int32)
    # Two leftist-heap right spines have fewer than 48 nodes at the caller's
    # maximum 11,864,181 cells. This workspace is independent of tree depth.
    stack = np.empty(64, np.int32)
    merges = 0
    for node in order:
        heap = frontier[node]
        while heap >= 0 and value[node] > value[heap]:
            child = heap
            heap = _meld_selection_heap(left[child], right[child], left, right, rank, value, stack)
            heap = _meld_selection_heap(heap, frontier[child], left, right, rank, value, stack)
            representative[child] = node
            sums[node] += sums[child]
            count[node] += count[child]
            lo[node] = max(lo[node], lo[child])
            hi[node] = min(hi[node], hi[child])
            if lo[node] > hi[node]:
                raise ValueError('Selection block has incompatible closed bounds')
            value[node] = min(max(sums[node]/count[node], lo[node]), hi[node])
            merges += 1
        frontier[node] = heap
        parent = receiver[node]
        if parent >= 0:
            frontier[parent] = _meld_selection_heap(frontier[parent], node, left, right, rank, value, stack)
    for k in range(n-1, -1, -1):
        node = order[k]
        if representative[node] != node:
            value[node] = value[representative[node]]
    return value + offset, merges


def _validate_witness(base, fixed, ports, receiver, order, drops, *, cell_limit=262144):
    z, locked, outlets = _inputs(base, fixed, ports)
    _require(type(cell_limit) is int and 0 < cell_limit <= 11864181
             and z.dtype == np.float32 and z.size <= cell_limit,
             'Witness construction exceeds its explicit float32 cell limit')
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


@njit(cache=True)
def _interval_flood(origin, lower, upper, ports, vectors, h, w, grade):
    """Least feasible levels over all D8 paths, with hard per-cell ceilings.

    Extend the existing erosion heap/metric kernel. Unlike fill_epsilon,
    finalize on pop: unequal edge costs can improve a queued cell. Strict
    positive, inward-rounded extensions make settled labels permanent.
    Every edge is considered once from its settled parent (at most 8N).
    """
    n = origin.size
    levels = np.full(n, np.inf, np.float32)
    receiver = np.full(n, -1, np.int32)
    drops = np.zeros(n, np.float64)
    order = np.empty(n, np.int64)
    settled = np.zeros(n, np.uint8)
    hz = np.empty(9*n, np.float64)
    hi = np.empty(9*n, np.int32)
    size = count = 0
    for i in range(n):
        if ports[i]:
            levels[i] = lower[i]
            size = erosion._heap_push(hz, hi, size, float(levels[i]), i)
    while size:
        level, parent, size = erosion._heap_pop(hz, hi, size)
        if settled[parent]:
            continue
        settled[parent] = 1
        order[count] = parent
        count += 1
        py, px = parent//w, parent%w
        for d in range(8):
            dy, dx = erosion.D8_DY[d], erosion.D8_DX[d]
            y, x = py+dy, px+dx
            if not (0 <= y < h and 0 <= x < w):
                continue
            child = y*w+x
            if settled[child] or ports[child]:
                continue
            length = erosion._step_len_m(vectors[0], vectors[1], vectors[2], vectors[3], child, -dy, -dx)
            drop = grade*length
            fall = float(origin[child])-float(origin[parent])
            if fall > 0:
                drop = min(drop, .5*fall)
            value = max(lower[child], _inward_up(np.float32(level), drop))
            if value <= upper[child] and value < levels[child]:
                levels[child] = value
                receiver[child] = parent
                drops[child] = drop
                size = erosion._heap_push(hz, hi, size, float(value), child)
    return levels, receiver, order[:count][::-1].copy(), drops


def _rounded_interval(lower, upper):
    lo, hi = lower.astype(np.float32), upper.astype(np.float32)
    lo = np.where(lo.astype(float) < lower, np.nextafter(lo, np.float32(np.inf)), lo)
    hi = np.where(hi.astype(float) > upper, np.nextafter(hi, np.float32(-np.inf)), hi)
    return lo, hi


def project_requested(origin, desired, fixed, ports, geometry, *, down_m, up_m, minimum_grade,
                      cell_limit=262144, selection="root_first", path_guidance="none"):
    """Select a receiving forest within actual bounds, guided by the request.

    First prove existence using all allowed intervals. Then bisect a uniform
    height-error bracket for 32 rounds, retaining only feasible certificates.
    This is bounded minimax guidance, not an exact optimizer or morphology
    claim. A feasible float32 request is returned exactly. Paths may go uphill
    in the incidental origin. Its descending edges only supply local grade
    fallbacks, as in baseline_witness; their directions are never compulsory.
    Explicit bounded_tree_l2 selects the continuous least-squares fit within
    that same forest/bracket, then restores exact float32 feasibility. The
    reported rounding adjustment separates it from an exact float32 optimum.

    Explicit request_floor guidance first preserves an exactly feasible clipped
    request. Otherwise it proposes one request-floor forest, closes it against
    the unchanged minimax intervals and uses the same L2 fit. Only a strict
    float32 squared-error improvement replaces the existing result. Provisional
    flood levels are not terrain. Explicit ceiling_guided additionally caps
    its preference floor by the existing feasible upper witness. This proves
    a new topology can fit inside the original error box, without privileging
    any coordinate, world or baseline direction. Both options are component-only.
    """
    _require(type(selection) is str and selection in ("root_first", "bounded_tree_l2"), "Unknown requested selection")
    _require(type(path_guidance) is str and path_guidance in ("none", "request_floor", "ceiling_guided"),
             'Unknown requested path guidance')
    _require(path_guidance == "none" or selection == "bounded_tree_l2",
             'Request-guided paths require bounded tree L2 selection')
    z, locked, outlets = _inputs(origin, fixed, ports)
    _require(path_guidance == "none" or z.size <= 262144,
             'Request-guided construction remains component-size only')
    # A producer may pass its already validated exact scope. This numerical
    # limit supplies no author authority; the adapter enforces the scope release.
    _require(type(cell_limit) is int and 0 < cell_limit <= 11864181
             and z.dtype == np.float32 and z.size <= cell_limit,
             'Requested construction exceeds its explicit float32 cell limit')
    wish = np.asarray(desired, dtype=np.float32)
    _require(wish.shape == z.shape and np.isfinite(wish).all(), 'Finite requested stage required')
    _require(type(minimum_grade) in (int, float) and np.isfinite(minimum_grade)
             and minimum_grade > 0, 'Positive local grade target required')
    vectors = tuple(np.asarray(geometry[k], dtype=float) for k in ('gyy','gxy','gyx','gxx'))
    _require(all(v.shape == z.shape and np.isfinite(v).all() for v in vectors)
             and np.all(abs(vectors[0]*vectors[3]-vectors[1]*vectors[2]) > 0),
             'Registered nondegenerate metric geometry required')
    vectors = tuple(v.ravel() for v in vectors)
    caps = []
    for cap in (down_m, up_m):
        v = np.asarray(cap, dtype=float)
        _require((v.ndim == 0 or v.shape == z.shape) and np.isfinite(v).all()
                 and np.all(v >= 0), 'Nonnegative registered adjustment budget required')
        caps.append(np.broadcast_to(v, z.shape).ravel())
    rawlo, rawhi = z.ravel().astype(float)-caps[0], z.ravel().astype(float)+caps[1]
    _require(np.isfinite(rawlo).all() and np.isfinite(rawhi).all(), 'Finite interval endpoints required')
    lower, upper = _rounded_interval(rawlo, rawhi)
    lower[locked.ravel()] = upper[locked.ravel()] = z.ravel()[locked.ravel()]
    wish = wish.copy().ravel()
    wish[locked.ravel()] = z.ravel()[locked.ravel()]
    _require(np.isfinite(lower).all() and np.isfinite(upper).all() and np.all(lower <= upper),
             'Infeasible requested intervals')
    def flood(lo, hi):
        return _interval_flood(z.ravel(), lo, hi, outlets.ravel(), vectors, *z.shape, minimum_grade)
    certificate = flood(lower, upper)
    _require(len(certificate[2]) == z.size, 'No drainage path within declared height intervals')
    def trial(error):
        lo, hi = _rounded_interval(np.maximum(lower.astype(float), wish.astype(float)-error),
                                   np.minimum(upper.astype(float), wish.astype(float)+error))
        if np.any(lo > hi):
            return None
        candidate = flood(lo, hi)
        return (candidate, lo, hi) if len(candidate[2]) == z.size else None
    best = trial(0.)
    left = right = 0.
    iterations = 0
    if best is None:
        right = float(np.max(abs(certificate[0].astype(float)-wish)))
        best = trial(right)
        _require(best is not None, 'Feasible error bracket lost')
        for _ in range(32):
            middle = .5*(left+right)
            candidate = trial(middle)
            iterations += 1
            if candidate is None:
                left = middle
            else:
                right, best = middle, candidate
    (feasible, receiver, order, drops), lo, hi = best
    _validate_witness(feasible.reshape(z.shape), locked, outlets, receiver, order, drops, cell_limit=cell_limit)
    if path_guidance != "none":
        open_lo, open_hi = lo.copy(), hi.copy()
    lo, hi = _close_witness_intervals(lo, hi, receiver, order, drops)
    selection_report = {}
    if selection == "bounded_tree_l2":
        continuous, merges = _least_squares_forest(wish, lo, hi, receiver, order, drops)
        rounded = np.minimum(np.maximum(continuous, lo), hi).astype(np.float32)
        result = _select_witness(rounded, lo, hi, receiver, order, drops)
        selection_report = dict(selection=selection,
            selection_objective='unweighted squared request error on the selected forest',
            selection_continuous_blocks_pooled=int(merges),
            selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))),
            selection_exact_float32_optimizer=False,
            selection_named_array_bytes_upper_bound=72*z.size+256)
    else:
        result = _select_witness(wish, lo, hi, receiver, order, drops)
    if path_guidance != "none":
        # These additions are bounded linear arrays. The conservative extra
        # named-array allowance is 256N+1024 bytes, excluding native workspace
        # and the caller's existing arrays. No whole-producer bound is claimed.
        del continuous, rounded
        baseline_sse = float(np.sum((result.astype(float)-wish)**2))
        baseline_error = float(np.max(abs(result.astype(float)-wish)))
        guidance = dict(path_guidance=path_guidance, guidance_selected='baseline',
            guidance_baseline_sse=baseline_sse, guidance_final_sse=baseline_sse,
            guidance_additional_named_bytes_bound=256*z.size+1024,
            guidance_pointwise_squared_error_bound_attained=False)
        clipped = np.clip(wish, lower, upper)
        exact = flood(clipped, clipped)
        if len(exact[2]) == z.size:
            result = clipped
            _, receiver, order, drops = exact
            lo, hi = _close_witness_intervals(lower, upper, receiver, order, drops)
            guidance.update(guidance_selected='exact_clipped_request',
                guidance_pointwise_squared_error_bound_attained=True)
            selection_report.update(selection_continuous_blocks_pooled=0,
                selection_max_rounding_adjustment_m=0.)
        else:
            del exact
            proposal = flood(clipped, np.full(z.size, np.finfo(np.float32).max, np.float32))
            if len(proposal[2]) != z.size or not np.isfinite(proposal[0]).all():
                guidance['guidance_rejection'] = 'incomplete_provisional_forest'
            else:
                _, pr, po, pd = proposal
                pl, ph = _close_witness_intervals(open_lo, open_hi, pr, po, pd)
                if not np.all(pl <= ph):
                    guidance['guidance_rejection'] = 'infeasible_topology_intervals'
                    guidance['guidance_conflicting_cells'] = int(np.sum(pl > ph))
                else:
                    fitted, pooled = _least_squares_forest(wish, pl, ph, pr, po, pd)
                    projected = _select_witness(np.clip(fitted, pl, ph).astype(np.float32), pl, ph, pr, po, pd)
                    proposed_sse = float(np.sum((projected.astype(float)-wish)**2))
                    proposed_error = float(np.max(abs(projected.astype(float)-wish)))
                    guidance['guidance_proposed_sse'] = proposed_sse
                    if proposed_sse < baseline_sse and proposed_error <= baseline_error:
                        result, lo, hi, receiver, order, drops = projected, pl, ph, pr, po, pd
                        guidance['guidance_selected'] = 'request_floor_topology'
                        selection_report.update(selection_continuous_blocks_pooled=int(pooled),
                            selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-fitted))))
                    else:
                        guidance['guidance_rejection'] = 'no_strict_error_improvement'
        if path_guidance == "ceiling_guided":
            # The selected closed upper field H satisfies the retained forest.
            # L <= G=clip(request,L,H) <= H <= U. Therefore [G,U] contains
            # a feasible witness, and a complete flood must exist. Close its
            # new forest against the ORIGINAL [L,U], not the preference G.
            # Peak named arrays include retained proposal and L2 workspace:
            # conservative extra allowance 512N+2048, native workspace excluded.
            guidance['guidance_additional_named_bytes_bound'] = 512*z.size+2048
            guidance['ceiling_guidance_attempted'] = False
            if not guidance['guidance_pointwise_squared_error_bound_attained']:
                edge = receiver >= 0
                _require(np.all(hi >= open_lo) and np.all(hi <= open_hi)
                         and np.array_equal(hi[locked.ravel()], z.ravel()[locked.ravel()])
                         and np.all(hi[edge].astype(float)-hi[receiver[edge]] >= drops[edge]),
                         'Ceiling guidance requires a feasible retained upper witness')
                preference = np.minimum(np.maximum(wish, open_lo), hi)
                proposal = flood(preference, open_hi)
                _require(len(proposal[2]) == z.size and np.isfinite(proposal[0]).all(),
                         'Ceiling-guided feasible topology lost')
                _, pr, po, pd = proposal
                pl, ph = _close_witness_intervals(open_lo, open_hi, pr, po, pd)
                _require(np.all(pl <= ph), 'Ceiling-guided original intervals conflict')
                fitted, pooled = _least_squares_forest(wish, pl, ph, pr, po, pd)
                projected = _select_witness(np.clip(fitted, pl, ph).astype(np.float32), pl, ph, pr, po, pd)
                prior_sse = float(np.sum((result.astype(float)-wish)**2))
                prior_error = float(np.max(abs(result.astype(float)-wish)))
                proposed_sse = float(np.sum((projected.astype(float)-wish)**2))
                proposed_error = float(np.max(abs(projected.astype(float)-wish)))
                accepted = proposed_sse < prior_sse and proposed_error <= prior_error
                guidance.update(ceiling_guidance_attempted=True, ceiling_guidance_accepted=accepted,
                    ceiling_prior_sse=prior_sse, ceiling_proposed_sse=proposed_sse,
                    ceiling_prior_maximum_error_m=prior_error,
                    ceiling_proposed_maximum_error_m=proposed_error,
                    ceiling_complete_cells=int(len(po)), ceiling_conflicts=0)
                if accepted:
                    # Retain the first proposal's rejection under an unambiguous
                    # historical name; it is not a rejection of this selection.
                    for key in ('guidance_rejection', 'guidance_conflicting_cells'):
                        if key in guidance:
                            guidance['request_floor_'+key] = guidance.pop(key)
                    result, lo, hi, receiver, order, drops = projected, pl, ph, pr, po, pd
                    guidance['guidance_selected'] = 'ceiling_guided_topology'
                    selection_report.update(selection_continuous_blocks_pooled=int(pooled),
                        selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-fitted))))
        _require(float(np.max(abs(result.astype(float)-wish))) <= baseline_error,
                 'Request-guided selection worsened the maximum error')
        guidance['guidance_final_sse'] = float(np.sum((result.astype(float)-wish)**2))
        _require(guidance['guidance_final_sse'] <= baseline_sse,
                 'Request-guided selection worsened squared error')
        selection_report.update(guidance)
    edge = receiver >= 0
    _require(np.all(result.astype(float) >= rawlo) and np.all(result.astype(float) <= rawhi)
             and np.array_equal(result[locked.ravel()], z.ravel()[locked.ravel()])
             and np.all(result[edge].astype(float)-result[receiver[edge]] >= drops[edge]),
             'Requested selection violated declared bounds')
    ids = np.flatnonzero(edge)
    y, x = np.divmod(ids, z.shape[1]); py, px = np.divmod(receiver[ids], z.shape[1])
    lengths = np.hypot((py-y)*vectors[0][ids]+(px-x)*vectors[2][ids],
                       (py-y)*vectors[1][ids]+(px-x)*vectors[3][ids])*1000.
    metadata = dict(target_grade=minimum_grade, adaptive_edges=int(np.sum(drops[ids] < minimum_grade*lengths)),
        minimum_witness_grade=float(np.min(drops[ids]/lengths)), metric_edge_units='metres',
        authored_river=False, universal_target_grade=False, baseline_directions_required=False,
        error_bracket_m=[left,right], error_search_iterations=iterations,
        maximum_request_error_m=float(np.max(abs(result.astype(float)-wish))),
        request_reference='float32 request with exact fixed controls', exact_optimizer=False, **selection_report)
    return (result.reshape(z.shape), lo.reshape(z.shape), hi.reshape(z.shape),
            receiver, drops, metadata)
