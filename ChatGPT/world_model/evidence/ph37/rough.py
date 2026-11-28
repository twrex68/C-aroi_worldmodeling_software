"""Re-derive LP-1's ruled regional base and fine canyonland relief."""

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import eased, gradnoise


def regional_lift(base, summit, membership, spacing, reach_km):
    """Evaluate the R102 60 km summit-support rule over the original LP-1 region."""
    margin = np.maximum(3, np.rint(reach_km / np.asarray(spacing)).astype(int) | 1)
    field = nd.maximum_filter(np.nan_to_num(summit), size=tuple(margin))
    near = np.maximum(base, nd.gaussian_filter(field, 20. / np.asarray(spacing)))
    support = membership > .01
    sigma = 60. / np.asarray(spacing)
    area = nd.gaussian_filter(support.astype(float), sigma)
    regional = nd.gaussian_filter(np.where(support, near, 0.), sigma)
    level = np.maximum(near, np.divide(regional, area, where=area > .001, out=np.zeros_like(base)))
    return membership * np.maximum(0., level - base)


def canyonland_shoulder(y_km, x_km, height_share, ridge_distance_km):
    """Build graded lower canyon walls, alternating bedrock benches and eroded remnants."""
    y, x, r, d = np.broadcast_arrays(y_km, x_km, height_share, ridge_distance_km)
    layers = .16 * gradnoise(y, x, 5.4, -.46, 293) + .11 * gradnoise(y, x, 2.1, .77, 131)
    resistance = np.clip(.96 + .34 * gradnoise(y, x, 12., .42, 476, 1.52), .70, 1.15)
    rounded = eased(d / 1.6)
    bench1 = eased((d - .48 - layers) / .32)
    bench2 = eased((d - 1.42 - 2. * layers) / .73)
    weak = gradnoise(y, x, 15.4, .66, 251, 1.26) + .57 * gradnoise(y, x, 5.42, -.33, 513)
    remnants = eased((weak + .29) / .68) * eased((d - 1.8) / 1.6)
    fraction = .15 + .05 * rounded + .065 * bench1 + .065 * bench2 + .22 * remnants
    return r * np.minimum(.55, resistance * fraction)
