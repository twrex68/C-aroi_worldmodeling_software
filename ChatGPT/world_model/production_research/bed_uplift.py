"""Continuous inherited beds as interior boundaries for uplift."""
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from .valley_refinement import ramp
from .uplift_valley import prepare_uplift, transfer


def impose(mass,base,reference,receiver,editable,paths,grade,spacing,lower,upper,
           area=12.e6,reach=1350.,floor_width=180.):
    """Replace redundant low path caps within the inherited bed corridor.

    Non-editable heights remain exact. Call before clipping or erosion.
    Returns new bounds and a drainage-sensitive response for every cycle.
    """
    empty=np.zeros_like(mass)
    _,_,floor=transfer(base,receiver,editable,spacing,base,empty,empty,
                       area=area,reach=reach,floor_width=floor_width)
    # Keep isolated controls and the original constraints outside the
    # replacement corridor. Retain the current bed on the whole band.
    step=np.asarray(spacing)
    near=distance_transform_edt(~floor,sampling=step) if floor.any() else np.full_like(mass,np.inf)
    band=ramp(1.65-near/reach)*editable
    lo=lower.copy()
    hi=upper.copy()
    replace=paths & editable & (near<.60*reach)
    hi[replace]=np.maximum(hi[replace],base[replace])
    hi[floor]=lo[floor]=base[floor]
    # Resolve the upper tributaries on the proposed relief before
    # imposing the bed. Vary grades along valleys and across spurs.
    cover=gaussian_filter(floor.astype(float),.44*reach/step)
    deficit=gaussian_filter(floor*np.maximum(0.,mass-base),.44*reach/step)
    depth=deficit/(cover+.003)
    active=band*ramp((depth/reach-.045)/.22)
    preliminary=mass+.55*(reference-gaussian_filter(reference,.30*reach/step))*active
    weight,slope,load=prepare_uplift(preliminary,base,floor,editable,grade,spacing,reach)
    # Local relief controls the substrate that survives repeated slope
    # limiting. The grade bounds are geometric, not erosion rates.
    spur=preliminary-gaussian_filter(preliminary,.28*reach/step)
    slope=np.clip(slope+.16*active*np.tanh(spur/(.045*reach)),.26,1.12)
    return lo,hi,floor,active,weight,slope,load


def replace_structure(carved,reference,spacing,reach=1350.):
    """Replace wall-scale form, preserving fine reference relief."""
    delta=carved-reference
    return gaussian_filter(delta,.065*reach/np.asarray(spacing))
