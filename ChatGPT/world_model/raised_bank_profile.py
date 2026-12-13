"""Invert a hillslope section through shared rock layers, in physical units.

Rock contacts are elevations supplied by the regional construction, rather
than distance bands extruded around every river. This is an own-form geometry
primitive, not an Earth-calibrated erosion law or terrain acceptance criterion.
"""
import numpy as np


def layered_bank_height(distance_m, bed_m, ceiling_m, layers_m, soft_slope, hard_slope):
    """Walk the available horizontal run through soft and resistant intervals.

    Layers are ordered (bottom, top) elevation arrays. Slopes are dimensionless.
    The exact piecewise solution avoids height quantization from a finite
    bisection or repeated fixed-size carving steps.
    """
    distance, bed, ceiling, soft, hard = np.broadcast_arrays(
        distance_m, bed_m, ceiling_m, soft_slope, hard_slope)
    if (not all(np.isfinite(v).all() for v in (distance, bed, ceiling, soft, hard))
            or np.any(distance < 0) or np.any(soft <= 0) or np.any(hard <= 0)):
        raise ValueError('Finite distances, stages and positive slopes required')
    ceiling = np.maximum(ceiling, bed)
    height = bed.copy()
    remaining = distance.copy()
    previous_top = np.full(height.shape, -np.inf)
    for bottom, top in layers_m:
        bottom, top = np.broadcast_arrays(bottom, top, bed)[:2]
        if (not np.isfinite(bottom).all() or not np.isfinite(top).all()
                or np.any(top <= bottom) or np.any(bottom < previous_top)):
            raise ValueError('Ordered, non-overlapping rock layers required')
        soft_height = np.maximum(0., np.minimum(bottom, ceiling) - height)
        run = np.minimum(remaining, soft_height / soft)
        height += run * soft
        remaining -= run
        hard_height = np.maximum(0., np.minimum(top, ceiling) - height)
        # If the soft interval was only partly crossed, no run remains.
        run = np.minimum(remaining, hard_height / hard)
        height += run * hard
        remaining -= run
        previous_top = top
    height += np.minimum(remaining * soft, np.maximum(0., ceiling - height))
    return height
