"""Fit graded tributary floors to curves traced from the parent graph."""
import numpy as np
from numba import njit
from scipy.ndimage import map_coordinates,gaussian_filter

@njit
def collect(order,to,area,head):
    for i in order:
        j=to[i]
        area[j]+=area[i]
        if head[j]==-1 or area[head[j]]<area[i]:head[j]=i

@njit
def banks(bed,W,dx,dy,ids,rr,cc,flow,floor,to):
    H=bed.size//W
    for k in ids:
        j=to[k]
        scale=min(1.,(flow[k]/1500.)**.42)
        width=6+int(5*scale)
        # A continuous segment runs from each station to its confluence.
        y,x=rr[k],cc[k]
        u=(cc[j]-x)*dx
        v=(rr[j]-y)*dy
        d=max(.001,u*u+v*v)
        for row in range(max(0,int(y)-width),min(H,int(y)+width+1)):
            for col in range(max(0,int(x)-width),min(W,int(x)+width+1)):
                a=(col-x)*dx
                b=(row-y)*dy
                t=max(0.,min(1.,(u*a+v*b)/d))
                r=np.hypot(a-t*u,b-t*v)
                level=floor[k]+t*(floor[j]-floor[k])
                ramp=(.48-.15*scale)*r+.00098*r*r
                i=row*W+col
                bed[i]=min(bed[i],level+ramp)

def trace(base,body,domain,code,shifts,a,b,dx,dy,free,margin):
    H,W=base.shape
    order=np.flatnonzero(domain)
    order=order[np.argsort(-base.ravel()[order])]
    to=np.arange(base.size,dtype=np.int32)
    to[order]+=shifts[code.ravel()[order]].astype(np.int32)
    area=np.ones(base.size)
    head=np.full(base.size,-1,np.int32)
    collect(order,to,area,head)
    ids=order[area[order]>135]
    branch=head[ids]
    branch=np.where(branch<0,ids,branch)
    # Invert the deformation for the source channel stations, then round
    # turns along the largest incoming tributary. The other arms share
    # the same downstream station, avoiding a separate gap at the join.
    r,c=np.divmod(np.arange(base.size),W)
    rr,cc=r.astype(float),c.astype(float)
    y,x=rr[ids],cc[ids]
    for _ in range(5):
        p=[rr[ids],cc[ids]]
        rr[ids]=y-map_coordinates(b,p,order=1)
        cc[ids]=x-map_coordinates(a,p,order=1)
    dst=to[ids]
    for _ in range(52):
        for z in (rr,cc):
            z[ids]=.3*z[ids]+.35*(z[branch]+z[dst])
    # Gentle variation along the channel, longest wavelength on trunks.
    flow=np.minimum(1.,area[ids]/900)
    taper=free.ravel()[ids]
    depth=18+34*np.sqrt(flow)
    floor=base.ravel().copy()
    floor[ids]-=depth*taper
    new=body.copy()
    banks(new.ravel(),W,dx,dy,ids,rr,cc,area,floor,to)
    cut=np.minimum(body-new,195.)
    cut=gaussian_filter(cut,1.)
    adjusted=body-free*cut
    return adjusted,len(ids)
