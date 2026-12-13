"""Preserve registered controls and drainage while adjusting short-wave relief on a held frontage."""
import numpy as np
from scipy import ndimage
from world_model.lp_plain_catchment import raw_receivers,minimal_drainage

def forms(original,fixed,base,wet,dy,dx,raise_limit):
    # The transform acts only above every fixed datum. Its strictly positive
    # derivative keeps all original height orderings and the mapped outlets.
    knee=float(original[fixed].max());high=np.maximum(original-knee,0.)
    span=float(np.percentile(high[high>0],75))
    if span<=0:return
    for exponent in (.80,1.20,.60,1.40):
        component=span*(high/span)**exponent
        for share in (.94,.84,.75,1.):
            z=np.where(original>knee,knee+share*component,original)
            if np.max(z-base)<=raise_limit+1e-5:
                yield z,dict(method='monotone upper-height curve',exponent=exponent,share=share,knee_m=knee)
    # A residual of the same geographically seeded surface is added only on ground
    # outside all fixed seams. This retains the regional grade and valley geometry.
    sigma=2.
    residual=original-ndimage.gaussian_filter(original,sigma,mode='nearest')
    distance=ndimage.distance_transform_edt(~fixed)
    taper=np.minimum(np.maximum((distance-1)/10.,0),1)
    taper=taper*taper*(3-2*taper)
    for detail in (.2,.4,.6,.8,-.2,-.4):
        adjusted=original+detail*residual*taper
        adjusted=np.maximum(base,np.minimum(adjusted,base+raise_limit))
        adjusted[fixed]=original[fixed]
        for share in (1.,.92,.84):
            z=np.where(adjusted>knee,knee+share*(adjusted-knee),adjusted)
            rec=raw_receivers(z,~wet,dy,dx)
            if (rec[~wet]<0).any():
                z=minimal_drainage(z,~wet,wet)
            if not np.array_equal(z[fixed],original[fixed]) or np.max(z-base)>raise_limit+1e-5:
                continue
            yield z,dict(method='two-cell ground residual',detail=detail,sigma_cells=sigma,share=share,knee_m=knee)
