"""Bounded nonperiodic legacy value-noise evaluation for Carrand source windows.

Keep the original sheet dimensions, octave lattices/seeds and global moments.
Only interpolation/reduction order differs; equality is numerical, not bitwise.
No complete noise raster or disk-sized intermediate is created.
"""
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as ndi
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_seeds_v1 as seeds


def coefficients(shape, scale, seed_keys, octave):
    s = max(2.0, scale/(2**octave))
    lattice_shape = tuple(int(np.ceil(v/s))+3 for v in shape)
    # scipy's mode="nearest" prefilter pads twelve edge samples. Fill the
    # interior directly, so a second full lattice allocation is unnecessary.
    pad = 12
    coeff = np.empty(tuple(v+2*pad for v in lattice_shape),np.float64)
    rng = seeds.rng(20260918, 'noise-v1', *seed_keys, octave)
    h,w = lattice_shape
    for y in range(0,h,8):
        n = min(8,h-y)
        coeff[pad+y:pad+y+n,pad:pad+w] = rng.standard_normal((n,w))
    coeff[pad:pad+h,:pad] = coeff[pad:pad+h,pad:pad+1]
    coeff[pad:pad+h,pad+w:] = coeff[pad:pad+h,pad+w-1:pad+w]
    coeff[:pad] = coeff[pad]
    coeff[pad+h:] = coeff[pad+h-1]
    ndi.spline_filter(coeff, order=3, output=coeff, mode='nearest')
    step = np.asarray([v/round(v*s) for v in lattice_shape],np.float64)
    return coeff, step, pad


def value_windows(shape, scale, seed_keys, boxes, octaves=1, persistence=.5, block_rows=8):
    if len(shape)!=2 or any(v<=0 for v in shape) or octaves<1 or block_rows<1:
        raise ValueError('Invalid source-noise geometry')
    if any(not (0<=b[0]<b[1]<=shape[0] and 0<=b[2]<b[3]<=shape[1]) for b in boxes):
        raise ValueError('Noise window outside the native sheet')
    # Preflight resident coefficient storage, separately from the unchanged
    # OS-enforced 256 MiB job bound. No fallback to a cropped seed is permitted.
    bytes_required = sum(np.prod([int(np.ceil(v/max(2.,scale/2**k)))+27 for v in shape])*8 for k in range(octaves))
    if bytes_required > 190_000_000:
        raise ValueError('Source noise coefficient set exceeds this measured pilot scope')
    coeffs = [coefficients(shape,scale,seed_keys,k) for k in range(octaves)]
    windows = [np.empty((b[1]-b[0],b[3]-b[2]),np.float64) for b in boxes]
    total_amp = sum(persistence**k for k in range(octaves))
    total = 0.; squares = 0.; count = 0
    for y0 in range(0,shape[0],block_rows):
        n = min(block_rows,shape[0]-y0)
        out = np.zeros((n,shape[1]),np.float64)
        for k,(coeff,step,pad) in enumerate(coeffs):
            offset = [(y0+.5)*step[0]-.5+pad, .5*step[1]-.5+pad]
            values = ndi.affine_transform(coeff,np.diag(step),offset=offset,output_shape=out.shape,
                                          order=3,mode='nearest',prefilter=False)
            out += persistence**k * values
            del values
        out /= total_amp
        total += float(out.sum(dtype=np.float64))
        squares += float(np.einsum('ij,ij->',out,out,dtype=np.float64))
        count += out.size
        for b,window in zip(boxes,windows):
            ya,yb = max(y0,b[0]),min(y0+n,b[1])
            if ya<yb:window[ya-b[0]:yb-b[0]] = out[ya-y0:yb-y0,b[2]:b[3]]
    mean = total/count
    variance = squares/count-mean*mean
    if not np.isfinite(variance) or variance<=0:
        raise ValueError('Invalid global noise moments')
    std = np.sqrt(variance)
    return [((w-mean)/std).astype(np.float32) for w in windows], dict(
        shape=list(shape),scale_px=scale,seed_keys=list(seed_keys),octaves=octaves,
        persistence=persistence,block_rows=block_rows,coefficient_bytes=int(bytes_required),
        global_cells=count,raw_mean=mean,raw_std=float(std),
        arithmetic='Global float64 sum/squared-sum; window interpolation via affine_transform. Numerical agreement, not byte identity, with legacy zoom.')
