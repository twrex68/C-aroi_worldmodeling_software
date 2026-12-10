"""Vary shelf width continuously along the existing material belts."""
import numpy as np
from scipy.ndimage import gaussian_filter

def shelf_width(strength):
    field=gaussian_filter(np.log(strength),sigma=14)
    low,high=np.percentile(field,[18,82])
    if high<=low: raise ValueError('Material field has no resolved lateral contrast')
    t=np.clip((field-low)/(high-low),0,1)
    return .80*t*t*(3-2*t)

def band(q,width):
    # Periodic triangular smoothing of the two hinges. Overlap as a shelf
    # pinches out is intentional. At zero width the bed is exactly unmodified.
    w=.14
    steep=(1-.18*width)/(1-width)
    h=np.where(q<width,.18*q,.18*width+(q-width)*steep)
    def correction(d):
        d=np.minimum(d,1-d)
        return np.maximum(w-d,0)**3/(6*w*w)
    return h+(steep-.18)*(correction(abs(q-width))-correction(q))
