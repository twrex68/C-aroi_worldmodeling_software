"""Sculpt an inherited 50 m surface from a mouth and linked valley axes.

Sketch points are pixel centers on the north-up local window. Elevations and
distances inside the operator are metres. No Earth heights enter the carve.
"""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from .terrain_inherited import _sample_course


def carve(parent, sketch):
    if parent.shape != (201, 201) or not np.isfinite(parent).all():
        raise ValueError("Expected a finite 10 km by 10 km native window")
    row, col = np.indices(parent.shape)
    points = np.column_stack((col.ravel(), row.ravel())) * 50.
    # Terminate each head against the local plateau. Connected child floors
    # inherit the height of their attachment to the parent incision.
    terrain = parent.astype(float).copy()
    softened = gaussian_filter(terrain, 2.8)
    floors = []
    influence = np.zeros_like(terrain)
    for axis in sketch:
        path = np.asarray(axis["path"])
        xy, chain = _sample_course(path * 50.)
        keep = chain >= 0
        xy, chain = xy[keep], chain[keep]
        if axis["parent"] is None:
            mouth = parent[path[0, 1], path[0, 0]]
        else:
            trunk_xy, trunk_z = floors[axis["parent"]]
            attach = np.argmin(np.linalg.norm(trunk_xy - xy[0], axis=1))
            mouth = trunk_z[attach]
        t = chain / chain[-1]
        end = parent[path[-1, 1], path[-1, 0]] + 35
        floor = mouth + axis["rise"] * chain
        if axis["head"]:
            floor += max(0., end - floor[-1]) * t**2.6
        floors.append((xy, floor))
        dist, near = cKDTree(xy).query(points)
        near, dist = near.reshape(parent.shape), dist.reshape(parent.shape)
        # Directional walls produce a wide inside shoulder and narrow face.
        tangent = np.gradient(xy, axis=0)
        offset = points.reshape(*parent.shape, 2) - xy[near]
        cross = tangent[near, 0]*offset[:,:,1] - tangent[near, 1]*offset[:,:,0]
        side = np.tanh(cross / 2400.)
        width = axis["width"] * (1. - .62*t[near])
        bank = np.maximum(0., dist - width)
        grade = axis["grade"] * (1. + .17*side + .10*np.sin(chain[near]/680.))
        above = bank * grade
        # One finite bed outcrop. It pinches out along strike, and each
        # side-valley cuts its own opening through the older wall.
        ledge = 68*np.exp(-((t[near]-.53)/.31)**4) * (.55+.45*side)
        contact = 210 + .023*chain[near]
        face = ledge * (np.tanh((above-contact)/32.)+1.)/2.
        section = floor[near] + .06*np.minimum(dist, width) + above + face
        terrain = np.minimum(terrain, section)
        influence = np.maximum(influence, np.clip((parent-section+120.)/220.,0,1))
    # Remove inherited fine terracing immediately along newly exposed shoulders.
    terrain = np.minimum(terrain, parent + influence * (softened-parent))
    edge = np.minimum.reduce([row,col,200-row,200-col])
    fade = np.clip(edge/12.,0,1)
    return parent + fade*fade*(3.-2.*fade)*(terrain-parent)
