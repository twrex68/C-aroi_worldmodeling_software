"""Restore local outlet access on the native C2 datum for a floors-follow plain."""
import numpy as np
from numba import njit
from cearoi_erosion_v4 import _step_len_m


@njit(cache=True)
def _open_paths(height, parent, fixed, ports, pits, h, w, gyy, gxy, gyx, gxx):
    """Only lower a blocked receiver. Every edited path strictly descends on the parent."""
    touched = np.zeros(height.size, np.bool_)
    operations = 0
    for origin in pits:
        cell = origin
        while not ports[cell]:
            y, x = divmod(cell, w)
            receiver = -1
            best_grade = 0.
            already_drains = False
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    yy, xx = y + dy, x + dx
                    if (dy == 0 and dx == 0) or yy < 0 or yy >= h or xx < 0 or xx >= w:
                        continue
                    neighbor = yy*w + xx
                    if height[neighbor] < height[cell]:
                        already_drains = True
                        break
                    drop = parent[cell] - parent[neighbor]
                    if drop > 0.:
                        length = _step_len_m(gyy, gxy, gyx, gxx, cell, dy, dx)
                        grade = drop / length
                        if grade > best_grade:
                            best_grade = grade
                            receiver = neighbor
                if already_drains:
                    break
            if already_drains:
                break
            if receiver < 0 or fixed[receiver]:
                return operations, touched, cell
            # Pass on at most the donor's uplift. The absolute height guard handles a
            # parent drop below one ULP at the raised height without cutting below C2.
            stage = min(parent[receiver] + (height[cell] - parent[cell]),
                        np.nextafter(height[cell], -np.inf))
            if stage < parent[receiver] or stage >= height[cell]:
                return operations, touched, cell
            height[receiver] = stage
            touched[receiver] = True
            operations += 1
            cell = receiver
    return operations, touched, -1


def repair(native_parent, base32, proposed32, fixed, ports, upper32, lower32, vectors, interior_minima):
    """Return float64 heights and translated bounds. Failure never mutates a caller's arrays."""
    parent = np.asarray(native_parent)
    if (parent.dtype != np.float64 or parent.shape != base32.shape or not np.isfinite(parent).all()
            or not np.array_equal(parent.astype(np.float32).view(np.uint32), base32.view(np.uint32))):
        raise ValueError("Native C2 parent must round bit-exactly to the producer input")
    parent = np.ascontiguousarray(parent)
    def transport(level):
        change = level.astype(np.float64) - base32
        result = np.ascontiguousarray(parent + change)
        np.copyto(result, parent, where=change == 0.)
        return result

    height = transport(proposed32)
    upper, lower = transport(upper32), transport(lower32)
    if (np.any(height < parent) or np.any(height < lower) or np.any(height > upper)
            or not np.array_equal(height[fixed].view(np.uint64), parent[fixed].view(np.uint64))):
        raise ValueError("Initial floors-follow height is outside its fixed controls or registered envelope")
    pits = np.flatnonzero(interior_minima(height, ports))
    operations, changed, blocked = _open_paths(height.ravel(), parent.ravel(), fixed.ravel(), ports.ravel(),
                                                pits, *height.shape, *vectors)
    if blocked >= 0:
        raise ValueError(f"No native descending D8 path at nonport {divmod(int(blocked), height.shape[1])}")
    if np.any(height < parent) or np.any(height < lower) or np.any(height > upper):
        raise ValueError("Native repair left the registered height envelope")
    if not np.array_equal(height[fixed].view(np.uint64), parent[fixed].view(np.uint64)):
        raise ValueError("Native repair changed a fixed height")
    stats = dict(initial_nonport_minima=int(pits.size), initial_fixed_minima=int(fixed.ravel()[pits].sum()),
                 lowering_operations=int(operations), distinct_lowered_cells=int(changed.sum()))
    return height, lower, upper, stats
