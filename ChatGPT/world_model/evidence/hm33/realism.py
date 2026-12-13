"""Drain small LP hill basins on irregular geographic supports and retain smooth hillsides."""
import heapq

import numpy as np
from numba import njit
from scipy import ndimage
from scipy.spatial import Delaunay

from hills import MOVES,walk


def gradnoise(y,x,size,angle,seed,aspect=1.):
    c,s=np.cos(angle),np.sin(angle)
    a=(c*y+s*x)/(size*aspect)+seed*.618
    b=(-s*y+c*x)/size-seed*.927
    r=np.floor(a).astype('int64');k=np.floor(b).astype('int64')
    ay=a-r;ax=b-k
    wy=ay**3*(ay*(ay*6-15)+10);wx=ax**3*(ax*(ax*6-15)+10)
    v=np.zeros_like(a)
    for i in (0,1):
        for j in (0,1):
            h=((r+i)*1597334677+(k+j)*3812015801+seed*1013904223)&0xffffffff
            h=((h^(h>>16))*2246822519)&0xffffffff
            h=((h^(h>>13))*3266489917)&0xffffffff
            theta=(h^(h>>16))*(2.*np.pi/4294967296.)
            v+=(wy if i else 1-wy)*(wx if j else 1-wx)*(np.cos(theta)*(ay-i)+np.sin(theta)*(ax-j))
    return v


def rock(y,x):
    # Independent, rotated gradients at each wavelength remove the common
    # straight extrema of lattice-value fields. Warp direction varies by place.
    a=y+4.0*gradnoise(y,x,13.,.86,132)+.59*gradnoise(y,x,3.2,-.31,231)
    b=x+4.8*gradnoise(y,x,16.,-.52,317)+.72*gradnoise(y,x,3.8,.96,431)
    large=gradnoise(a,b,9.7,.32,713,1.27)
    mid=gradnoise(a,b,3.45,-.87,891,1.45)
    structure=gradnoise(a+1.6*mid,b-1.3*large,1.42,.64,384,1.47)
    fine=(.096*gradnoise(a,b,.66,-.91,993,1.36)+.043*gradnoise(a,b,.31,.27,244,1.45)
          +.018*gradnoise(a,b,.145,1.17,402))
    return 94.*np.tanh(1.78*(.87*large+.58*mid+.29*structure+fine))


@njit
def raw_grade(target,lower,marine,neighbors,ns,ew):
    n,h,w=target.shape
    out=np.full_like(target,np.inf);q=[(0.,0)];q.pop()
    for k in range(n):
        if marine[k]:
            for r in range(h):
                for c in range(w):
                    out[k,r,c]=0.;heapq.heappush(q,(0.,(k*h+r)*w+c))
    while q:
        z,p=heapq.heappop(q)
        k,r,c=p//(h*w),(p//w)%h,p%w
        if z!=out[k,r,c]:continue
        for a,b in MOVES:
            j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            if j<0 or marine[j]:continue
            step=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            t=max(lower[j,y,x],target[j,y,x],z+.00002*step)
            if t<out[j,y,x]:
                out[j,y,x]=t;heapq.heappush(q,(t,(j*h+y)*w+x))
    return out


@njit
def ordered_grades(value,minimum,marine,indptr,indices,xy):
    n=len(value);cost=np.full(n,np.inf);parents=np.full(n,-1,np.int32);order=np.empty(n,np.int32)
    q=[(0.,0)];q.pop()
    for i in range(n):
        if marine[i]:
            cost[i]=0;heapq.heappush(q,(0.,i))
    ct=0
    while q:
        length,i=heapq.heappop(q)
        if length!=cost[i]:continue
        order[ct]=i;ct+=1
        for k in range(indptr[i],indptr[i+1]):
            j=indices[k]
            if marine[j]:continue
            dist=np.hypot(xy[i,0]-xy[j,0],xy[i,1]-xy[j,1])
            # Terrain loss in the upstream direction measures the obstacle.
            c=length+.005*dist+max(0.,value[i]-value[j])
            if c<cost[j]:
                cost[j]=c;parents[j]=i;heapq.heappush(q,(c,np.int64(j)))
    if ct!=n:raise ValueError('Disconnected irregular land supports')
    bed=value.copy();fill=value.copy();area=np.ones(n)
    for a in range(n-1,-1,-1):
        i=order[a];j=parents[i]
        if j>=0:
            d=np.hypot(xy[i,0]-xy[j,0],xy[i,1]-xy[j,1])
            bed[j]=min(bed[j],max(minimum[j],bed[i]-.00008*d))
            area[j]+=area[i]
    for a in range(n):
        i=order[a];j=parents[i]
        if j<0:
            bed[i]=0.;fill[i]=0.
        else:
            d=np.hypot(xy[i,0]-xy[j,0],xy[i,1]-xy[j,1])
            fill[i]=max(value[i],fill[j]+.00008*d)
            bed[i]=max(bed[i],bed[j]+.00008*d)
    # Most points outside a closed hollow retain their own original elevation.
    return .66*bed+.34*fill,parents,area


