"""Network-first fluvial constructor: drainage tree first, relief built upward from it.

Experimental component, 15 November 2026. Not scientific terrain acceptance and not a production
release. It replaces the order "noise heights, channel stamp, then projection onto drainable fields"
whose failure is recorded in NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.

Construction:
1. Every authored interior fixed cell gets a trunk to a lower context cell, with heights
   interpolated strictly between the two fixed heights.
2. A least-cost forest grows from all fixed cells and trunks over the editable cells. The seeded
   noise is used as a routing cost (erodibility), never as a height.
3. Drainage area is accumulated on that forest. Cells below a channel threshold are hillslope.
4. Channel cells rise from their joined root with a slope that falls with area.
5. Hillslope cells take the least slope-weighted distance to the nearest channel or root (an
   eikonal surface): its gradient is the local target slope, every cell has a lower parent, and
   neighbouring cells cannot disagree by more than one slope step. A smooth roll-over replaces a
   hard cap near the hillslope budget; the registered upper limit still bounds everything.

The result drains by construction. No error against any requested noise surface exists.
Heuristic geometry only: no erosion rates, no calibrated physics, no Earth patches.
"""
import numpy as np
from numba import njit
from scipy import ndimage
import cearoi_erosion_v4 as erosion


def _require(test, message):
    if not test:
        raise ValueError(message)


@njit(cache=True)
def _grow(cost, root, usable, v0, v1, v2, v3, h, w):
    """Least-cost forest from root cells over usable cells. Returns receiver, settle order, step m."""
    n = cost.size
    best = np.full(n, np.inf)
    receiver = np.full(n, -1, np.int64)
    step = np.zeros(n)
    order = np.empty(n, np.int64)
    settled = np.zeros(n, np.uint8)
    hz = np.empty(9*n, np.float64)
    hi = np.empty(9*n, np.int32)
    size = count = 0
    for i in range(n):
        if root[i]:
            best[i] = 0.
            size = erosion._heap_push(hz, hi, size, 0., i)
    while size:
        level, parent, size = erosion._heap_pop(hz, hi, size)
        if settled[parent]:
            continue
        settled[parent] = 1
        order[count] = parent
        count += 1
        py, px = parent//w, parent % w
        for d in range(8):
            dy, dx = erosion.D8_DY[d], erosion.D8_DX[d]
            y, x = py+dy, px+dx
            if not (0 <= y < h and 0 <= x < w):
                continue
            child = y*w+x
            if settled[child] or root[child] or not usable[child]:
                continue
            length = erosion._step_len_m(v0, v1, v2, v3, child, -dy, -dx)
            value = level+length*cost[child]
            if value < best[child]:
                best[child] = value
                receiver[child] = parent
                step[child] = length
                size = erosion._heap_push(hz, hi, size, value, child)
    return receiver, order[:count].copy(), step, best


@njit(cache=True)
def _accumulate(receiver, order, cell_area):
    area = cell_area.copy()
    for k in range(len(order)-1, -1, -1):
        node = order[k]
        parent = receiver[node]
        if parent >= 0:
            area[parent] += area[node]
    return area


@njit(cache=True)
def _channel_rise(receiver, order, step, area, threshold, concavity, slope, is_root):
    channel = np.zeros(area.size)
    for node in order:
        parent = receiver[node]
        if parent < 0 or is_root[node]:
            continue
        channel[node] = channel[parent]
        if area[node] >= threshold:
            channel[node] += slope*(threshold/area[node])**concavity*step[node]
    return channel


@njit(cache=True)
def _strict(z, upper, receiver, order, is_root, apply):
    """Restore float32 strict descent along the forest for channel cells below the cap."""
    changed = 0
    for node in order:
        parent = receiver[node]
        if parent < 0 or is_root[node] or not apply[node]:
            continue
        if z[node] <= z[parent] and z[node] < upper[node]:
            value = np.nextafter(z[parent], np.float32(np.inf))
            z[node] = value if value <= upper[node] else upper[node]
            changed += 1
    return changed


def interior_minima(z, ports):
    """Cells that are not ports and have no strictly lower D8 neighbour."""
    h, w = z.shape
    pad = np.pad(z, 1, constant_values=np.inf)
    lowest = np.full(z.shape, np.inf, z.dtype)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                lowest = np.minimum(lowest, pad[1+dy:1+dy+h, 1+dx:1+dx+w])
    return (lowest >= z) & ~ports


