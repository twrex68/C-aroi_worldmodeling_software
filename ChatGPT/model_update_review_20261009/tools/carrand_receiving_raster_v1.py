"""Registered control sampling for appended receiving links and their parents.

No elevation is inferred here. Widths and depth stations are unchanged; the
saved native polyline is subdivided for the actual rounded-cell profiler.
"""
import numpy as np


def feature(data, index, native_geom, maximum_step_km=.125):
    lo, hi = data['geometry_offset'][index:index + 2]
    a, b = data['station_offset'][index:index + 2]
    line = data['geometry_native_yx'][lo:hi]
    native_arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    frac = native_arc / native_arc[-1]
    # Use the actual metric at each segment midpoint to set subdivision count.
    dense = [0., 1., *frac.tolist(), *data['station_frac'][a:b].tolist()]
    for i in range(len(line) - 1):
        mid = (line[i] + line[i + 1]) / 2
        g = native_geom.geom_grid(np.array([mid[0]]), np.array([mid[1]]))
        delta = line[i + 1] - line[i]
        length = float(np.hypot(g['gyy'] * delta[0] + g['gyx'] * delta[1],
                                g['gxy'] * delta[0] + g['gxx'] * delta[1]).item())
        count = max(1, int(np.ceil(length / maximum_step_km)))
        dense.extend(np.linspace(frac[i], frac[i + 1], count + 1).tolist())
    f = np.unique(np.asarray(dense))
    y = np.interp(f, frac, line[:, 0])
    x = np.interp(f, frac, line[:, 1])
    widths = np.interp(f, data['station_frac'][a:b], data['station_width_km'][a:b])
    depths = np.interp(f, data['station_frac'][a:b], data['station_depth_m'][a:b])
    return dict(y=y, x=x, frac=f, radius=widths * .5, depth=depths, vertex_frac=frac)


def stamp(feature, bbox, select=None):
    """The actual consumer rounds centres and averages repeated-cell radii."""
    y0, y1, x0, x1 = bbox
    y = np.round(feature['y']).astype(np.int64) - y0
    x = np.round(feature['x']).astype(np.int64) - x0
    take = (y >= 0) & (y < y1 - y0) & (x >= 0) & (x < x1 - x0)
    if select is not None:
        take &= select
    yy, xx = y[take], x[take]
    count = np.zeros((y1 - y0, x1 - x0), np.int32)
    radius_sum = np.zeros(count.shape, np.float64)
    depth_sum = np.zeros(count.shape, np.float64)
    np.add.at(count, (yy, xx), 1)
    np.add.at(radius_sum, (yy, xx), feature['radius'][take])
    np.add.at(depth_sum, (yy, xx), feature['depth'][take])
    return dict(trunk=count > 0, count=count, radius=radius_sum / np.maximum(count, 1),
                depth=depth_sum / np.maximum(count, 1))
