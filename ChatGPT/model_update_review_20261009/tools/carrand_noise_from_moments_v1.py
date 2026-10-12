"""Sample original native noise with verified full-sheet moments, one octave at a time.

Interpolation retains the prior full-width, globally aligned row blocks. No
local normalization, cropped random lattice or new seed is introduced.
"""
import numpy as np
from scipy import ndimage as ndi
import carrand_source_noise_v1 as base


def sample(shape, boxes, stats, normalization, block_rows):
    shape=tuple(shape)
    saved_shape=stats.get('shape',stats.get('native_shape'))
    if list(shape)!=saved_shape or stats['global_cells']!=int(np.prod(shape)):
        raise ValueError('Global moments belong to a different native grid')
    if normalization not in ('value','unit') or block_rows<1:
        raise ValueError('Unsupported normalization or interpolation strip')
    if any(not(0<=b[0]<b[1]<=shape[0] and 0<=b[2]<b[3]<=shape[1]) for b in boxes):
        raise ValueError('Noise window lies outside the original sheet')
    scale=stats['scale_px'];keys=stats['seed_keys'];octaves=stats['octaves'];persistence=stats.get('persistence',.5)
    peak_coeff=max(int(np.prod([int(np.ceil(v/max(2.,scale/2**k)))+27 for v in shape]))*8 for k in range(octaves))
    output_bytes=sum((b[1]-b[0])*(b[3]-b[2])*8 for b in boxes)
    if peak_coeff+output_bytes>175_000_000:
        raise ValueError('Coefficient plus output preflight exceeds this bounded sampler')
    windows=[np.zeros((b[1]-b[0],b[3]-b[2]),np.float64) for b in boxes]
    rows=sorted({y for b in boxes for y in range((b[0]//block_rows)*block_rows,b[1],block_rows)})
    for k in range(octaves):
        coeff,step,pad=base.coefficients(shape,scale,keys,k)
        for y in rows:
            n=min(block_rows,shape[0]-y)
            values=ndi.affine_transform(coeff,np.diag(step),
                offset=[(y+.5)*step[0]-.5+pad,.5*step[1]-.5+pad],
                output_shape=(n,shape[1]),order=3,mode='nearest',prefilter=False)
            values*=persistence**k
            for b,out in zip(boxes,windows):
                ya,yb=max(y,b[0]),min(y+n,b[1])
                if ya<yb:out[ya-b[0]:yb-b[0]]+=values[ya-y:yb-y,b[2]:b[3]]
            del values
        del coeff
    amp=sum(persistence**k for k in range(octaves))
    mean,std=(stats['raw_mean'],stats['raw_std']) if normalization=='value' else (stats['first_mean'],stats['first_std'])
    if not np.isfinite(mean) or not np.isfinite(std) or std<=0:
        raise ValueError('Invalid saved full-sheet moments')
    result=[]
    for w in windows:
        w/=amp
        value=((w-mean)/std).astype(np.float32)
        if normalization=='unit':
            value=np.clip((value-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2.5,2.5)
        result.append(value)
    return result,dict(peak_coefficient_bytes=peak_coeff,retained_float64_bytes=output_bytes,
        global_moments_reused=True,local_normalization=False,block_rows=block_rows,interpolated_row_blocks=len(rows))
