"""Terrain-driven incision and hillslope transport on one shared native tile graph.

Linear stream power is integrated implicitly, in downstream order (Braun and
Willett 2013, doi:10.1016/j.geomorph.2012.10.008). Multiple downhill receivers
use the existing F3 gradient-weighted runoff rule. Exposure is a construction
parameter, not an inferred geological age. No Earth heights or geometry enter.
Tile boundaries have no hydraulic or transport role.
"""
import numpy as np
from numba import njit

MOVES = np.array([[-1, 0], [1, 0], [0, -1], [0, 1],
                  [-1, -1], [-1, 1], [1, -1], [1, 1]])


@njit(inline='always')
def _at(k, r, c, dy, dx, nb, h, w, valid):
    y, x = r + dy, c + dx
    by, bx = y // h, x // w
    if abs(by) > 1 or abs(bx) > 1:
        return -1, 0, 0
    j = nb[k, by+1, bx+1]
    y, x = y % h, x % w
    if j < 0 or not valid[j, y, x]:
        return -1, y, x
    return j, y, x


@njit(inline='always')
def reach(k, r, c, dy, dx, nb, h, w, valid):
    j, y, x = _at(k, r, c, dy, dx, nb, h, w, valid)
    if j >= 0 and dy and dx:
        a, _, _ = _at(k, r, c, dy, 0, nb, h, w, valid)
        b, _, _ = _at(k, r, c, 0, dx, nb, h, w, valid)
        if a < 0 or b < 0:
            return -1, y, x
    return j, y, x


@njit
def _receivers(z, valid, nb, ns, ew, k, r, c, ids, weights, distances):
    _, h, w = z.shape
    total = 0.
    for m in range(8):
        dy, dx = MOVES[m]
        j, y, x = reach(k, r, c, dy, dx, nb, h, w, valid)
        ids[m] = -1
        weights[m] = 0.
        if j < 0:
            continue
        distance = np.hypot(dy * ns, dx * .5 * (ew[k] + ew[j]))
        fall = (z[k, r, c] - z[j, y, x]) / distance
        if fall > 0.:
            ids[m] = (j * h + y) * w + x
            weights[m] = fall ** 1.1
            distances[m] = distance
            total += weights[m]
    return total


@njit
def _incise(z, valid, fixed, outlets, nb, ns, ew, resistance, strength, threshold, order):
    n, h, w = z.shape
    area = np.zeros(z.size)
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if valid[k, r, c]:
                    area[(k * h + r) * w + c] = ns * ew[k]
    ids = np.empty(8, np.int64)
    weights = np.empty(8)
    distances = np.empty(8)
    terminal = 0.
    for point in order:
        k, r, c = point // (h*w), point // w % h, point % w
        if outlets[k, r, c]:
            terminal += area[point]
            continue
        total = _receivers(z, valid, nb, ns, ew, k, r, c, ids, weights, distances)
        if total == 0.:
            terminal += area[point]
        else:
            for m in range(8):
                if ids[m] >= 0:
                    area[ids[m]] += area[point] * weights[m] / total
    result = z.copy()
    flat = result.reshape(-1)
    for oi in range(len(order)-1, -1, -1):
        point = order[oi]
        k, r, c = point // (h*w), point // w % h, point % w
        if fixed[k, r, c]:
            continue
        local = ns * ew[k]
        upstream = max(0., area[point] - local)
        activation = upstream / (upstream + threshold * local)
        exposure = strength * np.sqrt(area[point]) * activation**2 * resistance[k, r, c]
        if exposure == 0.:
            continue
        total = _receivers(z, valid, nb, ns, ew, k, r, c, ids, weights, distances)
        if total == 0.:
            continue
        numerator, denominator = z[k, r, c], 1.
        for m in range(8):
            if ids[m] >= 0:
                coefficient = exposure * weights[m] / (total * distances[m])
                numerator += coefficient * flat[ids[m]]
                denominator += coefficient
        flat[point] = numerator / denominator
    return result, area.reshape(z.shape), terminal


