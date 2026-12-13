"""Reach-scale terrain transport and cross sections with hard bank constraints."""
import numpy as np
from scipy.ndimage import gaussian_filter
from .valley_refinement import ValleyScale, refine_valleys, ramp


def support_floors(height, editable, spacing):
    """Raise an editable crevice where both lips are immutable.

    No extrapolation across the edge. Combine directions by maximum so
    intersections do not accumulate corrections. The result still needs
    the caller's downstream constraints and drainage reconstruction.
    """
    z = np.asarray(height, dtype=float)
    free = np.asarray(editable, dtype=bool)
    step = np.asarray(spacing, dtype=float)
    if (z.ndim != 2 or free.shape != z.shape or step.shape != (2,) or
            not np.isfinite(z).all() or not np.isfinite(step).all() or np.any(step <= 0)):
        raise ValueError("finite terrain, matching mask and positive spacing required")
    result = z.copy()
    r, c = np.nonzero(free[1:-1,1:-1])
    r, c = r+1, c+1
    for a,b in ((1,0),(0,1),(1,1),(1,-1)):
        trapped = ~(free[r+a,c+b] | free[r-a,c-b])
        y,x = r[trapped],c[trapped]
        pitch = np.hypot(a*step[0], b*step[1])
        rise = np.minimum(z[y+a,x+b],z[y-a,x-b])-z[y,x]
        # Share the same transition interval and wall slope as bank easing.
        delta = ramp((rise/pitch-.30)/.26)*np.maximum(0,rise-.34*pitch)
        result[y,x] = np.maximum(result[y,x],z[y,x]+delta)
    return result


def corridors(height, receiver, editable, spacing, *, scale=ValleyScale(8.e5,2000.)):
    """Use broad spur and hollow relief to steer reaches past valley shoulders.

    The regional background is removed so a regional tilt alone cannot
    dominate this additional guidance. The height field itself is not
    blurred. Supply true metric spacing, a valid flow graph and a halo.
    """
    z = np.asarray(height, dtype=float)
    step = np.asarray(spacing, dtype=float)
    if step.shape != (2,) or not np.isfinite(step).all() or np.any(step<=0):
        raise ValueError("two positive pitches required")
    def smooth(fraction):
        return gaussian_filter(z,scale.length*fraction/step,mode="nearest")
    shoulders = (smooth(.08)-smooth(.32))/(.055*scale.length)
    moved,stats = refine_valleys(z,receiver,editable,step,scale=scale,
                                 resistance=shoulders,ease_banks=False,coherent=True)
    # Outlets are hard controls even if editable in the input.
    mask = np.asarray(editable,bool) & (receiver != np.arange(z.size).reshape(z.shape))
    result = support_floors(moved,mask,step)
    stats['floor_support'] = int((result!=moved).sum())
    stats['changed'] = int((result!=z).sum())
    stats['max_change_m'] = float(abs(result-z).max())
    return result,stats
