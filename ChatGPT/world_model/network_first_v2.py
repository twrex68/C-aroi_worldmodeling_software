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
def _grow_surface(cost, root, usable, v0, v1, v2, v3, h, w, surface, start_level, room):
    """As _grow, with a bound on how far a valley floor may stand above the coarse surface.

    Each settled cell carries the floor level its route implies: the higher of its own coarse height and
    its receiver's level. A cell may join a receiver only if that level is within room[cell] of its coarse
    height. Routes are otherwise free, so the network wanders as on level ground, but no route can run
    far against a real slope or into a fixed cell that stands above it. (nf15 probe_r17 forbade every
    step against the slope instead, which left three grid directions and drew straight lines.)
    """
    n = cost.size
    best = np.full(n, np.inf)
    level = np.zeros(n)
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
            level[i] = start_level[i]
            size = erosion._heap_push(hz, hi, size, 0., i)
    while size:
        value, parent, size = erosion._heap_pop(hz, hi, size)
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
            floor = level[parent] if level[parent] > surface[child] else surface[child]
            if floor > surface[child]+room[child]:
                continue
            length = erosion._step_len_m(v0, v1, v2, v3, child, -dy, -dx)
            total = value+length*cost[child]
            if total < best[child]:
                best[child] = total
                level[child] = floor
                receiver[child] = parent
                step[child] = length
                size = erosion._heap_push(hz, hi, size, total, child)
    return receiver, order[:count].copy(), step, best


@njit(cache=True)
def _grow_levels(cost, root, usable, v0, v1, v2, v3, h, w, start, floor):
    """As _grow, but each root starts at its own height, so the result is one continuous surface.

    best[cell] is the lowest height reachable by climbing from any root at the local gradient
    (cost is a gradient here). Neighbouring cells can never differ by more than one gradient step,
    whichever roots they come from. Any cell with a finite start is a source at that height; a source
    that is not a root may still be lowered by lower ground beside it, so a small high valley floor
    next to a large low one comes down to meet it (nf15 probe_r34: the jumps that were left). (The joined form adds each cell's climb to the floor of its
    nearest root, which jumps where neighbouring roots sit at different levels: nf15 probe_r32.)
    floor is a height no cell is brought below (the coarse surface in floor_mode surface); pass
    minus infinity for none. A level is then the larger of the climb and the floor, which still never
    decreases along a route, so the same ordered sweep is exact.
    """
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
        if start[i] < np.inf:
            best[i] = start[i]
            size = erosion._heap_push(hz, hi, size, start[i], i)
    while size:
        value, parent, size = erosion._heap_pop(hz, hi, size)
        if settled[parent] or value > best[parent]:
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
            total = value+length*cost[child]
            if total < floor[child]:
                total = floor[child]
            if total < best[child]:
                best[child] = total
                receiver[child] = parent
                step[child] = length
                size = erosion._heap_push(hz, hi, size, total, child)
    return receiver, order[:count].copy(), step, best


@njit(cache=True)
def _surface_heights(surface, root_level, is_root, receiver, order, channel_rise, hillslope, hill_receiver, hill_order, rolled):
    """Heights that follow the coarse surface: never below it, and above the receiver by the designed step."""
    height = np.empty(surface.size)
    for node in order:
        if is_root[node]:
            height[node] = root_level[node]
        elif not hillslope[node]:
            parent = receiver[node]
            height[node] = max(surface[node], height[parent]+channel_rise[node]-channel_rise[parent])
    for node in hill_order:
        if hillslope[node]:
            parent = hill_receiver[node]
            height[node] = max(surface[node], height[parent]+rolled[node]-(rolled[parent] if hillslope[parent] else 0.))
    return height


@njit(cache=True)
def _lift_pits(z, upper, pits, h, w):
    """Raise each cell that smoothing left without a lower neighbour to just above its lowest neighbour.

    Such pits are centimetres deep. Lifting them is far gentler than lowering the route below them, which
    cut a trench metres deep where the route's next cell happened to stand high (nf15 probe_r38).
    Returns cells lifted and cells the upper limit would not let rise (left for _breach).
    """
    lifted = held = 0
    for cell in pits:
        y, x = cell//w, cell % w
        lowest = np.inf
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if (dy != 0 or dx != 0) and 0 <= y+dy < h and 0 <= x+dx < w:
                    value = z[(y+dy)*w+x+dx]
                    if value < lowest:
                        lowest = value
        if lowest < z[cell]:
            continue                                   # an earlier lift already gave it a way down
        target = np.nextafter(np.float32(lowest), np.float32(np.inf))
        if target <= upper[cell]:
            z[cell] = target
            lifted += 1
        else:
            held += 1
    return lifted, held


