"""Continuous same-lake bilinear reconstruction from accepted native centres.

Missing neighbours are excluded and remaining weights normalized; no lake
identity or water level is mixed. Accepted native centres are retained exactly.
Subcell volume differs from piecewise-constant quadrature and must be measured.
"""
import numpy as np


def lake_depth(record,keys,depth,native_y,native_x):
    y,x=np.broadcast_arrays(np.asarray(native_y,float),np.asarray(native_x,float));shape=y.shape
    y=y.ravel()-record['origin_native_yx'][0];x=x.ravel()-record['origin_native_yx'][1]
    iy=np.floor(y).astype(np.int64);ix=np.floor(x).astype(np.int64);fy=y-iy;fx=x-ix
    num=np.zeros(len(y));den=np.zeros(len(y));h,w=record['shape']
    for dy,dx in [(0,0),(1,0),(0,1),(1,1)]:
        yy=iy+dy;xx=ix+dx;weight=(fy if dy else 1-fy)*(fx if dx else 1-fx)
        q=np.flatnonzero((yy>=0)&(yy<h)&(xx>=0)&(xx<w)&(weight>0));k=yy[q]*w+xx[q];i=np.searchsorted(keys,k);hit=i<len(keys);hit[hit]&=keys[i[hit]]==k[hit]
        q=q[hit];i=i[hit];num[q]+=weight[q]*depth[i];den[q]+=weight[q]
    return np.divide(num,den,out=np.full(len(y),np.nan),where=den>0).reshape(shape)
