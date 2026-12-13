"""Carve a fork by drawing the inherited terraced bank inland along sketched arms."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from .terrain_inherited import COURSES, _sample_course


def trunk_rows(center, course, size):
    """Principal-course centerline in north-up crop coordinates, one row per column."""
    cy, cx = center
    half = size // 2
    xy, _ = _sample_course(COURSES["canyon_mesa"][course])
    world_x = (np.arange(size) + cx - half) * 50. - 3200.
    world_y = np.interp(world_x, xy[:, 0], xy[:, 1])
    return cy + half - (world_y + 3200.) / 50.


def smoothstep(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def carve(parent, sketch, center, course):
    if parent.shape != (201, 201) or not np.isfinite(parent).all():
        raise ValueError("Expected a finite 10 km by 10 km native window")
    rows, cols = np.indices(parent.shape)
    points = np.column_stack((cols.ravel(), rows.ravel()))
    trunk = trunk_rows(center, course, parent.shape[1])
    head_x, head_y = sketch[0]["path"][-1]
    side = np.sign(head_y - trunk[head_x])
    inland = side * (rows - trunk)
    footprint = np.zeros_like(parent, dtype=float)
    for axis in sketch:
        path, chain = _sample_course(np.array(axis["path"]) * 50.)
        keep = chain >= 0
        path = path[keep] / 50.
        fraction = chain[keep] / chain[-1]
        dist, nearest = cKDTree(path).query(points)
        t = fraction[nearest].reshape(parent.shape)
        # Short lateral ravines open gaps in the shelves around the major spur.
        width = (6. + .115 * axis["width"]) * (1. - .32*t)
        taper = 1. - smoothstep((t-.52)/.48) if axis["head"] else 1.
        shoulder = 1. - smoothstep((dist.reshape(parent.shape)/width-.13)/1.25)
        footprint = np.maximum(footprint, shoulder*(.25+.75*taper))
    footprint = gaussian_filter(footprint, 1.9)
    edge = np.minimum.reduce([rows, cols, 200-rows, 200-cols])
    # Use the warping only on this bank, with an unmodified 150 m trunk collar.
    weight = footprint * smoothstep((inland-3.)/10.) * smoothstep(edge/10.)
    # Farther inland the floor samples progressively higher on the donor bank.
    # This transports the existing cliff faces and their relief around the spur.
    donor_inland = 4. + .20*np.maximum(inland-4.,0.)
    source_row = rows - side * weight * np.maximum(inland-donor_inland,0.)
    warped = map_coordinates(parent, [source_row, cols], order=1, mode="nearest")
    # Deep headcuts tend to pack several inherited risers into one native
    # sample. Spread the displaced relief across the bank and keep some of
    # the stationary ribs, including relief finer than the displaced beds.
    lowering = np.maximum(parent - warped, 0.)
    broad = gaussian_filter(lowering, 3.5)
    original_ribs = parent - gaussian_filter(parent, 1.4)
    cut = .52*broad + .26*lowering - .35*original_ribs
    feather = smoothstep(footprint/.22) * smoothstep((inland-3.)/10.) * smoothstep(edge/10.)
    return parent - feather * np.maximum(cut, 0.)