def coarse_field(potential,lower,marine,neighbors,coords,ns,ew):
    n,h,w=potential.shape
    lo=coords.min(axis=0);shape=(coords.max(axis=0)-lo+1)*[h,w]
    native=np.full(coords.max(axis=0)-lo+1,-1,np.int32)
    native[tuple((coords-lo).T)]=np.arange(n)
    # A jittered 500 m support in an approximately physical frame.
    step=10;rs,cs=np.indices((int((shape[0]+step-1)//step),int((shape[1]+step-1)//step)))
    rng=np.random.default_rng(73565133)
    y=(rs+.5+rng.uniform(-.39,.39,rs.shape))*step
    x=(cs+.5+rng.uniform(-.39,.39,cs.shape))*step
    iy=np.minimum(shape[0]-1,np.maximum(0,y.astype(int)));ix=np.minimum(shape[1]-1,np.maximum(0,x.astype(int)))
    own=native[iy//h,ix//w];inside=own>=0
    y=y[inside];x=x[inside];iy=iy[inside];ix=ix[inside];own=own[inside]
    pe=potential[own,iy%h,ix%w].copy();mn=lower[own,iy%h,ix%w].copy()
    m=marine[own];pe[m]=0.;mn[m]=0.
    xy=np.stack((y*ns,x*ew.mean()),axis=1)
    vertices=Delaunay(xy).simplices
    edges=np.concatenate((vertices[:,[0,1]],vertices[:,[1,2]],vertices[:,[2,0]]))
    edges=np.unique(np.sort(edges,axis=1),axis=0)
    a,b=edges.T
    ok=(np.hypot(y[a]-y[b],x[a]-x[b])<step*2.75)
    for fraction in (.15,.35,.50,.65,.85):
        yy=np.clip(((1-fraction)*y[a]+fraction*y[b]).astype(int),0,shape[0]-1)
        xx=np.clip(((1-fraction)*x[a]+fraction*x[b]).astype(int),0,shape[1]-1)
        ok &= native[yy//h,xx//w]>=0
    from scipy.sparse import csr_matrix
    a=a[ok];b=b[ok]
    graph=csr_matrix((np.ones(2*len(a),np.int8),(np.r_[a,b],np.r_[b,a])),shape=(len(pe),len(pe)))
    z,parent,area=ordered_grades(pe,mn,m,graph.indptr,graph.indices,xy)
    # Represent only the geomorphic correction as a smooth off-grid field.
    # Original fine rock continues through every former support triangle.
    pitch=5
    size=tuple(np.ceil(shape/pitch).astype(int)+2)
    weights=np.zeros(size);changes=np.zeros(size);cut=np.zeros(size)
    coarse_y=y/pitch;coarse_x=x/pitch
    row=np.floor(coarse_y).astype(int);col=np.floor(coarse_x).astype(int)
    ry=coarse_y-row;rx=coarse_x-col
    channel=2.4*np.log1p(area*.245/4.).clip(max=4.8)
    for u in (0,1):
        for v in (0,1):
            wgt=(ry if u else 1.-ry)*(rx if v else 1.-rx)
            ixu=(row+u,col+v)
            np.add.at(weights,ixu,wgt)
            np.add.at(changes,ixu,wgt*(z-pe))
            np.add.at(cut,ixu,wgt*channel)
    weights=ndimage.gaussian_filter(weights,2.15)
    adjustment=(ndimage.gaussian_filter(changes,2.15)-ndimage.gaussian_filter(cut,2.15))/np.maximum(weights,1.e-12)
    adjustment=ndimage.spline_filter(adjustment,order=3)
    revised=np.empty_like(potential)
    for a in range(0,n,64):
        ix=np.arange(a,min(n,a+64));rel=coords[ix]-lo
        yy=rel[:,0,None,None]*h+np.arange(h)[None,:,None]+.5
        xx=rel[:,1,None,None]*w+np.arange(w)[None,None,:]+.5
        yy,xx=np.broadcast_arrays(yy,xx)
        off=ndimage.map_coordinates(adjustment,np.stack((yy/pitch,xx/pitch)),order=3,prefilter=False,mode='nearest')
        revised[ix]=np.maximum(lower[ix],potential[ix]+off)
    revised[marine]=0.
    return revised,dict(irregular_supports=len(pe),coarse_support_pitch_m=float(step*np.sqrt(ns*ew.mean())),
                        largest_modeled_drainage_km2=float(np.max(area)*ns*ew.mean()*step**2/1.e6))