@njit(cache=True)
def _breach(z, parent_of, is_root, cells):
    """From each cell left without a lower neighbour, lower its receivers until the route descends again.

    Returns cells lowered and the number of routes that reach a fixed cell still too high (must be zero).
    """
    lowered = blocked = 0
    for start in cells:
        node = start
        while True:
            parent = parent_of[node]
            if is_root[node] or parent < 0:
                blocked += 1
                break
            if z[parent] < z[node]:
                break
            if is_root[parent]:
                blocked += 1
                break
            z[parent] = np.nextafter(z[node], np.float32(-np.inf))
            lowered += 1
            node = parent
    return lowered, blocked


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
def _channel_rise(receiver, order, step, area, threshold, concavity, slope, is_root, level_area, level_step):
    channel = np.zeros(area.size)
    for node in order:
        parent = receiver[node]
        if parent < 0 or is_root[node]:
            continue
        channel[node] = channel[parent]
        if area[node] >= level_area:
            channel[node] += level_step                # a few float32 steps, so a level reach still descends
        elif area[node] >= threshold:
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
              cost_contrast=1., hillslope_quantile=.9, rollover_start=.6, hillslope_measure='straight', design_relief_m=None,
              floor_mode='root', free_grade=.001, channel_profile='scaled', upland_ratio=None,
              hillslope_form='joined', diffusion_m=None, network_only=False, level_channel_quantile=None,
              texture_share=None, pit_repair_parent_m=None):
    """Build one drainable fluvial component. Returns (height float32, stages, report).

    channel_relief_share, concavity, cost_contrast and hillslope_quantile are declared heuristics.
    With pit_repair_parent_m, transport the shaped increments to the supplied native float64
    C2 parent and restore strict D8 drainage inside the translated limits. The returned height and
    bounds then use that same native datum. This pilot option requires a floors-follow surface
    without lowered authored trunks. The default keeps the historical float32 route.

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

    floor_mode selects where valley floors sit. 'root' (default, the verified probe_r4 and probe_r13
    form) gives every channel the level of the fixed cell it drains to; it needs a near-level base.
    'surface' lets floors follow the coarse base: no floor is set below the base; a floor may stand above
    it by at most the channel relief (channel_relief_share times the design relief) and never more than
    the registered upper limit allows, which bounds how far any route can run against a real slope; each
    cell stands above its receiver by the designed step; and where the upper limit leaves a cell without
    a lower neighbour, its receivers are lowered until the route descends again. free_grade is unused
    (kept so the probe_r17 call still parses) and no new constant is introduced.

    channel_profile selects how channels climb. 'scaled' (default, the verified form) shrinks every
    channel's rise by one factor so the longest fits the channel relief; small valleys then stay near
    the floor of large ones and the ground is mostly valley (nf15 probe_r21, probe_r22). 'saturating'
    lets each channel climb at its own area-dependent grade and level off smoothly at the channel
    relief, so headwater valleys reach upland height within a short distance and only large valleys
    stay low.

    upland_ratio (saturating profile only) is the height at which headwater valleys level off, as a
    share of the design relief. It is a measured quantity: on the qualified plains examples the ground
    more than a kilometre from a valley floor sits at about two thirds of the top height (nf15
    probe_r25). When given, hillslopes take the remaining share as their budget, with the existing
    roll-over, and channel_relief_share keeps only its other job of setting hillslope length. None
    leaves the level-off height tied to channel_relief_share (the probe_r23 form).

    hillslope_form selects how hillsides are built. 'joined' (default, the verified form) adds each
    cell's climb, with roll-over, to the floor of its nearest valley. 'envelope' builds one continuous
    surface rising at the local gradient from every valley floor at once: a deep valley's side climbs
    until it meets the ground of the higher valleys beside it, with no jump and no roll-over.
    'graded' (nf15 probe_r49, author D-22) keeps the joined surface and removes only its jumps: it is
    the highest surface that nowhere exceeds the joined one and nowhere climbs faster than the local
    hillside gradient. Low ground is unchanged; the high side of each jump is cut back to a ramp, as a
    valley side cuts back into an upland. Roll-over, upland height and small side valleys are kept.

    level_channel_quantile (saturating profile only; ri16, author D-30) lets large channels run level with
    their receiver (on the coarse surface in floor_mode surface) so that only smaller channels climb. The
    area above which a channel runs level is the largest for which that quantile of the summed rise of
    the climbing channel cells still fits under the level-off height. On a small frame no channel needs
    to run level and the result is unchanged; on a large one the rise is no longer pressed under the
    ceiling far from fixed ground (ri16 probe_r7). None (default) keeps every channel climbing.

    network_only=True stops after the trunk and forest searches and returns only a report of whether they
    connect every cell: a feasibility check that builds no heights (ri16, after the refused attempt 21).

    diffusion_m, when given, smooths the finished surface with a Gaussian of that length, the usual
    result of soil creep: it rounds crests and valley lines. Fixed cells and trunks keep their heights,
    limits are re-applied and descent along the drainage forest is restored.
    Tested on the fixture at 15, 30 and 75 m (nf15 probe_r35 to probe_r44) and NOT adopted: the envelope
    form already brings crest sharpness into the range of the real examples, and 30 m or more
    over-smooths. It stays as a tested option.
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
    _require(floor_mode in ('root', 'surface') and type(free_grade) in (int, float) and 0 <= free_grade < 1,
             'Unsupported floor mode')
    _require(channel_profile in ('scaled', 'saturating'), 'Unsupported channel profile')
    _require(hillslope_form in ('joined', 'envelope', 'graded'), 'Unsupported hillslope form')
    _require(diffusion_m is None or (type(diffusion_m) in (int, float) and 0 < diffusion_m <= 500), 'Unsupported diffusion length')
    _require(upland_ratio is None or (channel_profile == 'saturating' and type(upland_ratio) in (int, float) and 0 < upland_ratio < 1
             and upland_ratio*design <= max_raise_m), 'Upland ratio needs the saturating profile and must fit the raise limit')
    _require(level_channel_quantile is None or (channel_profile == 'saturating' and type(level_channel_quantile) is float
             and 0 < level_channel_quantile < 1), 'Level channels need the saturating profile and a quantile inside (0, 1)')
    _require(texture_share is None or (type(texture_share) in (int, float) and 0 < texture_share <= 1),
             'Texture share must sit inside (0, 1]')
    follow = floor_mode == 'surface'
    surface64 = np.ascontiguousarray(z0.astype(np.float64).ravel())
    def grow(costs, roots, usable, start_level=None, room=None):
        if follow and start_level is not None:
            return _grow_surface(costs, roots, usable, *vectors, h, w, surface64, np.ascontiguousarray(start_level), room)
        return _grow(costs, roots, usable, *vectors, h, w)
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
    floor_room = np.ascontiguousarray(np.minimum(channel_relief_share*design, max_raise_m*taper).ravel())

    cost = np.ascontiguousarray(np.exp(cost_contrast*field).ravel())
    free = np.ascontiguousarray((~fixed).ravel())
    zf = z0.ravel()
    root_level = np.where(fixed.ravel(), zf.astype(float), np.nan)
    is_root = np.ascontiguousarray(fixed.ravel().copy())
    trunk_receiver = np.full(n, -1, np.int64)
    trunks = []
    # Lowest authored cell first, so a later trunk may join an earlier one.
    for cell in sorted(np.flatnonzero(authored.ravel()), key=lambda i: (float(zf[i]), int(i))):
        here = np.arange(n) == cell
        top = float(zf[cell])
        passable = np.ascontiguousarray(free & ~is_root | here)
        # Strict float32 descent needs a few float steps of fall per cell. Roots lower than the authored
        # cell by that much over a path twice round the frame are the last resort below.
        clear = 2*(h+w)*4*float(np.spacing(np.float32(abs(top))))
        # 1. The verified search (floor-bounded in floor_mode surface). It keeps one route per cell, the
        #    cheapest, with the level that route carries; near an authored cell the allowance closes with
        #    the taper, so cells there can stay unjoined although a route exists (real inland frame,
        #    ri16 probe_r2: routes arrived 0.97 m above ground that allows 0.43 m).
        # 2. Cost alone. A trunk is given its levels by descending from the authored cell and cutting
        #    through any rise, inside the registered lower limit, so its route does not need the bound.
        # 3. Cost alone, to roots lower by the clear margin, for a trunk too level to descend in float32.
        plans = [('verified', top)]+([('cost_only_then_cut', top), ('cost_only_then_cut_clear_fall', top-clear)] if follow else [])
        chosen = failure = None
        for search, below in plans:
            eligible = np.ascontiguousarray(is_root & (root_level < below) & ~here)
            if search == 'verified':
                # The authored cell is the head of the trunk: its own fixed height stands, whatever level reaches it.
                receiver, _, step, _ = grow(cost, eligible, passable, np.where(eligible, root_level, 0.), np.where(here, np.inf, floor_room))
            else:
                receiver, _, step, _ = _grow(cost, eligible, passable, *vectors, h, w)
            if receiver[cell] < 0:
                failure = ('Authored fixed cell has no lower fixed support with enough fall for a descending trunk' if failure
                           else 'Authored fixed cell has no descending route to lower fixed support')
                continue
            path = [int(cell)]
            while receiver[path[-1]] >= 0:
                path.append(int(receiver[path[-1]]))
            end = path[-1]
            lengths = np.array([step[i] for i in path[:-1]])
            upstream = np.cumsum(lengths[::-1])[::-1]              # distance from each path cell to the end
            total = float(upstream[0])
            bottom = float(root_level[end])
            tiny = 4*float(np.spacing(np.float32(max(abs(top), abs(bottom)))))
            previous = top
            values = []
            for k, node in enumerate(path[1:-1], start=1):
                if follow:
                    # The trunk keeps to the coarse surface where that descends, and never dips under its own end.
                    value = np.float32(max(min(float(zf[node]), previous-tiny), bottom+(len(path)-1-k)*tiny))
                    previous = float(value)
                else:
                    value = np.float32(bottom+(top-bottom)*float(upstream[k])/total)
                values.append(value)
            inside = all(lower.ravel()[node] <= value <= upper.ravel()[node] for node, value in zip(path[1:-1], values))
            descending = bool(np.all(np.diff(np.array([top]+[float(v) for v in values]+[bottom])) < 0))
            if inside and descending:
                chosen = (search, path, values, end, total, bottom)
                break
            failure = 'Trunk leaves the registered limits' if not inside else 'Trunk is not strictly descending in float32'
            if not follow:
                break
        _require(chosen is not None, failure)
        search, path, values, end, total, bottom = chosen
        for node, value in zip(path[1:-1], values):
            root_level[node] = float(value)
            is_root[node] = True
        for a, b in zip(path[:-1], path[1:]):
            trunk_receiver[a] = b
        trunks.append(dict(start=int(cell), end=int(end), cells=len(path), length_m=total, fall_m=top-bottom))
        if search != 'verified':
            deepest = max(float(zf[i])-root_level[i] for i in path[1:-1]) if len(path) > 2 else 0.
            trunks[-1].update(search=search, deepest_cut_m=deepest)

    receiver, order, step, _ = grow(cost, is_root, free, np.where(is_root, root_level, 0.), floor_room)
    if network_only is True:
        # Feasibility of the two searches only (trunks, then the drainage forest). No heights are built.
        return None, {}, dict(method='network_first_v1', network_only=True, cells=n, fixed_cells=int(fixed.sum()), trunks=trunks,
            trunk_cells=int(is_root.sum()-fixed.sum()), connected_cells=int(len(order)), network_connected=bool(len(order) == n),
            heights_built=False, scientific_acceptance=False, production_authorized=False)
    _require(len(order) == n, 'Editable support is not connected to fixed support')
    area = _accumulate(receiver, order, cell_area)
    slope = float(np.tan(np.radians(targets['slope_p50_deg'])))
    sigma = float(np.log(np.tan(np.radians(targets['slope_p90_deg']))/slope)/1.2815515655446004)
    local = np.exp(sigma*field.ravel())
    length_budget = (1-channel_relief_share)*design
    hill_budget = length_budget if design_relief_m is None else max_raise_m-channel_relief_share*design
    if upland_ratio is not None:
        hill_budget = (1-upland_ratio)*design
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
    channel_cells = grown & (area >= threshold)
    level_area = np.inf
    level_fit = None
    level_step = 4*float(np.spacing(np.float32(np.abs(z0).max())))
    if level_channel_quantile is not None and channel_cells.any():
        room = (channel_relief_share if upland_ratio is None else upland_ratio)*design
        fit = lambda limit: float(np.quantile(_channel_rise(receiver, order, step, area, threshold, concavity, slope, is_root, limit, level_step)[channel_cells & (area < limit)], level_channel_quantile))
        level_fit = fit(np.inf)
        if level_fit > room:
            # The summed rise grows with the limit, so the largest fitting area is found by bisection on the sorted areas.
            sizes = np.unique(area[channel_cells])
            low, high = 0, len(sizes)-1                              # sizes[low] is the smallest channel area: nothing climbs, rise zero
            while high-low > 1:
                middle = (low+high)//2
                if (channel_cells & (area < sizes[middle])).any() and fit(float(sizes[middle])) > room:
                    high = middle
                else:
                    low = middle
            level_area = float(sizes[low])
            level_fit = fit(level_area) if (channel_cells & (area < level_area)).any() else 0.
    channel = _channel_rise(receiver, order, step, area, threshold, concavity, slope, is_root, level_area, level_step)
    peak = float(channel[grown].max())
    scale = min(1., channel_relief_share*design/peak) if peak > 0 else 1.
    if channel_profile == 'saturating':
        ceiling = (channel_relief_share if upland_ratio is None else upland_ratio)*design
        climbed = ceiling*-np.expm1(-channel/ceiling)
    else:
        climbed = scale*channel
    level = root_level.copy()
    for node in order:
        if receiver[node] >= 0 and not is_root[node]:
            level[node] = level[receiver[node]]
    _require(np.isfinite(level).all(), 'Unassigned root level')
    hillslope_cells = grown & (area < threshold)
    reach = float(scores[pick])/hillslope_quantile
    base_level = level+climbed
    # Slope-weighted distance from channels and roots. The channel rise of the joined cell carries up.
    envelope = hillslope_form == 'envelope'
    graded = hillslope_form == 'graded'
    no_floor = np.full(n, -np.inf)
    if envelope:
        _require(not follow, 'The envelope form is not yet joined to floor_mode surface')
        hill_receiver, hill_order, _, absolute = _grow_levels(np.ascontiguousarray(slope*local), is_root, np.ascontiguousarray(grown),
            *vectors, h, w, np.ascontiguousarray(np.where(hillslope_cells, np.inf, base_level)), no_floor)
    else:
        hill_receiver, hill_order, _, travel = grow(np.ascontiguousarray(slope*local), np.ascontiguousarray(~hillslope_cells),
                                                    np.ascontiguousarray(hillslope_cells))
    _require(len(hill_order) == n, 'Hillslope cells are not connected to a channel')
    climbs = (hill_receiver >= 0) if envelope else hillslope_cells       # cells whose height comes from the hillside solve
    joined = base_level.copy()
    for node in hill_order:
        if climbs[node]:
            joined[node] = joined[hill_receiver[node]]
    knee = rollover_start*hill_budget
    span = hill_budget-knee
    if envelope:
        travel = np.where(climbs, absolute-joined, 0.)                 # climb above the floor it joins; no roll-over
        rolled = travel
    else:
        rolled = np.where(travel <= knee, travel, knee+span*(1-np.exp(-(np.maximum(travel, knee)-knee)/span)))
    if follow:
        raw = _surface_heights(surface64, np.where(is_root, root_level, 0.), is_root, receiver, order, climbed,
                               np.ascontiguousarray(hillslope_cells), hill_receiver, hill_order, np.where(hillslope_cells, rolled, 0.))
    else:
        raw = np.where(climbs, joined+rolled, base_level)
    ramp_receiver = np.full(n, -1, np.int64)
    if graded:
        # Every cell is a source at its joined height; a cell is lowered where lower ground beside it
        # would otherwise be more than one gradient step below. Roots keep their levels. In floor_mode
        # surface no cell is cut below the coarse surface, which the joined heights already respect.
        # A trunk that is itself cut into the coarse surface therefore keeps a bank as high as its cut.
        # Ramping that bank down at the local gradient was tried and rejected: on ground steeper than
        # the local gradient the ramp spreads uphill and cuts broad ground to the lower limit (nf15 probe_r54).
        # In floor_mode surface the raise limit is applied first, so the grading sees it: clipping afterwards
        # left steps in the taper zone beside the upslope collar (nf15 probe_r55). Root mode is as verified.
        if follow:
            raw = np.minimum(raw, upper.ravel().astype(float))
        ramp_receiver, ramp_order, _, raw = _grow_levels(np.ascontiguousarray(slope*local), is_root, np.ascontiguousarray(grown),
            *vectors, h, w, np.ascontiguousarray(raw), surface64 if follow else no_floor)
        _require(len(ramp_order) == n, 'Graded surface does not cover the support')
    textured = 0
    if texture_share is not None:
        # Bounded zero-mean height texture from the REGISTERED noise field only, never a new random
        # source; the noise gains a height role exclusively inside this opt-in. It is applied after
        # grading, so the graded gradient bound describes the pre-texture surface; the existing
        # strictness and pit repairs below restore complete descent. Nothing moves below the coarse
        # surface in floor_mode surface, or below the pre-texture height where that already sits at
        # or under the surface; nothing moves below the registered lower limit in root mode. Fixed
        # cells and roots are untouched, and the taper closes the texture at fixed support.
        bump = texture_share*design*field.ravel()*taper.ravel()
        base_floor = np.minimum(raw, surface64) if follow else lower.ravel().astype(float)
        before_texture = raw
        raw = np.where(grown, np.maximum(raw+bump, base_floor), raw)
        textured = int(np.count_nonzero(grown & (raw != before_texture)))
    ramped = ramp_receiver >= 0
    height = np.minimum(raw, upper.ravel().astype(float)).astype(np.float32)
    height = np.minimum(height, upper.ravel())
    height[is_root] = root_level[is_root].astype(np.float32)
    height[fixed.ravel()] = zf[fixed.ravel()]
    capped = grown & (raw >= upper.ravel().astype(float))
    own_floor = np.ascontiguousarray(channel_cells & ~climbs)          # channel cells still on their own profile
    climbs = np.ascontiguousarray(climbs)
    if graded:
        ramp_parent = np.where(ramped, ramp_receiver, np.where(climbs, hill_receiver, receiver))
        adjusted = _strict(height, upper.ravel(), ramp_parent, ramp_order, is_root, np.ascontiguousarray(grown))
    else:
        adjusted = _strict(height, upper.ravel(), receiver, order, is_root, own_floor)
        adjusted += _strict(height, upper.ravel(), hill_receiver, hill_order, np.ascontiguousarray(~climbs), climbs)
    breached = lifted = 0
    if diffusion_m is not None:
        # Creep: smooth, keep fixed cells and trunks, re-apply the limits, then restore descent along the forest.
        smooth = ndimage.gaussian_filter(height.reshape(shape).astype(float), diffusion_m/spacing, mode='nearest').ravel()
        smooth = np.minimum(np.maximum(smooth, lower.ravel().astype(float)), upper.ravel().astype(float)).astype(np.float32)
        smooth = np.minimum(np.maximum(smooth, lower.ravel()), upper.ravel())
        height = np.where(is_root, height, smooth).astype(np.float32)
        adjusted += _strict(height, upper.ravel(), receiver, order, is_root, own_floor)
        adjusted += _strict(height, upper.ravel(), hill_receiver, hill_order, np.ascontiguousarray(~climbs), climbs)
    if pit_repair_parent_m is not None:
        from .pit_drainage import repair
        _require(follow and not trunks, 'Native C2 pit repair requires floors-follow terrain without authored trunks')
        height, lower, upper, native_repair = repair(
            pit_repair_parent_m, z0, height.reshape(shape), fixed, outlets, upper, lower, vectors, interior_minima)
        breached = native_repair['lowering_operations']
    elif follow or diffusion_m is not None or graded or texture_share is not None:
        parent_of = np.where(ramped, ramp_receiver, np.where(climbs, hill_receiver, receiver))
        parent_of[trunk_receiver >= 0] = trunk_receiver[trunk_receiver >= 0]
        for attempt in range(64):
            pits = np.flatnonzero(interior_minima(height.reshape(shape), outlets).ravel())
            pits = pits[~is_root[pits]]
            if not len(pits):
                break
            if (diffusion_m is not None or graded) and attempt < 48:
                count, held = _lift_pits(height, upper.ravel(), pits, h, w)
                lifted += count
                if count:
                    continue
            count, blocked = _breach(height, parent_of, is_root, pits)
            _require(blocked == 0, 'Registered limits leave no descending route to a fixed cell')
            breached += count
    height = height.reshape(shape)
    _require(np.array_equal(height[fixed], (z0 if pit_repair_parent_m is None else pit_repair_parent_m)[fixed]) and np.all(height >= lower) and np.all(height <= upper),
             'Constructed heights leave the registered limits')
    minima = interior_minima(height, outlets)
    forest = np.where(ramped, ramp_receiver, np.where(climbs, hill_receiver, receiver))
    forest[trunk_receiver >= 0] = trunk_receiver[trunk_receiver >= 0]
    report = dict(method='network_first_v1', cells=n, fixed_cells=int(fixed.sum()), trunk_cells=int(is_root.sum()-fixed.sum()), trunks=trunks,
        channel_threshold_m2=threshold, channel_threshold_candidates=len(candidates), channel_cells=int(channel_cells.sum()),
        hillslope_cells=int(hillslope_cells.sum()), hillslope_length_target_m=wanted, hillslope_length_quantile=hillslope_quantile,
        design_relief_m=design_relief_m, floor_mode=floor_mode, free_grade=free_grade if follow else None,
        floor_above_base_m=(dict(channel_median=float(np.median((height.astype(float).ravel()-surface64)[channel_cells])), channel_p95=float(np.quantile((height.astype(float).ravel()-surface64)[channel_cells], .95))) if channel_cells.any() else None),
        hillslope_measure=hillslope_measure, threshold_score=scores[pick], threshold_goal=goal,
        channel_distance_at_quantile_m=float(np.quantile((ndimage.distance_transform_edt(hillslope_cells.reshape(shape))*spacing)[hillslope_cells.reshape(shape)], hillslope_quantile)),
        hillslope_reach_m=reach, hillslope_slope=slope, hillslope_log_sigma=sigma, hillslope_budget_m=hill_budget, rollover_knee_m=knee,
        rolled_cells=int((hillslope_cells & (travel > knee)).sum()),
        channel_rise_unscaled_max_m=peak, channel_scale=scale, channel_profile=channel_profile, upland_ratio=upland_ratio, level_channel_quantile=level_channel_quantile, level_channel_area_m2=(None if np.isinf(level_area) else level_area), level_channel_cells=int((channel_cells & (area >= level_area)).sum()), level_channel_fit_m=level_fit, hillslope_form=hillslope_form, ramped_cells=int(ramped.sum()), diffusion_m=diffusion_m, lowered_channel_cells=int((channel_cells & climbs).sum()), channel_rise_max_m=float(climbed[grown].max()),
        texture_share=texture_share, texture_amplitude_m=(None if texture_share is None else float(texture_share*design)), textured_cells=int(textured),
        breached_cells=int(breached), lifted_pits=int(lifted), capped_cells=int(capped.sum()), capped_share_of_grown=float(capped.sum()/grown.sum()), strictness_adjusted_cells=int(adjusted),
        interior_minima=int(minima.sum()), drains_by_construction=bool(not minima.any()),
        heuristics=dict(channel_relief_share=channel_relief_share, concavity=concavity, cost_contrast=cost_contrast,
            hillslope_quantile=hillslope_quantile, rollover_start=rollover_start),
        physical_erosion_steps=0, error_reference=None, scientific_acceptance=False, production_authorized=False)
    stages = dict(receiver=forest.reshape(shape).astype(np.int32), drainage_area_m2=area.reshape(shape), channel=channel_cells.reshape(shape),
        root=is_root.reshape(shape), root_level_m=level.reshape(shape).astype(np.float32), channel_rise_m=climbed.reshape(shape).astype(np.float32),
        hillslope_cells=hillslope_cells.reshape(shape), hillslope_travel_m=np.where(hillslope_cells, travel, 0.).reshape(shape).astype(np.float32),
        upper_m=upper, lower_m=lower, capped=capped.reshape(shape), interior_minima=minima)
    if pit_repair_parent_m is not None:
        _require(not minima.any(), 'Native C2 pit repair left a nonport minimum')
        report['native_pit_repair'] = native_repair
    return height, stages, report
