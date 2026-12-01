"""Distinguish convergent channels from runoff spread across a rock face.

This is a reduced channelization closure, not an edit to terrain heights.
Measured cross-slope convergence and physical contributing area modulate the
stream-power coefficient. Applying channel incision to every strip of sheet
flow creates raking even with conservative MFD and an unfrozen flow graph.
The convergence calculation follows the complete F3 refinement's geometric
diagnosis, without reusing its construction-specific compensating cut.
"""
import numpy as np
from scipy import ndimage


def fraction(surface_m, drainage_area_m2, spacing_m=50., *, width_m=200.,
             area_scale_m2=1000000., diffuse_share=.01):
    z, area = np.asarray(surface_m, float), np.asarray(drainage_area_m2, float)
    if (z.ndim != 2 or z.shape != area.shape or min(z.shape) < 3 or
            not np.isfinite(z).all() or not np.isfinite(area).all() or np.any(area < 0.) or
            spacing_m <= 0. or width_m <= 0. or area_scale_m2 <= 0. or
            not 0. <= diffuse_share <= 1.):
        raise ValueError('Finite native surface, physical areas and channelization scales required')
    # Smoothing measures physical shape at an incision-width scale. The
    # smoothed field never replaces the saved bed or its material inventory.
    measured = ndimage.gaussian_filter(z, .7*width_m/spacing_m, mode='nearest')
    gy, gx = np.gradient(measured, spacing_m)
    slope = np.maximum(.005, np.hypot(gx, gy))
    tx, ty = -gy/slope, gx/slope
    hxy, hxx = np.gradient(gx, spacing_m)
    hyy, hyx = np.gradient(gy, spacing_m)
    curvature = tx*tx*hxx+tx*ty*(hxy+hyx)+ty*ty*hyy
    sag = np.maximum(0., curvature)*width_m**2
    t = np.clip(sag/8., 0., 1.)
    convergent = t*t*(3.-2.*t)
    trunk = (area/(area+area_scale_m2))**2
    return diffuse_share+(1.-diffuse_share)*np.maximum(convergent, trunk)
