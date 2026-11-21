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
