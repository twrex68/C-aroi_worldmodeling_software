"""Place D-109 stages and the approved sparse lake-bed depths on an LP native window."""
import math

import numpy as np

from .contracts import ContractError


LAKE_IDS = {'carrand': 1, 'wuran': 2, 'osul': 3, 'saral': 4}


def named_lake_window(box, land, signed_beds, stages):
    """Reconstruct the absolute bed at each approved wet cell, preserving its float64 depth."""
    top, left, bottom, right = box
    shape = (bottom - top, right - left)
    if land.shape != shape or land.dtype != bool:
        raise ContractError('Named lake controls require the native dry mask on the same window')
    if set(signed_beds) != set(LAKE_IDS) or set(stages) != set(LAKE_IDS):
        raise ContractError('All four signed named lake beds and approved water stages are required')
    ids = np.zeros(shape, np.uint8)
    stage_grid = np.full(shape, np.nan)
    depth_grid = np.full(shape, np.nan)
    for name, code in LAKE_IDS.items():
        stage = stages[name]['design_surface_m']
        if type(stage) not in (int, float) or not math.isfinite(stage):
            raise ContractError('Invalid lake stage for ' + name)
        path, source = signed_beds[name]
        y0, x0 = source['origin_yx']
        h, w = source['shape']
        if not (top < y0+h and y0 < bottom and left < x0+w and x0 < right):
            continue
        with np.load(path, allow_pickle=False) as bundle:
            if set(bundle.files) != {'cell_y', 'cell_x', 'depth_m'}:
                raise ContractError('Unexpected members in signed lake bed ' + name)
            y, x, depth = (bundle[k] for k in ('cell_y', 'cell_x', 'depth_m'))
        if (y.shape != (source['cells'],) or y.shape != x.shape or y.shape != depth.shape
                or y.dtype.kind not in 'iu' or x.dtype.kind not in 'iu' or depth.dtype != np.float64
                or not np.isfinite(depth).all() or not (depth > 0).all()):
            raise ContractError('Invalid lake bed coordinates, geometry or positive depths for ' + name)
        if not ((y >= 0) & (y < h) & (x >= 0) & (x < w)).all():
            raise ContractError('Lake bed coordinates outside the signed crop for ' + name)
        cell_keys = y.astype(np.int64)*w + x
        if np.unique(cell_keys).size != depth.size:
            raise ContractError('Duplicate native cell in lake bed ' + name)
        take = (y >= top-y0) & (y < bottom-y0) & (x >= left-x0) & (x < right-x0)
        rows = y[take].astype(np.intp) + (y0-top)
        cols = x[take].astype(np.intp) + (x0-left)
        if land[rows,cols].any() or ids[rows,cols].any():
            raise ContractError('Signed lake bed overlaps native land or another named lake: ' + name)
        ids[rows,cols] = code
        depth_grid[rows,cols] = depth[take]
        stage_grid[rows,cols] = stage
    return dict(named_lake_id=ids, design_stage_m=stage_grid, design_depth_m=depth_grid,
                design_bed_m=stage_grid-depth_grid)
