"""Original return everywhere except explicitly infeasible shore constraints.

Repaired cells receive the native start plus the original filtered increment.
The repair mask is fixed before evolution. No final-height clipping is used.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from carrand_native_return_v1 import original_return

def local_return(state64,start32,driver_ref,native_shape,repair_y,repair_x,native_start):
    if start32.dtype!=np.float32 or start32.shape!=state64.shape:raise ValueError('Original model start required')
    result,operator=original_return(state64,driver_ref,native_shape)
    if len(repair_y)!=len(repair_x) or len(repair_y)!=len(native_start):raise ValueError('Misregistered repair controls')
    if not len(repair_y):return result,operator
    h,w=native_shape;hc,wc=start32.shape
    if wc!=w or np.any(repair_y<0) or np.any(repair_y>=h) or np.any(repair_x<0) or np.any(repair_x>=w):raise ValueError('Repair coordinate outside native grid')
    if len(np.unique(repair_y*w+repair_x))!=len(repair_y):raise ValueError('Duplicate repair coordinate')
    fy=hc/h;y=(np.asarray(repair_y)+.5)*fy-.5;q0=np.clip(np.floor(y).astype(int),0,hc-1);q1=np.clip(q0+1,0,hc-1);weight=np.clip(y-q0,0,1)
    delta=state64.astype(np.float32).astype(np.float64)-start32.astype(np.float64)
    smooth=gaussian_filter1d(delta,.5*fy,axis=0,mode='nearest')
    change=smooth[q0,repair_x]*(1-weight)+smooth[q1,repair_x]*weight
    result[repair_y,repair_x]=(np.asarray(native_start,dtype=np.float64)+change).astype(np.float32)
    if not np.isfinite(result).all():raise ValueError('Nonfinite local return')
    operator=dict(operator,localized_shore_repair_cells=len(repair_y),localized_method='native_start + original_positive_return(engine_float32_final - model_float32_start)',posthoc_clipping=False)
    return result,operator
