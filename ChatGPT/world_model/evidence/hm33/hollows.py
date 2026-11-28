"""Open local spill saddles in closed hollows using rounded, finite-width valley cuts."""
import numpy as np
from numba import njit
from scipy import ndimage
from hills import MOVES,walk,drainage
from realism import raw_grade


@njit
def spill_cuts(source,filled,floor,codes,marine,neighbors,ns,ew):
    n,h,w=source.shape
    diff=(filled-source).ravel()
    source=source.ravel();filled=filled.ravel();floor=floor.ravel();codes=codes.ravel()
    visited=np.zeros(len(source),np.bool_);queue=np.empty(len(source),np.int32)
    marking=np.zeros(len(source),np.float32);number=0
    for start in range(len(source)):
        if visited[start] or diff[start]<=.24 or marine[start//(h*w)]:continue
        front=0;back=1;queue[0]=start;visited[start]=True
        deep=start
        while front<back:
            p=queue[front];front+=1
            if diff[p]>diff[deep]:deep=p
            k,r,c=p//(h*w),(p//w)%h,p%w
            for a,b in MOVES:
                j,y,x=walk(k,r,c,a,b,neighbors,h,w);v=(j*h+y)*w+x
                if j<0 or marine[j] or visited[v] or diff[v]<=.24:continue
                queue[back]=v;back+=1;visited[v]=True
        if diff[deep]<1. or back<8:continue
        number+=1
        # Take the residual grade past the spill saddle until an existing lower
        # receiver is reached. Only rock above that bed levels the local escape.
        p=deep;bed=source[p]+.12*diff[p];walked=0
        while filled[p]>bed and codes[p]>0:
            marking[p]=max(marking[p],source[p]-max(bed,floor[p]))
            k,r,c=p//(h*w),(p//w)%h,p%w
            a,b=MOVES[codes[p]-1];j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            bed-=.00003*np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            p=(j*h+y)*w+x;walked+=1
            if walked>len(source):raise ValueError('Spill route cycled')
    return marking.reshape((n,h,w)),number


def rounded(source,filled,lower,marine,neighbors,coords,ns,ew):
    code,_,_=drainage(filled,marine,neighbors,ns,ew,False)
    marks,n=spill_cuts(source,filled,lower,code,marine,neighbors,ns,ew)
    lo=coords.min(axis=0)
    h,w=source.shape[1:];shape=(coords.max(axis=0)-lo+1)*[h,w]
    native=coords-lo;mark=np.zeros(shape,np.float32)
    for i,(y,x) in enumerate(native):
        mark[y*h:(y+1)*h,x*w:(x+1)*w]=marks[i]
    deep=float(mark.max());correction=np.zeros(shape,np.float32)
    # Nested distances give rounded sides and changing incision along a saddle.
    edges=np.array([0.,.5,1.4,3.,5.5,9.,14.,21.,32.,48.,72.,103.,145.,201.])
    for a,b in zip(edges,edges[1:]):
        active=mark>(a+b)*.5
        if not active.any():break
        width=min(1150.,150.+16.*(a+b)*.5)
        dist=ndimage.distance_transform_edt(~active,sampling=(ns,ew.mean()))
        correction+=(b-a)*np.exp(-np.square(dist/width))
    # A roughly 75 m rounding prevents any pixel-scale centreline texture.
    correction=ndimage.gaussian_filter(correction,1.40)
    result=source.copy()
    for i,(y,x) in enumerate(native):
        sl=np.s_[y*h:(y+1)*h,x*w:(x+1)*w]
        result[i]=np.maximum(lower[i],result[i]-correction[sl])
    result[marine]=0.
    out=raw_grade(result,lower,marine,neighbors,ns,ew)
    return result,out,dict(hollows=int(n),deepest_local_saddle_m=deep,coherent_cut_max_m=float(correction.max()))
