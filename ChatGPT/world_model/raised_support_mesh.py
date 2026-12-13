"""Continuous raised-land support without artificial interior closure corners.

The physical network already supplies irregular support vertices and downhill
stages. Inserting a corner in every coarse cell retriangulated that network and
created low points. Interpolate the physical vertices and actual outlet points;
extend only outside their convex hull, uphill from its nearest boundary.
This is support geometry, not a final terrain or drainage acceptance test.
"""
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree


class StageMesh:
    def __init__(self, data, exact_ports=None):
        self.coords = np.asarray(data['coords'])
        self.step = np.asarray(data['step'])
        pos = np.asarray(data['pos'])
        channel = np.asarray(data['channel'])
        terminal = np.asarray(data['terminal'], dtype=bool)
        if (pos.ndim != 2 or pos.shape[1] != 2 or channel.shape != (len(pos),)
                or terminal.shape != channel.shape or not terminal.any()
                or not np.isfinite(pos).all() or not np.isfinite(channel).all()
                or self.step.shape != (2,) or not (self.step > 0).all()):
            raise ValueError('Invalid physical stage supports')
        allpos, allz = pos, channel
        allowed_sinks = pos[terminal]
        if exact_ports is not None:
            ports, levels = map(np.asarray, exact_ports)
            if ports.ndim != 2 or ports.shape[1] != 2 or levels.shape != (len(ports),):
                raise ValueError('Invalid exact outlet supports')
            allpos = np.vstack((allpos, ports))
            allz = np.r_[allz, levels]
            allowed_sinks = np.vstack((allowed_sinks, ports))
        if not np.isfinite(allpos).all() or not np.isfinite(allz).all():
            raise ValueError('Nonfinite stage support')
        order = np.lexsort((allpos[:, 1], allpos[:, 0]))
        allpos, allz = allpos[order], allz[order]
        duplicate = np.r_[False, np.all(np.diff(allpos, axis=0) == 0., axis=1)]
        if np.any(duplicate & (allz != np.r_[allz[0], allz[:-1]])):
            raise ValueError('Conflicting physical support stages')
        self.positions, self.stages = allpos[~duplicate], allz[~duplicate]
        self.tree = cKDTree(self.positions)
        self.interpolator = LinearNDInterpolator(self.positions, self.stages, fill_value=np.nan)
        tri = self.interpolator.tri
        ind, adjacent = tri.vertex_neighbor_vertices
        allowed = set(map(tuple, allowed_sinks))
        # A piecewise linear interior cannot have a lower point than all of its
        # vertices. Reject unintended vertex minima rather than pit-fill them.
        for i, level in enumerate(self.stages):
            if (tuple(self.positions[i]) not in allowed and
                    not np.any(self.stages[adjacent[ind[i]:ind[i + 1]]] < level)):
                raise ValueError('Physical stage mesh has an unintended local minimum')
        hull = tri.convex_hull
        self.hull_a = self.positions[hull[:, 0]]
        self.hull_v = self.positions[hull[:, 1]] - self.hull_a
        self.hull_l2 = np.einsum('ij,ij->i', self.hull_v, self.hull_v)
        self.hull_z = self.stages[hull[:, 0]]
        self.hull_dz = self.stages[hull[:, 1]] - self.hull_z
        self.cell_membership = set(map(tuple, self.coords.tolist()))

    def __call__(self, points):
        points = np.asarray(points)
        if points.ndim != 2 or points.shape[1] != 2 or not np.isfinite(points).all():
            raise ValueError('Invalid support query')
        coarse = np.floor(points / self.step + .5).astype(int)
        if any(tuple(p) not in self.cell_membership for p in coarse):
            raise ValueError('Support query outside known physical cells')
        levels = np.asarray(self.interpolator(points))
        outside = np.flatnonzero(~np.isfinite(levels))
        # Keep query memory bounded without making the geometric result depend
        # on how the caller partitions tiles, overlaps or restart batches.
        for start in range(0, len(outside), 2048):
            ids = outside[start:start + 2048]
            off = points[ids, None, :] - self.hull_a
            t = np.clip(np.sum(off * self.hull_v, axis=2) / self.hull_l2, 0., 1.)
            delta = off - t[..., None] * self.hull_v
            distance2 = np.einsum('ijk,ijk->ij', delta, delta)
            edge = np.argmin(distance2, axis=1)
            rows = np.arange(len(ids))
            levels[ids] = (self.hull_z[edge] + t[rows, edge] * self.hull_dz[edge]
                           + 3.2 * np.sqrt(distance2[rows, edge]))
        distance, index = self.tree.query(points)
        exact = distance == 0.
        levels[exact] = self.stages[index[exact]]
        if not np.isfinite(levels).all():
            raise ValueError('Uncovered stage support')
        return levels
