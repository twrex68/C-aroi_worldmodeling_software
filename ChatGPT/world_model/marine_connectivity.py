"""Four-connected water-route witnesses through ordered marine regions."""
from collections import deque
from operator import index

import numpy as np


def ordered_water_path(roles, start_yx, end_yx):
    """Return a shortest path, or None. Zero blocks a cell.

    Positive integers number successive regions. A step may stay in its
    region or enter the next. Array boundaries are closed. The caller sets
    blocked cells from its own water, bed-support and depth requirements.
    """
    roles = np.asarray(roles)
    if roles.ndim != 2 or roles.dtype.kind not in 'iu' or np.any(roles < 0):
        raise ValueError('expected nonnegative integer roles on a two-dimensional grid')
    h,w = roles.shape
    def position(yx):
        y,x = map(index,yx)
        if not (0 <= y < h and 0 <= x < w):
            raise ValueError('endpoint outside grid')
        return (y+1)*(w+2)+x+1

    start, goal = position(start_yx), position(end_yx)
    cells = np.pad(roles,1).ravel()
    if not cells[start] or not cells[goal] or cells[start]>cells[goal]:
        return None
    stride = w+2
    steps = (1,-1,stride,-stride)
    parent = bytearray(len(cells))
    parent[start] = 5
    pending = deque([start])
    while pending:
        i = pending.popleft()
        if i == goal:
            path = []
            while True:
                y,x = divmod(i,stride)
                path.append((y-1,x-1))
                if i == start:
                    return path[::-1]
                i -= steps[parent[i]-1]
        role = int(cells[i])
        for direction, step in enumerate(steps,1):
            j = i+step
            if not parent[j] and role <= cells[j] <= role+1:
                parent[j] = direction
                pending.append(j)
    return None
