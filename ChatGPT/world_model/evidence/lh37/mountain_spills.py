"""Open the natural spill outlets of the remaining raised mountain hollows."""

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.lh37.carve import fine_samples


def locate_pools(raw, filled, coords, stamp):
    h, w = raw.shape[1:]
    div = np.array([h, w])
    ids = np.flatnonzero(stamp)
    lo = coords[ids].min(axis=0)
    size = (coords[ids].max(axis=0) + 1 - lo) * div
    shape = np.zeros(size, bool)
    dense = np.zeros(size, np.float64)
    for i in ids:
        row, col = (coords[i] - lo) * div
        area = np.s_[row:row+h, col:col+w]
        shape[area] = (filled[i] - raw[i]) > 14.
        dense[area] = raw[i]
    labels, _ = nd.label(shape, structure=np.ones((3, 3)))
    tally = np.bincount(labels.ravel())
    selected = np.flatnonzero(tally >= 90)
    selected = selected[selected > 0]
    deepest = nd.minimum_position(dense, labels, selected)
    lookup = {tuple(q): i for i, q in enumerate(coords)}
    points = []
    for row, col in deepest:
        p = lookup[tuple(lo + (row // h, col // w))]
        points.append((p, row % h, col % w))
    return points, dict(active_pool_components=len(points), original_pool_samples=int(tally[selected].sum()))


def trace_cuts(raw, filled, direction, coords, wet, allowed, origin, ns, ew, moves):
    ny, nx = raw.shape[1:]
    lookup = {tuple(q): i for i, q in enumerate(coords)}
    cuts = {}
    for start in origin:
        k, r, c = start
        level = float(raw[start])
        bed_open = 0
        for _ in range(2200):
            if wet[k, r, c] or not allowed[k]:
                break
            current = raw[k, r, c]
            target = min(current, level)
            cut = float(current - target)
            if cut > .008:
                cuts[k, r, c] = max(cut, cuts.get((k, r, c), 0.))
                bed_open = 0
            elif filled[k, r, c] - current < .4:
                bed_open += 1
                if bed_open >= 36:
                    break
            a, b = moves[direction[k, r, c]]
            rr, cc = r + a, c + b
            downstream = lookup[tuple(coords[k] + (rr // ny, cc // nx))]
            pitch = np.hypot(a * ns, b * (ew[k] + ew[downstream]) / 2.)
            level = target - .00011 * pitch
            k, r, c = downstream, rr % ny, cc % nx
    return cuts


def round_outlets(raw, coords, geo, cuts, allowed, row, col, width_scale, protected, step):
    ny, nx = raw.shape[1:]
    k, rr, cc = np.array(list(cuts)).T
    depths = np.array([cuts[p] for p in cuts])
    anchors = np.column_stack((coords[k, 0] + (rr + .5) / ny - .5,
                               coords[k, 1] + (cc + .5) / nx - .5)) * step
    max_width = width_scale * 1.20
    tree = cKDTree(anchors)
    active = allowed & (tree.query(coords * step)[0] <= 1.8 + 4. * max_width)
    limited_k = np.flatnonzero(active)
    result = raw.copy()
    touched = 0
    largest = 0.
    for j in limited_k:
        y = (coords[j, 0] + row) * step[0]
        x = (coords[j, 1] + col) * step[1]
        distance, member = tree.query(np.column_stack((y.ravel(), x.ravel())), k=min(4, len(cuts)))
        if distance.ndim == 1:
            distance, member = distance[:, None], member[:, None]
        width = width_scale * np.minimum(1.20, .235 + .0048 * depths[member])
        incised = depths[member] * np.exp(-np.square(distance / width))
        amount = np.max(incised, axis=1).reshape(row.shape)
        local = coords[j] - geo["bbox"][:2]
        floor = np.minimum(raw[j], fine_samples(geo["regional"], local, row, col))
        result[j] = np.maximum(floor, raw[j] - amount)
        touched += int(np.count_nonzero(raw[j] - result[j] > .01))
        largest = max(largest, float(np.max(raw[j] - result[j])))
    np.testing.assert_array_equal(result[protected], raw[protected])
    assert (result <= raw).all()
    return result, dict(outlet_width_scale=width_scale, adjusted_samples_over_one_cm=touched,
                        maximum_cut_m=largest, actual_branch_control_samples=int(len(cuts)))
