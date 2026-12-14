"""Reject grid-locked tributaries on the joined, final drainage graph."""
from math import hypot

import numpy as np
from numba import njit


# Provisional engineering limit for mapped channels, independent of resolution.
MAX_RUN_M = 1000.
MIN_AREA_M2 = 1.e6


class StraightTributary(ValueError):
    def __init__(self, runs):
        self.runs = runs
        worst = runs[0]
        super().__init__(f"{len(runs)} straight tributary runs >= {MAX_RUN_M:g} m. "
                         f"Longest {worst['length_m']:.1f} m from {worst['start']} "
                         f"to {worst['end']} (row, column). "
                         f"{worst['fixed']} of {worst['steps']} donors fixed.")


def require_geometry(shape, donors, receivers, counts, pitch, editable):
    """Use all dry channel links including incoming neighbours across seams.

    Counts are upstream cell counts. Pitch is metres or (row m, column m).
    Editability only explains a failure. A junction never resets a run.
    """
    sy, sx = np.broadcast_to(np.asarray(pitch, float), (2,))
    if not (np.isfinite([sy, sx]).all() and min(sy, sx) > 0):
        raise ValueError('Invalid cell spacing')
    h, w = shape
    src, dst, area = map(np.asarray, (donors, receivers, counts))
    if (src.ndim != 1 or src.shape != dst.shape or src.shape != area.shape
            or editable.shape != shape or src.dtype.kind not in 'iu'
            or dst.dtype.kind not in 'iu' or not np.isfinite(area).all()
            or np.any(area < 1)):
        raise ValueError('Invalid tributary graph')
    mapped = area * (sy*sx) >= MIN_AREA_M2
    links = {}
    for a, b in zip(src[mapped].tolist(), dst[mapped].tolist()):
        if (not 0 <= a < h*w or not 0 <= b < h*w or a in links
                or max(abs(b//w-a//w), abs(b%w-a%w)) != 1):
            raise ValueError('Expected one adjacent receiver per channel donor')
        links[a] = b

    runs = []
    for a, b in links.items():
        delta = b-a
        dy, dx = b//w-a//w, b%w-a%w
        # Compare columns too, since flat offsets can alias on narrow grids.
        if links.get(a-delta) == a and a%w-(a-delta)%w == dx:
            continue
        end = a
        steps = fixed = 0
        while links.get(end) == end+delta and (end+delta)%w-end%w == dx:
            fixed += int(not editable.flat[end])
            steps += 1
            end += delta
        length = steps*hypot(dy*sy, dx*sx)
        if length >= MAX_RUN_M:
            runs.append(dict(start=divmod(a,w), end=divmod(end,w),
                             steps=steps, fixed=fixed, length_m=length))
    if runs:
        runs.sort(key=lambda r: (-r['length_m'], r['start']))
        raise StraightTributary(runs)


@njit
def _feeds_water(rec, order, wet):
    # Low to high on the strictly descending final surface. Exclude other
    # watersheds present only as context around the receiving river.
    feeds = wet.ravel().copy()
    for i in order:
        if not feeds[i]:
            feeds[i] = feeds[rec[i]]
    return feeds


def check_forest(graph, wet, pitch, editable):
    rec, area, order = graph
    mask = _feeds_water(rec, order, wet) & ~wet.ravel()
    donors = np.flatnonzero(mask & (area * float(pitch)**2 >= MIN_AREA_M2))
    require_geometry(wet.shape, donors, rec[donors], area[donors], pitch, editable)