def construct(base, authored_fixed, context_fixed, ports, geometry, noise, control_distance_m, *,
              targets, max_raise_m, max_lower_m, taper_m, channel_relief_share=.25, concavity=.45,
              cost_contrast=1., hillslope_quantile=.9, rollover_start=.6, hillslope_measure='straight', design_relief_m=None):
    """Build one drainable fluvial component. Returns (height float32, stages, report).

    channel_relief_share, concavity, cost_contrast and hillslope_quantile are declared heuristics.
    Slope, slope spread and hillslope length come from the scalar targets and the raise limit.

    hillslope_measure selects what the channel threshold is calibrated on. 'straight' (default, the
    nf15 probe_r4 form) uses straight distance to the nearest channel at the median slope. 'travel'
    uses the slope-weighted rise the hillslope solve will actually spend, so the steep part of the
    surface stays inside the height budget instead of being flattened by the roll-over (nf15 probe_r7).
    'travel' was tested on seven transfer cases (nf15 probe_r8) and is NOT adopted: it lifts both slope
    measures but halves the channel spacing and drops Hurst below range on three of four seeds.

    design_relief_m separates the relief the network is laid out for from the room it may use. None
    (default) keeps the probe_r4 form, where the raise limit plays both parts. When given, channel
    relief and hillslope length come from design_relief_m and the roll-over uses the whole room left
    under max_raise_m, so extra room lets steep ground keep climbing in place of lengthening slopes.
    """
    z0 = np.asarray(base)
    _require(z0.ndim == 2 and z0.dtype == np.float32 and np.isfinite(z0).all(), 'Finite float32 base required')
    shape = z0.shape
    h, w = shape
    n = z0.size
    masks = [np.asarray(m) for m in (authored_fixed, context_fixed, ports)]
    _require(all(m.shape == shape and m.dtype == bool for m in masks), 'Registered boolean masks required')
    authored, context, outlets = masks
    fixed = authored | context
    _require(outlets.any() and context[outlets].all() and not (authored & context).any() and (~fixed).any(),
             'Ports inside the fixed context and editable support required')
    field = np.asarray(noise, float)
    distance = np.asarray(control_distance_m, float)
    _require(field.shape == shape and distance.shape == shape and np.isfinite(field).all() and np.isfinite(distance).all(),
             'Registered noise and control distance required')
    keys = {'slope_p50_deg', 'slope_p90_deg', 'relief_1km_mw_m', 'structure_hurst'}
    _require(isinstance(targets, dict) and set(targets) == keys, 'Four scalar targets required')
    _require(0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90, 'Unsupported slope targets')
    for value in (max_raise_m, max_lower_m, taper_m):
        _require(type(value) in (int, float) and np.isfinite(value) and value > 0, 'Positive limits required')
    _require(0 < channel_relief_share < 1 and 0 < concavity < 1 and cost_contrast >= 0 and 0 < hillslope_quantile < 1 and 0 < rollover_start < 1,
             'Unsupported heuristic')
    _require(hillslope_measure in ('straight', 'travel'), 'Unsupported hillslope measure')
    _require(design_relief_m is None or (type(design_relief_m) in (int, float) and 0 < design_relief_m <= max_raise_m),
             'Design relief must be positive and within the raise limit')
    design = max_raise_m if design_relief_m is None else design_relief_m
    vectors = [np.ascontiguousarray(np.asarray(geometry[k], float).ravel()) for k in ('gyy', 'gxy', 'gyx', 'gxx')]
    cell_area = np.ascontiguousarray(np.asarray(geometry['area_km2'], float).ravel())*1e6
    _require(all(v.size == n and np.isfinite(v).all() for v in vectors) and np.all(cell_area > 0), 'Registered metric required')

    t = np.clip(distance/taper_m, 0, 1)
    taper = t*t*(3-2*t)
    upper = (z0.astype(float)+max_raise_m*taper).astype(np.float32)
    upper = np.where(upper.astype(float) > z0.astype(float)+max_raise_m*taper, np.nextafter(upper, np.float32(-np.inf)), upper)
    lower = (z0.astype(float)-max_lower_m*taper).astype(np.float32)
    lower = np.where(lower.astype(float) < z0.astype(float)-max_lower_m*taper, np.nextafter(lower, np.float32(np.inf)), lower)
    upper[fixed] = lower[fixed] = z0[fixed]

    cost = np.ascontiguousarray(np.exp(cost_contrast*field).ravel())
    free = np.ascontiguousarray((~fixed).ravel())
    zf = z0.ravel()
    root_level = np.where(fixed.ravel(), zf.astype(float), np.nan)
    is_root = np.ascontiguousarray(fixed.ravel().copy())
    trunk_receiver = np.full(n, -1, np.int64)
    trunks = []
    # Lowest authored cell first, so a later trunk may join an earlier one.
    for cell in sorted(np.flatnonzero(authored.ravel()), key=lambda i: (float(zf[i]), int(i))):
        eligible = is_root & (root_level < float(zf[cell])) & (np.arange(n) != cell)
        usable = free.copy()
        usable[cell] = True
        receiver, _, step, _ = _grow(cost, np.ascontiguousarray(eligible), np.ascontiguousarray(usable & ~is_root | (np.arange(n) == cell)), *vectors, h, w)
        _require(receiver[cell] >= 0, 'Authored fixed cell has no descending route to lower fixed support')
        path = [int(cell)]
        while receiver[path[-1]] >= 0:
            path.append(int(receiver[path[-1]]))
        end = path[-1]
        lengths = np.array([step[i] for i in path[:-1]])
        upstream = np.cumsum(lengths[::-1])[::-1]              # distance from each path cell to the end
        total = float(upstream[0])
        top, bottom = float(zf[cell]), float(root_level[end])
        for k, node in enumerate(path[1:-1], start=1):
            value = np.float32(bottom+(top-bottom)*float(upstream[k])/total)
            _require(lower.ravel()[node] <= value <= upper.ravel()[node], 'Trunk leaves the registered limits')
            root_level[node] = float(value)
            is_root[node] = True
        for a, b in zip(path[:-1], path[1:]):
            trunk_receiver[a] = b
        levels = np.array([float(zf[cell])]+[root_level[i] for i in path[1:]])
        _require(np.all(np.diff(levels) < 0), 'Trunk is not strictly descending in float32')
        trunks.append(dict(start=int(cell), end=int(end), cells=len(path), length_m=total, fall_m=top-bottom))

    receiver, order, step, _ = _grow(cost, is_root, free, *vectors, h, w)
    _require(len(order) == n, 'Editable support is not connected to fixed support')
    area = _accumulate(receiver, order, cell_area)
    slope = float(np.tan(np.radians(targets['slope_p50_deg'])))
    sigma = float(np.log(np.tan(np.radians(targets['slope_p90_deg']))/slope)/1.2815515655446004)
    local = np.exp(sigma*field.ravel())
    length_budget = (1-channel_relief_share)*design
    hill_budget = length_budget if design_relief_m is None else max_raise_m-channel_relief_share*design
    wanted = length_budget/slope
    grown = free & ~is_root
    candidates = np.unique(np.geomspace(4*float(np.median(cell_area)), max(8*float(np.median(cell_area)), float(area[grown].max())/8), 40))
    scores = []
    # Straight distance to the nearest channel or root, not tree path length: the forest wanders,
    # so path length overstates the half-width that the hillslope solve actually sees (nf15 probe_r2).
    spacing = float(np.sqrt(np.median(cell_area)))
    for threshold in candidates:
        hillslope = grown & (area < threshold)
        if not hillslope.any():
            scores.append(0.)
        elif hillslope_measure == 'straight':
            away = ndimage.distance_transform_edt(hillslope.reshape(shape))*spacing
            scores.append(float(np.quantile(away[hillslope.reshape(shape)], hillslope_quantile)))
        else:
            _, _, _, spent = _grow(np.ascontiguousarray(slope*local), np.ascontiguousarray(~hillslope), np.ascontiguousarray(hillslope), *vectors, h, w)
            scores.append(float(np.quantile(spent[hillslope], hillslope_quantile)))
    goal = (wanted if hillslope_measure == 'straight' else hill_budget)*hillslope_quantile
    pick = int(np.argmin(abs(np.array(scores)-goal)))
    threshold = float(candidates[pick])
    channel = _channel_rise(receiver, order, step, area, threshold, concavity, slope, is_root)
    channel_cells = grown & (area >= threshold)
    peak = float(channel[grown].max())
    scale = min(1., channel_relief_share*design/peak) if peak > 0 else 1.
    level = root_level.copy()
    for node in order:
        if receiver[node] >= 0 and not is_root[node]:
            level[node] = level[receiver[node]]
    _require(np.isfinite(level).all(), 'Unassigned root level')
    hillslope_cells = grown & (area < threshold)
    reach = float(scores[pick])/hillslope_quantile
    base_level = level+scale*channel
    # Slope-weighted distance from channels and roots. The channel rise of the joined cell carries up.
    hill_receiver, hill_order, _, travel = _grow(np.ascontiguousarray(slope*local), np.ascontiguousarray(~hillslope_cells),
                                                 np.ascontiguousarray(hillslope_cells), *vectors, h, w)
    _require(len(hill_order) == n, 'Hillslope cells are not connected to a channel')
    joined = base_level.copy()
    for node in hill_order:
        if hillslope_cells[node]:
            joined[node] = joined[hill_receiver[node]]
    knee = rollover_start*hill_budget
    span = hill_budget-knee
    rolled = np.where(travel <= knee, travel, knee+span*(1-np.exp(-(np.maximum(travel, knee)-knee)/span)))
    raw = np.where(hillslope_cells, joined+rolled, base_level)
    height = np.minimum(raw, upper.ravel().astype(float)).astype(np.float32)
    height = np.minimum(height, upper.ravel())
    height[is_root] = root_level[is_root].astype(np.float32)
    height[fixed.ravel()] = zf[fixed.ravel()]
    capped = grown & (raw >= upper.ravel().astype(float))
    adjusted = _strict(height, upper.ravel(), receiver, order, is_root, np.ascontiguousarray(channel_cells))
    adjusted += _strict(height, upper.ravel(), hill_receiver, hill_order, np.ascontiguousarray(~hillslope_cells), np.ascontiguousarray(hillslope_cells))
    height = height.reshape(shape)
    _require(np.array_equal(height[fixed], z0[fixed]) and np.all(height >= lower) and np.all(height <= upper),
             'Constructed heights leave the registered limits')
    minima = interior_minima(height, outlets)
    forest = np.where(hillslope_cells, hill_receiver, receiver)
    forest[trunk_receiver >= 0] = trunk_receiver[trunk_receiver >= 0]
    report = dict(method='network_first_v1', cells=n, fixed_cells=int(fixed.sum()), trunk_cells=int(is_root.sum()-fixed.sum()), trunks=trunks,
        channel_threshold_m2=threshold, channel_threshold_candidates=len(candidates), channel_cells=int(channel_cells.sum()),
        hillslope_cells=int(hillslope_cells.sum()), hillslope_length_target_m=wanted, hillslope_length_quantile=hillslope_quantile,
        design_relief_m=design_relief_m, hillslope_measure=hillslope_measure, threshold_score=scores[pick], threshold_goal=goal,
        channel_distance_at_quantile_m=float(np.quantile((ndimage.distance_transform_edt(hillslope_cells.reshape(shape))*spacing)[hillslope_cells.reshape(shape)], hillslope_quantile)),
        hillslope_reach_m=reach, hillslope_slope=slope, hillslope_log_sigma=sigma, hillslope_budget_m=hill_budget, rollover_knee_m=knee,
        rolled_cells=int((hillslope_cells & (travel > knee)).sum()),
        channel_rise_unscaled_max_m=peak, channel_scale=scale, channel_rise_max_m=scale*peak,
        capped_cells=int(capped.sum()), capped_share_of_grown=float(capped.sum()/grown.sum()), strictness_adjusted_cells=int(adjusted),
        interior_minima=int(minima.sum()), drains_by_construction=bool(not minima.any()),
        heuristics=dict(channel_relief_share=channel_relief_share, concavity=concavity, cost_contrast=cost_contrast,
            hillslope_quantile=hillslope_quantile, rollover_start=rollover_start),
        physical_erosion_steps=0, error_reference=None, scientific_acceptance=False, production_authorized=False)
    stages = dict(receiver=forest.reshape(shape).astype(np.int32), drainage_area_m2=area.reshape(shape), channel=channel_cells.reshape(shape),
        root=is_root.reshape(shape), root_level_m=level.reshape(shape).astype(np.float32), channel_rise_m=(scale*channel).reshape(shape).astype(np.float32),
        hillslope_cells=hillslope_cells.reshape(shape), hillslope_travel_m=np.where(hillslope_cells, travel, 0.).reshape(shape).astype(np.float32),
        upper_m=upper, lower_m=lower, capped=capped.reshape(shape), interior_minima=minima)
    return height, stages, report
