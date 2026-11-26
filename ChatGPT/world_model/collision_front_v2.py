"""Bounded D02 front construction for a manufactured mountain/plain contact."""
import numpy as np


def carve_front(baseline_m, toe_distance_m, valley_distance_m, fixed, *,
                width_m, wavelength_m, relief_m, enabled=False):
    """Raise the structural front, then incise toward its assigned transverse valleys.

    Distances are in the physical frame of the request. Zero toe distance is
    the common boundary. The front flattens at the hinterland end of its width.
    All amplitudes here are fixture inputs, independently of future calibration.
    """
    base = np.asarray(baseline_m)
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all():
        raise ValueError("Finite float32 front baseline required")
    if not enabled:
        return base.copy()
    toe, valley, keep = map(np.asarray, (toe_distance_m, valley_distance_m, fixed))
    if (any(a.shape != base.shape for a in (toe, valley, keep)) or keep.dtype != bool
            or not np.isfinite(toe).all() or not np.isfinite(valley).all()
            or np.min(toe) < 0 or np.min(valley) < 0 or not np.any(toe == 0)):
        raise ValueError("A common toe, nonnegative metric distances and fixed mask are required")
    if not all(np.isfinite(v) and v > 0 for v in (width_m, wavelength_m, relief_m)):
        raise ValueError("Positive finite front scales required")
    u = np.minimum(toe / width_m, 1.)
    uplift = relief_m * u**2 * (3. - 2.*u)
    # Half of the nominal front relief is available for incision along the
    # mapped valley axes. Away from the axes the interfluves retain the crest.
    incision = .5 * uplift * np.exp(-.5 * (valley / (wavelength_m / 6.))**2)
    result = (base.astype(float) + uplift - incision).astype(np.float32)
    result[keep] = base[keep]
    return result


def carve_front_on_parent(parent_m, toe_distance_m, valley_distance_m, fixed, *,
                          width_m, wavelength_m, relief_m, enabled=False,
                          reference_receiver=None):
    """Apply the frozen front's metre increments to a float64 parent.

    An optional reference D8 forest limits the increment at a receiver to
    the smallest increment delivered from upstream. Every baseline descent
    retains its drop within float64 roundoff. A fixed donor hence preserves
    its entire original downhill path when the surrounding changes are raises.

    Indices address the local rectangle in row-major order. A value of -1
    designates a fixed externally verified exit or sanctioned sink. The caller
    provides the reference forest and owns its boundary and sink identities.
    """
    parent = np.asarray(parent_m)
    if parent.ndim != 2 or parent.dtype != np.float64 or not np.isfinite(parent).all():
        raise ValueError("Finite float64 parent required")
    if not enabled:
        return parent.copy()
    keep = np.asarray(fixed)
    base32 = parent.astype(np.float32)
    nominal = carve_front(base32, toe_distance_m, valley_distance_m, keep,
                          width_m=width_m, wavelength_m=wavelength_m,
                          relief_m=relief_m, enabled=True)
    increment = nominal.astype(np.float64) - base32
    result = np.ascontiguousarray(parent + increment)
    np.copyto(result, parent, where=increment == 0.)
    if reference_receiver is None:
        return result

    receiver = np.asarray(reference_receiver)
    if receiver.shape != parent.shape or not np.issubdtype(receiver.dtype, np.signedinteger):
        raise ValueError("Signed integer D8 receiver array required")
    receiver = receiver.ravel()
    if np.any(receiver < -1) or np.any(receiver >= parent.size):
        raise ValueError("Invalid D8 receiver index")
    linked = np.flatnonzero(receiver >= 0)
    target = receiver[linked]
    width = parent.shape[1]
    source_y, source_x = np.divmod(linked, width)
    target_y, target_x = np.divmod(target, width)
    base = parent.ravel()
    if (np.any(np.abs(source_y-target_y) > 1) or np.any(np.abs(source_x-target_x) > 1)
            or np.any(base[linked] <= base[target]) or not keep.ravel()[receiver < 0].all()):
        raise ValueError("Strict neighboring reference descent to fixed endpoints required")

    # Process donors before receivers. A reduced receiver becomes an upstream
    # constraint in turn. Never dig below the reference or raise a fixed cell.
    height = result.ravel()
    for donor in linked[np.argsort(base[linked], kind="stable")[::-1]]:
        dest = receiver[donor]
        allowed = base[dest] + (height[donor] - base[donor])
        if height[dest] > allowed:
            height[dest] = allowed
        if height[dest] >= height[donor]:
            height[dest] = np.nextafter(height[donor], -np.inf)
    if np.any(height < base) or not np.array_equal(result[keep].view(np.uint64), parent[keep].view(np.uint64)):
        raise ValueError("Front drainage limit violated reference heights")
    return result
