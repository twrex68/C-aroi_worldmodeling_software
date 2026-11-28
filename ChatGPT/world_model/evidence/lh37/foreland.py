"""Open a terrain-derived lower branch through the plain beside the signed hills."""

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.lh37.carve import fine_samples


def guide(coords, raised, code, signed, signed_mean, step, moves):
    ny, nx = raised.shape[1:]
    rows = np.flatnonzero(signed)
    worst = np.unravel_index(np.argmax(raised[signed] - signed_mean), signed_mean.shape)
    k, r, c = int(rows[worst[0]]), int(worst[1]), int(worst[2])
    first = coords[k].tolist()
    table = {tuple(coord): i for i, coord in enumerate(coords)}
    supports = []
    distance = 0.
    while distance < 91.:
        native_yx = coords[k] + np.array([(r + .5) / ny - .5, (c + .5) / nx - .5])
        supports.append(native_yx * step)
        code_here = code[k, r, c]
        if code_here == 0:
            break
        a, b = moves[code_here]
        yy, xx = r + a, c + b
        down = table[tuple(coords[k] + [yy // ny, xx // nx])]
        assert raised[down, yy % ny, xx % nx] < raised[k, r, c]
        distance += float(np.hypot(a * step[0] / ny, b * step[1] / nx))
        k, r, c = down, yy % ny, xx % nx
    smoothed = nd.gaussian_filter1d(np.array(supports), 5.0, axis=0, mode="nearest")
    return smoothed, dict(origin_native=first, terminal_native=coords[k].tolist(),
                          traced_km=distance, guide_vertices=len(smoothed))


def fit(prepared, coords, marine, wet, geo, carried_lift, centerline, width_km, row, col):
    local = coords - geo["bbox"][:2]
    # Signed hills and the LP-8 region keep the complete original regional bed.
    protected = (geo["signed"] | geo["lp8"])[tuple(local.T)] | marine
    spine = cKDTree(centerline)
    near = spine.query(coords * geo["step"])[0] <= width_km * 4.3 + 1.8
    result = prepared.copy()
    changes = 0
    deepest = 0.
    for i in np.flatnonzero(near & ~protected):
        q = coords[i]
        y = (q[0] + row) * geo["step"][0]
        x = (q[1] + col) * geo["step"][1]
        distance = spine.query(np.column_stack((y.ravel(), x.ravel())))[0].reshape(row.shape)
        cross = np.exp(-(distance / width_km)**2) * np.clip(4.3 - distance / width_km, 0., 1.)
        change = fine_samples(carried_lift, local[i], row, col) * cross
        result[i] -= change
        deepest = max(deepest, float(change.max()))
        changes += int(np.count_nonzero(change > .001))
    np.testing.assert_array_equal(prepared[protected], result[protected])
    assert np.all(result[~wet] > 0.) and np.all(result[wet] == 0.)
    return result, dict(foreland_half_width_km=width_km, maximum_incidental_lift_removed_m=deepest,
                        adjusted_samples_over_1mm=changes, preserves_complete_regional_bed=True)
