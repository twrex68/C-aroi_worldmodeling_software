"""Full-native Stage C unit noise, including its second float32 normalization.

v3 extends the coefficient preflight to 205 MB for the 12 km fabric field.
The enforced 256 MiB job policy is unchanged; strips and outputs remain bounded.

The legacy full-array float32 reductions are replaced with bounded float64
moments rounded to float32. Numerical tolerance, never byte equivalence, is the
contract. Lattices, native origin, octave keys and spatial scales are unchanged.
"""
import numpy as np
from scipy import ndimage as ndi
import carrand_source_noise_v1 as base


def unit_windows(shape,scale,keys,boxes,octaves=3,block_rows=8):
    coefficient_bytes=sum(np.prod([int(np.ceil(v/max(2.,scale/2**k)))+27 for v in shape])*8 for k in range(octaves))
    if coefficient_bytes>205_000_000:raise ValueError('Coefficient scope exceeds bounded source pilot')
    coeffs=[base.coefficients(shape,scale,keys,k) for k in range(octaves)]
    amp_total=sum(.5**k for k in range(octaves))
    def blocks():
        for y in range(0,shape[0],block_rows):
            n=min(block_rows,shape[0]-y);out=np.zeros((n,shape[1]),np.float64)
            for k,(coeff,step,pad) in enumerate(coeffs):
                values=ndi.affine_transform(coeff,np.diag(step),offset=[(y+.5)*step[0]-.5+pad,.5*step[1]-.5+pad],
                    output_shape=out.shape,order=3,mode='nearest',prefilter=False)
                out+=.5**k*values
            out/=amp_total
            yield y,out
    count=shape[0]*shape[1];s=0.;ss=0.
    for _,a in blocks():s+=float(a.sum());ss+=float(np.einsum('ij,ij->',a,a))
    mean=s/count;sd=np.sqrt(ss/count-mean*mean)
    if not np.isfinite(sd) or sd<=0:raise ValueError('Invalid first global normalization')
    windows=[np.empty((b[1]-b[0],b[3]-b[2]),np.float32) for b in boxes];s2=0.;ss2=0.
    for y,a in blocks():
        f=((a-mean)/sd).astype(np.float32)
        s2+=float(f.sum(dtype=np.float64));ss2+=float(np.einsum('ij,ij->',f,f,dtype=np.float64))
        for b,w in zip(boxes,windows):
            ya,yb=max(y,b[0]),min(y+len(f),b[1])
            if ya<yb:w[ya-b[0]:yb-b[0]]=f[ya-y:yb-y,b[2]:b[3]]
    mu=np.float32(s2/count);sigma=np.float32(np.sqrt(ss2/count-float(mu)**2))
    if not np.isfinite(sigma) or sigma<=0:raise ValueError('Invalid Stage C global normalization')
    return [np.clip((w-mu)/sigma,-2.5,2.5) for w in windows],dict(native_shape=list(shape),global_cells=count,
        scale_px=scale,seed_keys=list(keys),octaves=octaves,coefficient_bytes=int(coefficient_bytes),
        first_mean=mean,first_std=float(sd),stagec_mean=float(mu),stagec_std=float(sigma),
        reduction='Bounded float64 moments rounded to float32; numerical tolerance applies')
