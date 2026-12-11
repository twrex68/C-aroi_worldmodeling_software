"""Relief-guided redistribution on a native 50 m canyon surface."""
import numpy as np
from scipy.ndimage import gaussian_filter


def spur_and_hollow_shift(surface_m):
    """Return a bedrock adjustment in metres, before protection and volume balancing.

    The 450 m surface describes individual spurs and hollows. Its departure
    from a 1.2 km neighborhood locates them without prescribing their positions
    or introducing periodic bands. The very short wavelength residual is
    excluded from both the position estimate and the edge-rounding adjustment.
    """
    local = gaussian_filter(surface_m, 9.0)
    regional = gaussian_filter(surface_m, 24.0)
    position = np.tanh((local - regional) / 45.0)
    edge_rounding = gaussian_filter(surface_m, 7.0) - gaussian_filter(surface_m, 1.7)
    return (0.75 + 0.35 * position) * edge_rounding + 40.0 * position
