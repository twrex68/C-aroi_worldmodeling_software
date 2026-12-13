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
                ramp=(.41-.15*scale)*r+.00112*r*r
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
    ids=order[area[order]>205]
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
    for _ in range(8):
        for z in (rr,cc):
            z[ids]=.3*z[ids]+.35*(z[branch]+z[dst])
    # Follow the dominant arm roughly 430 m each way. Allow more lateral
    # movement on nearly straight reaches, conserving already curved ones.
    up=ids.copy()
    down=ids.copy()
    for _ in range(9):
        up=np.where(head[up]<0,up,head[up])
        down=to[down]
    tx=(cc[down]-cc[up])*dx
    ty=(rr[down]-rr[up])*dy
    length=np.maximum(1.,np.hypot(tx,ty))
    side=((cc[ids]-cc[up])*dx*ty-(rr[ids]-rr[up])*dy*tx)/length
    rng=np.random.default_rng(106813)
    def bias(step):
        g=rng.normal(size=(int(H*dy/step)+4,int(W*dx/step)+4))
        return map_coordinates(g,[1+rr[ids]*dy/step,1+cc[ids]*dx/step],order=3)
    # Irregularly spaced changes in resistance can deflect the low point
    # toward either bank. Smooth the transition into each confluence.
    force=bias(405)*.96+.43*bias(265)+.22*bias(980)
    force=112*np.tanh(force)*np.exp(-(side/95)**2)*np.clip(length/700,0,1)
    force*=free.ravel()[ids]
    rr[ids]-=force*tx/length/dy
    cc[ids]+=force*ty/length/dx
    for _ in range(4):
        for z in (rr,cc):
            z[ids]=.5*z[ids]+.25*(z[branch]+z[dst])
    # Look along a reach, allowing curved sections to retain their shape.
    # Where the stem is still straight, accentuate existing departures
    # from the chord and favour a bank with less material to excavate.
    along_x=cc[down]-cc[up]
    along_y=rr[down]-rr[up]
    l=np.maximum(1.,np.hypot(along_x*dx,along_y*dy))
    nx=along_y*dy/l
    ny=-along_x*dx/l
    side=(cc[ids]-cc[up])*dx*nx+(rr[ids]-rr[up])*dy*ny
    def flank(sign):
        return map_coordinates(body,[rr[ids]+sign*ny*135/dy,cc[ids]+sign*nx*135/dx],order=1)
    bias_to_low=np.tanh((flank(-1)-flank(1))/56)
    delta=(1.02*side+31*bias_to_low)*np.exp(-(side/105)**2)*np.clip(l/750,0,1)
    delta*=free.ravel()[ids]
    cc[ids]+=nx*delta/dx
    rr[ids]+=ny*delta/dy
    for _ in range(3):
        for z in (rr,cc):
            z[ids]=.52*z[ids]+.24*(z[branch]+z[dst])
    # Spread large changes of bearing over a short arc. Use the same
    # downstream point at a junction for all incoming branches.
    for _ in range(2):
        prev=ids.copy()
        nxt=ids.copy()
        for j in range(4):
            prev=np.where(head[prev]<0,prev,head[prev])
            nxt=to[nxt]
        u=(rr[ids]-rr[prev])*dy
        v=(cc[ids]-cc[prev])*dx
        m=(rr[nxt]-rr[ids])*dy
        n=(cc[nxt]-cc[ids])*dx
        cosine=(u*m+v*n)/np.maximum(1.,np.hypot(u,v)*np.hypot(m,n))
        strength=.26*np.clip((.68-cosine)/.55,0,1)
        for z in (rr,cc):
            z[ids]+=strength*(.5*(z[prev]+z[nxt])-z[ids])
    flow=np.minimum(1.,area[ids]/900)
    taper=free.ravel()[ids]
    depth=9+22*np.sqrt(flow)
    floor=base.ravel().copy()
    floor[ids]-=depth*taper
    new=body.copy()
    banks(new.ravel(),W,dx,dy,ids,rr,cc,area,floor,to)
    cut=np.minimum(body-new,195.)
    cut=gaussian_filter(cut,1.04)
    adjusted=body-free*cut
    return adjusted,len(ids)





