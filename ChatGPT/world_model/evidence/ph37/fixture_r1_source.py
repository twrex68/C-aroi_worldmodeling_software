"""Check the seated lone on differently sized fine footprints and two raised bases."""

import os
from pathlib import Path

from numba import njit
import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ht35.routing import direction, fill, reach
from world_model.evidence.ph37.lone import LoneShape, seated_lone
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


@njit
def count_destinations(z, code, wet, nb, ns, ew):
    steps = np.array([[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [-1, 1], [1, -1], [1, 1]])
    valid = np.ones(z.shape, np.bool_)
    n, h, w = z.shape
    reaches = wet.copy()
    for i in np.argsort(z.ravel()):
        k, r, c = i // (h * w), (i // w) % h, i % w
        m = code[k, r, c]
        if not m:
            continue
        a, b = steps[m - 1]
        dest, y, x = reach(k, r, c, a, b, nb, h, w, valid)
        if dest < 0 or z[dest, y, x] >= z[k, r, c]:
            raise ValueError('Non-descending receiver')
        reaches[k, r, c] = reaches[dest, y, x]
    return int(reaches.sum())


def evaluate(size, regional, axes, peak, pitch=.049915):
    n = size // 2
    xy = np.arange(-n, n + 1, dtype=float) * pitch
    y, x = np.meshgrid(xy, xy, indexing='ij')
    k = np.hypot(y / axes[0], x / axes[1])
    theta = np.arctan2(x, y)
    interior = (1. - k + .065 * np.sin(theta * 3.) * np.minimum(1., k)) * min(axes)
    base = regional + 2.9 * y + 1.7 * np.sin(x / 4.)
    shape = LoneShape((0., 0.), axes, .12, peak, 4300., 133)
    terrain = seated_lone(shape, y, x, base, interior)
    summit = int(np.sum(terrain == peak))
    assert summit == 1 and terrain[n, n] == peak and np.all(terrain >= base)
    outer = interior < -1.
    assert np.array_equal(terrain[outer], base[outer])
    prominence = (terrain[n, n] - np.median(base[np.abs(interior) <= .4])).item()
    crest = (terrain > regional + .8 * prominence) & (terrain == nd.maximum_filter(terrain, size=9))
    assert crest.sum() == 1
    target = terrain[None, :, :]
    wet = np.zeros(target.shape, bool)
    wet[0, 0, :] = True
    valid = np.ones(target.shape, bool)
    nb = neighbors(np.array([[0, 0]]))
    step = pitch * 1000
    ew = np.array([step])
    z = fill(target, valid, wet, nb, step, ew)
    code = direction(z, valid, wet, nb, step, ew)
    count = count_destinations(z, code, wet, nb, step, ew)
    assert count == int(valid.sum()) and z[0, n, n] == peak
    assert np.all(code[~wet] > 0)
    fix = z[0] - terrain
    annulus = (np.abs(interior) <= .75) & ~wet[0]
    assert float(fix[annulus].max()) < 5.
    saddle = abs(k - .6) < .01
    return dict(shape=terrain.shape, pitch_m=step, local_base_m=regional, peak_m=peak, peaks=summit,
                prominence_m=prominence, hill_flank_range_m=[float(terrain[saddle].min()), float(terrain[saddle].max())],
                maximum_closed_depth_m=float(fix[~wet[0]].max()), outer_ring_closed_depth_m=float(fix[annulus].max()),
                dry=int((~wet).sum()), strict_dry_to_wet=int(count - wet.sum()))


def main(args):
    declared.require_inside('lp', [0, 0, 7572, 8192], root=Path(os.environ['CEAROI_ROOT']))
    cases = [evaluate(321, 980., (5.9, 5.1), 3030.), evaluate(445, 1400., (8.6, 7.3), 3910.)]
    write(args.out / 'FIXTURES.json', dict(status='PASS', cases=cases, regional_base_preserved=True))


if __name__ == '__main__':
    dispatch(main)
