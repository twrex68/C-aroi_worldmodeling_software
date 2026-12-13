"""Terrain-integrated hill grades, runoff and incision on packed georeferenced blocks."""
import heapq
import numpy as np
from numba import njit

MOVES=((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))


def lattice_noise(y,x,length,seed):
    """Continuous seeded field with no tiling period in the chart."""
    y=y/length;x=x/length
    row=np.floor(y).astype(np.int64);col=np.floor(x).astype(np.int64)
    r=y-row;s=x-col
    r=r*r*r*(10.+r*(-15.+6.*r));s=s*s*s*(10.+s*(-15.+6.*s))
    def at(yy,xx):
        h=(yy*1597334677+xx*3812015801+seed*1013904223)&0xffffffff
        h=((h^(h>>15))*2246822519)&0xffffffff
        h=((h^(h>>13))*3266489917)&0xffffffff
        return ((h^(h>>16))&0xffffffff)/2147483648.-1.
    return (1-r)*((1-s)*at(row,col)+s*at(row,col+1))+r*((1-s)*at(row+1,col)+s*at(row+1,col+1))


def hill_relief(y,x):
    warp_y=3.4*lattice_noise(y,x,32.,27)+.95*lattice_noise(y,x,9.5,47)
    warp_x=3.1*lattice_noise(y,x,29.,51)+1.10*lattice_noise(y,x,8.8,82)
    y=y+warp_y;x=x+warp_x
    fabric=(.80*lattice_noise(y+.18*x,x-.12*y,14.,123)+.44*lattice_noise(y,x,5.6,187)
            +.24*lattice_noise(y,x,2.1,202)+.09*lattice_noise(y,x,.68,247)
            +.032*lattice_noise(y,x,.25,292)+.009*lattice_noise(y,x,.11,321))
    return 100.*np.tanh(1.45*fabric)


@njit
def adjacent(k,r,c,dy,dx,neighbors,h,w):
    y=r+dy;x=c+dx
    a=-1 if y<0 else (1 if y>=h else 0)
    b=-1 if x<0 else (1 if x>=w else 0)
    return neighbors[k,a+1,b+1],y%h,x%w


@njit
def walk(k,r,c,a,b,neighbors,h,w):
    n,y,x=adjacent(k,r,c,a,b,neighbors,h,w)
    if n<0:return -1,y,x
    if a and b:
        j,_,_=adjacent(k,r,c,a,0,neighbors,h,w)
        i,_,_=adjacent(k,r,c,0,b,neighbors,h,w)
        if i<0 or j<0:return -1,y,x
    return n,y,x


@njit
def graded(target,lower,marine,neighbors,ns,ew):
    n,h,w=target.shape
    terrain=np.full(target.shape,np.inf)
    queue=[(0.,0)];queue.pop()
    for k in range(n):
        if marine[k]:
            for i in range(h):
                for j in range(w):
                    terrain[k,i,j]=0.
                    heapq.heappush(queue,(0.,(k*h+i)*w+j))
    while queue:
        z,linear=heapq.heappop(queue)
        k,r,c=linear//(h*w),(linear//w)%h,linear%w
        if z!=terrain[k,r,c]:continue
        for a,b in MOVES:
            j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            if j<0 or marine[j]:continue
            distance=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            # Following physically rising potential admits a wet-connected valley
            # around each hill. The receiver's gradient stays positive on its lee.
            rise=min(.39*distance,max(.00009*distance,(target[j,y,x]-z)*(-np.expm1(-distance/430.))))
            candidate=max(lower[j,y,x],z+rise)
            if candidate<terrain[j,y,x]:
                terrain[j,y,x]=candidate
                heapq.heappush(queue,(candidate,(j*h+y)*w+x))
    return terrain


@njit
def drainage(terrain,marine,neighbors,ns,ew,compute_area):
    n,h,w=terrain.shape
    order=np.argsort(terrain.ravel())
    receiver=np.zeros(terrain.shape,np.uint8)
    area=np.zeros(terrain.shape)
    for b in range(n):
        if not marine[b]:
            area[b,:,:]=ew[b]*ns
    for q in range(len(order)-1,-1,-1):
        linear=order[q]
        k,r,c=linear//(h*w),(linear//w)%h,linear%w
        if marine[k]:continue
        z=terrain[k,r,c];total=0.;steep=0.
        wgt=np.zeros(8)
        for m in range(8):
            a,b=MOVES[m];j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            if j<0:continue
            slope=(z-terrain[j,y,x])/np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            if slope<=0:continue
            if slope>steep:
                steep=slope;receiver[k,r,c]=m+1
            if compute_area:
                wgt[m]=slope**1.1;total+=wgt[m]
        if compute_area and total>0:
            for m in range(8):
                if wgt[m]>0:
                    a,b=MOVES[m];j,y,x=walk(k,r,c,a,b,neighbors,h,w)
                    area[j,y,x]+=area[k,r,c]*wgt[m]/total
    return receiver,area,order


@njit
def incise(terrain,lower,rough,marine,neighbors,ns,ew):
    direction,area,order=drainage(terrain,marine,neighbors,ns,ew,True)
    n,h,w=terrain.shape
    revised=terrain.copy();maxcut=0.
    for linear in order:
        k,r,c=linear//(h*w),(linear//w)%h,linear%w
        if marine[k]:continue
        m=direction[k,r,c]-1
        if m<0:raise ValueError('Geographic hill detached from its shore')
        a,b=MOVES[m];j,y,x=walk(k,r,c,a,b,neighbors,h,w)
        distance=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
        # MFD discharge creates gentle alluvial swales on open ground and
        # stronger dissection along converging hill tributaries.
        slope=(terrain[k,r,c]-terrain[j,y,x])/distance
        strength=(1.+6.*rough[k,r,c])*(.2+.8*np.tanh(slope/.018))
        cut=strength*np.tanh(np.log1p(area[k,r,c]/120000.)/2.7)
        revised[k,r,c]=max(lower[k,r,c],terrain[k,r,c]-cut,revised[j,y,x]+1.e-6)
        maxcut=max(maxcut,terrain[k,r,c]-revised[k,r,c])
    return revised,area,maxcut