def incise(z, valid, fixed, neighbors, ns, ew, resistance, strength,
           threshold_cells=16., outlets=None):
    """Route the entire supplied graph once; do not call independently per tile.

    Fixed cells are height controls. Explicit ``outlets`` define runoff sinks;
    a fixed summit must still send its runoff downhill. For compatibility,
    omitting outlets treats fixed cells as terminal diagnostic boundaries.
    Supplied runoff equals
    physical cell area; a later climate pass may supply a new runoff model.
    ``threshold_cells`` softens activation below resolved channel scale. It is
    a construction support scale, not a measured discharge threshold.
    """
    z = np.asarray(z, dtype=float)
    valid, fixed = np.asarray(valid, bool), np.asarray(fixed, bool)
    outlets = fixed if outlets is None else np.asarray(outlets, bool)
    ew, resistance = np.asarray(ew, float), np.asarray(resistance, float)
    if (z.ndim != 3 or valid.shape != z.shape or fixed.shape != z.shape
            or resistance.shape != z.shape or outlets.shape != z.shape or ew.shape != (len(z),)
            or np.asarray(neighbors).shape != (len(z), 3, 3)
            or np.any((fixed | outlets) & ~valid) or np.any(outlets & ~fixed)
            or not np.isfinite(z[valid]).all()
            or not np.isfinite(resistance[valid]).all() or np.any(resistance[valid] <= 0.)
            or not np.isfinite(ew).all() or np.any(ew <= 0.)
            or not np.isfinite(ns) or ns <= 0. or not np.isfinite(strength)
            or strength < 0. or not np.isfinite(threshold_cells) or threshold_cells < 1.):
        raise ValueError('Finite native heights, physical metrics and valid control masks required')
    active = np.flatnonzero(valid)
    order = active[np.argsort(-z.ravel()[active], kind='stable')]
    result, area, terminal = _incise(z, valid, fixed, outlets, neighbors, ns, ew,
                                   resistance, strength, threshold_cells, order)
    np.testing.assert_array_equal(result[fixed], z[fixed])
    np.testing.assert_allclose(terminal, (valid * (ns*ew[:, None, None])).sum(),
                               rtol=1.e-10, atol=2.e-4)
    if np.any(result[valid] > z[valid] + 1.e-8):
        raise ValueError('Implicit incision raised terrain')
    return result, area


@njit
def _transport(z, valid, fixed, nb, wy, wx, fraction):
    n, h, w = z.shape
    ry, rx = len(wy)//2, wx.shape[1]//2
    horizontal = np.zeros_like(z)
    coverage = np.zeros_like(z)
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if not valid[k, r, c]:
                    continue
                for d in range(-rx, rx+1):
                    j, y, x = reach(k, r, c, 0, d, nb, h, w, valid)
                    if j >= 0:
                        weight = wx[k, d+rx]
                        horizontal[k, r, c] += weight*z[j, y, x]
                        coverage[k, r, c] += weight
    result = z.copy()
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if not valid[k, r, c] or fixed[k, r, c]:
                    continue
                numerator, denominator = 0., 0.
                for d in range(-ry, ry+1):
                    j, y, x = reach(k, r, c, d, 0, nb, h, w, valid)
                    if j >= 0:
                        numerator += wy[d+ry]*horizontal[j, y, x]
                        denominator += wy[d+ry]*coverage[j, y, x]
                result[k, r, c] += fraction*(numerator/denominator-z[k, r, c])
    return result


def transport(z, valid, fixed, neighbors, ns, ew, radius_m=110., fraction=.55):
    """Mask-normalized hillslope relaxation across real neighboring tiles.

    This is a construction diffusion step, not post-export texture smoothing.
    NoData is unknown terrain, never an ocean elevation. A kernel must fit
    within one adjacent tile, as it does on the native 45 by 27 LP grid.
    """
    z, valid, fixed = np.asarray(z, float), np.asarray(valid, bool), np.asarray(fixed, bool)
    ew = np.asarray(ew, float)
    if (z.ndim != 3 or valid.shape != z.shape or fixed.shape != z.shape
            or ew.shape != (len(z),) or np.asarray(neighbors).shape != (len(z), 3, 3)
            or not np.isfinite(z[valid]).all() or np.any(fixed & ~valid)
            or not np.isfinite(radius_m) or radius_m <= 0. or not 0. <= fraction <= 1.
            or not np.isfinite(ns) or ns <= 0. or not np.isfinite(ew).all() or np.any(ew <= 0.)):
        raise ValueError('Positive physical kernel and bounded transport fraction required')
    sy, sx = radius_m/ns, radius_m/np.asarray(ew)
    ry, rx = int(4.*sy+.5), int(4.*sx.max()+.5)
    if ry >= z.shape[1] or rx >= z.shape[2]:
        raise ValueError('Transport kernel exceeds the adjacent native tile support')
    wy = np.exp(-.5*(np.arange(-ry, ry+1)/sy)**2)
    wx = np.exp(-.5*(np.arange(-rx, rx+1)[None, :]/sx[:, None])**2)
    return _transport(z, valid, fixed, neighbors, wy, wx, fraction)


