"""Measure the R12-2 elevation relation on a complete, spatially registered plain ring."""
import numpy as np
from scipy.ndimage import binary_dilation

from .contracts import ContractError


def plain_ring(body, plain, radius):
    body, plain = np.asarray(body, dtype=bool), np.asarray(plain, dtype=bool)
    if body.ndim != 2 or plain.shape != body.shape or not body.any() or np.any(body & plain):
        raise ContractError('Lake and surrounding plain must be separate cells on the same grid')
    if type(radius) is not int or radius < 1:
        raise ContractError('Positive ring width in grid cells required')
    ys, xs = np.nonzero(body)
    if (ys.min() < radius or xs.min() < radius or ys.max()+radius >= body.shape[0]
            or xs.max()+radius >= body.shape[1]):
        raise ContractError('Lake footprint requires a complete halo before measuring its plain')
    return binary_dilation(body, structure=np.ones((3,3),bool), iterations=radius) & plain


def measure_stage(ring, built_height, cell_area=1.0):
    """A partial set reports its coverage. Only complete land heights give a lake elevation."""
    ring, height = np.asarray(ring,dtype=bool), np.asarray(built_height)
    if ring.ndim != 2 or height.shape != ring.shape or not ring.any():
        raise ContractError('Nonempty aligned ring and elevation arrays required')
    area = np.broadcast_to(np.asarray(cell_area,dtype=np.float64),ring.shape)[ring]
    if not np.all(np.isfinite(area) & (area > 0)):
        raise ContractError('Each ring sample needs a positive finite horizontal area')
    values = height[ring]
    valid = np.isfinite(values)
    total = float(np.sum(area))
    result = dict(ring_samples=len(values), present_samples=int(valid.sum()), area_fraction=float(np.sum(area[valid])/total),
                  mean_plain_m=None, lake_stage_m=None)
    if valid.all():
        result['mean_plain_m'] = float(np.average(values.astype(np.float64),weights=area))
        result['lake_stage_m'] = result['mean_plain_m'] - 35.0
    return result
