"""Measure four level-plain scalars from a screened Earth surface model."""
import numpy as np

from .contracts import ContractError
from .district_descriptors import FrameMeasure, FLOORS_V2, describe, conditioning_ranges
from .reference_use import validate_scalar_surface_contract


KEYS = ('slope_p50_deg', 'slope_p90_deg', 'relief_1km_mw_m', 'structure_hurst')


def level_plain_scalars(height, screened, treeless, transform, evidence):
    """Compare complete 50 m support with and without mapped trees. Return scalar summaries only."""
    validate_scalar_surface_contract(evidence)
    height, screened, treeless = map(np.asarray, (height, screened, treeless))
    if (height.ndim != 2 or screened.shape != height.shape or treeless.shape != height.shape
            or screened.dtype != bool or treeless.dtype != bool or np.any(treeless & ~screened)
            or not treeless.any() or not np.isfinite(height[screened]).all()):
        raise ContractError('Complete nested land-cover masks and finite screened heights are required')
    if (len(transform) not in (6, 9) or not np.isfinite(transform).all()
            or tuple(transform[:2]) != (50., 0.) or tuple(transform[3:5]) != (0., -50.)):
        raise ContractError('An aligned north-up 50 m square Earth frame is required')
    result = {}
    for name, mask in [('screened', screened), ('treeless', treeless)]:
        measure = FrameMeasure(height, mask, transform, spacing=50.)
        ranges = conditioning_ranges(describe([measure], FLOORS_V2))
        result[name] = {key: ranges[key] for key in KEYS}
        result[name]['eligible_area_km2'] = float(mask.sum()) * .0025
    return result