@njit
def _banks(z, valid, fixed, nb, ns, ew, critical, passes, moves):
    out = z.copy()
    n, h, w = z.shape
    distances = np.zeros((n, 3, 3, len(moves)))
    for k in range(n):
        for a in range(3):
            for b in range(3):
                j = nb[k, a, b]
                if j < 0:
                    continue
                for m in range(len(moves)):
                    dy, dx = moves[m]
                    distances[k, a, b, m] = np.hypot(dy*ns, dx*.5*(ew[k]+ew[j]))
    for iteration in range(passes):
        maximum = 0.
        for reverse in range(2):
            for kk in range(n):
                k = kk if reverse == 0 else n-1-kk
                for rr in range(h):
                    r = rr if reverse == 0 else h-1-rr
                    for cc in range(w):
                        c = cc if reverse == 0 else w-1-cc
                        if not valid[k, r, c] or fixed[k, r, c]:
                            continue
                        value = out[k, r, c]
                        for m in range(len(moves)):
                            dy, dx = moves[m]
                            if abs(dy) >= h or abs(dx) >= w:
                                continue
                            j, y, x = _at(k, r, c, dy, dx, nb, h, w, valid)
                            if j < 0:
                                continue
                            cap = out[j, y, x] + .5*(critical[k, r, c]+critical[j, y, x])*distances[k, (r+dy)//h+1, (c+dx)//w+1, m]
                            if cap >= value:
                                continue
                            clear = True
                            for step in range(1, max(abs(dy), abs(dx))+1):
                                scale = step/max(abs(dy), abs(dx))
                                check, _, _ = reach(k, r, c, int(round(dy*scale)), int(round(dx*scale)), nb, h, w, valid)
                                if check < 0:
                                    clear = False
                                    break
                            if clear:
                                value = cap
                        if value < out[k, r, c]:
                            # A distant endpoint can sit below every immediate
                            # neighbor. Keep an existing local descending step;
                            # later neighbor erosion can open room for more cut.
                            adjacent = np.inf
                            for dy, dx in MOVES:
                                j, y, x = reach(k, r, c, dy, dx, nb, h, w, valid)
                                if j >= 0:
                                    adjacent = min(adjacent, out[j, y, x])
                            value = min(out[k, r, c],
                                        max(value, np.nextafter(adjacent, np.inf)))
                        maximum = max(maximum, out[k, r, c]-value)
                        out[k, r, c] = value
        if maximum < 1.e-7:
            return out, iteration+1
    raise ValueError('Bank transport did not converge within the declared pass limit')

def relax_banks(z, valid, fixed, neighbors, ns, ew, critical, passes=32, directions=8):
    """Widen unresolved steep cuts before physical hillslope relaxation.

    ``critical`` is a material-dependent engineering coefficient, not a
    registered reference range or a universal author slope limit. Existing
    local descent and exact height controls survive the fit. Subsequent
    hillslope erosion can round its directional facets.
    """
    z, valid, fixed = np.asarray(z, float), np.asarray(valid, bool), np.asarray(fixed, bool)
    critical, ew = np.asarray(critical, float), np.asarray(ew, float)
    if (z.ndim != 3 or valid.shape != z.shape or fixed.shape != z.shape
            or critical.shape != z.shape or ew.shape != (len(z),)
            or np.asarray(neighbors).shape != (len(z), 3, 3)
            or np.any(fixed & ~valid) or not np.isfinite(z[valid]).all()
            or not np.isfinite(critical[valid]).all() or np.any(critical[valid] <= 0.)
            or not np.isfinite(ns) or ns <= 0. or not np.isfinite(ew).all()
            or np.any(ew <= 0.) or not isinstance(passes, int) or passes <= 0
            or directions not in (8, 32)):
        raise ValueError('Finite native terrain, positive physical metrics and bank coefficients required')
    moves = np.array([(dy, dx) for dy in range(-3, 4) for dx in range(-3, 4)
                      if (dy or dx) and np.gcd(abs(dy), abs(dx)) == 1], dtype=np.int64)
    if directions == 8:
        moves = MOVES
    return _banks(z, valid, fixed, neighbors, ns, ew, critical, passes, moves)


@njit
def _cardinals(valid, nb):
    n, h, w = valid.shape
    indices = np.full((valid.size, 4), -1, np.int32)
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if valid[k, r, c]:
                    for m in range(4):
                        dy, dx = MOVES[m]
                        j, y, x = _at(k, r, c, dy, dx, nb, h, w, valid)
                        if j >= 0:
                            indices[(k*h+r)*w+c, m] = (j*h+y)*w+x
    return indices


@njit
def _curvature(z, lower, active, indices, ns, ew, fraction, iterations):
    current = z.reshape(-1).copy()
    bound = lower.reshape(-1)
    hw = z.shape[1]*z.shape[2]
    wy = 1./(ns*ns)
    for iteration in range(iterations):
        result = current.copy()
        for point in active:
            numerator, denominator = 0., 0.
            k = point//hw
            for m in range(4):
                j = indices[point, m]
                if j >= 0:
                    weight = wy if m < 2 else 4./((ew[k]+ew[j//hw])**2)
                    numerator += weight*current[j]
                    denominator += weight
            if denominator > 0.:
                mean = numerator/denominator
                if mean < current[point]:
                    result[point] = max(bound[point], current[point]+fraction*(mean-current[point]))
        current = result
    return current.reshape(z.shape)


def erode_curvature(z, valid, fixed, neighbors, ns, ew, lower, fraction=.45, iterations=48):
    """Round convex banks by local erosion, without raising or flooding valleys.

    Each lowered value stays strictly above a lower original cardinal neighbor
    because fraction < 1. Since every neighbor also stays or falls, a field
    that already drains acquires no new local sink. Per-cell minimum floors
    can only limit erosion. This is terrain construction, not image blur.
    """
    z, valid, fixed = np.asarray(z, float), np.asarray(valid, bool), np.asarray(fixed, bool)
    lower, ew = np.asarray(lower, float), np.asarray(ew, float)
    if (z.ndim != 3 or valid.shape != z.shape or fixed.shape != z.shape
            or lower.shape != z.shape or ew.shape != (len(z),)
            or np.asarray(neighbors).shape != (len(z), 3, 3)
            or z.size >= 2**31 or np.any(fixed & ~valid)
            or not np.isfinite(z[valid]).all() or np.isnan(lower[valid]).any()
            or np.any(lower[valid] > z[valid])
            or not np.isfinite(ns) or ns <= 0. or not np.isfinite(ew).all()
            or np.any(ew <= 0.) or not 0. <= fraction < 1.
            or not isinstance(iterations, int) or iterations <= 0):
        raise ValueError('Finite native field, nonraising floors and a strict convex transport step required')
    indices = _cardinals(valid, neighbors)
    active = np.flatnonzero(valid & ~fixed)
    return _curvature(z, lower, active, indices, ns, ew, fraction, iterations)


@njit
def _breach(z, valid, outlets, parent, drop, order):
    flat, usable, roots = z.reshape(-1), valid.reshape(-1), outlets.reshape(-1)
    lower = np.full(z.size, np.nan)
    stage = flat.copy()
    rank = np.full(z.size, -1, np.int32)
    for i in range(len(order)):
        point = order[i]
        if point < 0 or point >= z.size or not usable[point] or rank[point] >= 0:
            raise ValueError('Ordered forest must visit each usable cell once')
        rank[point] = i
        if roots[point]:
            if parent[point] != -1:
                raise ValueError('An actual outlet must be a forest root')
            lower[point] = flat[point]
        else:
            p = parent[point]
            if p < 0 or p >= z.size or rank[p] < 0 or drop[point] <= 0.:
                raise ValueError('A downstream-first, strictly descending forest is required')
            # A positive physical drop can round to zero at a raised datum.
            lower[point] = max(lower[p] + drop[point],
                               np.nextafter(lower[p], np.inf))
            stage[point] = max(flat[point], lower[point])
    if len(order) != np.sum(usable):
        raise ValueError('Ordered forest does not cover the usable terrain')
    for i in range(len(order)-1, -1, -1):
        point = order[i]
        if not roots[point]:
            p = parent[point]
            if not roots[p]:
                stage[p] = max(lower[p], min(stage[p], stage[point]-drop[point],
                                             np.nextafter(stage[point], -np.inf)))
    return stage.reshape(z.shape), lower.reshape(z.shape)


def breach_forest(z, valid, outlets, parent, minimum_drop, downstream_order):
    """Cut free barriers instead of retaining deep diagnostic flood fills.

    The supplied forest and order must already reach real outlets. Only those
    outlet heights are fixed by this fit. Other authored height controls must
    be checked explicitly before using the result. No numerical boundary is
    introduced. This is the same cut/lower-bound fit as raised_channel_grades,
    with a preverified order so a native field does not allocate Python queues.
    """
    z, valid, outlets = np.asarray(z, float), np.asarray(valid, bool), np.asarray(outlets, bool)
    parent, drop, order = np.asarray(parent), np.asarray(minimum_drop, float), np.asarray(downstream_order)
    if (valid.shape != z.shape or outlets.shape != z.shape or parent.shape != (z.size,)
            or drop.shape != (z.size,) or parent.dtype.kind not in 'iu' or order.ndim != 1
            or order.dtype.kind not in 'iu' or not np.isfinite(z[valid]).all()
            or not np.isfinite(drop[valid.ravel()]).all() or np.any(outlets & ~valid)):
        raise ValueError('Finite source heights and an ordered native forest are required')
    return _breach(z, valid, outlets, parent, drop, order)

