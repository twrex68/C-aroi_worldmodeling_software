"""Route on a packed geographic grid whose actual fjord shore cuts one native square."""
import heapq
import numpy as np
from numba import njit
from hills import MOVES,adjacent

@njit
def reach(k,r,c,a,b,nb,h,w,valid):
    j,y,x=adjacent(k,r,c,a,b,nb,h,w)
    if j<0 or not valid[j,y,x]:return -1,y,x
    if a and b:
        J,Y,X=adjacent(k,r,c,a,0,nb,h,w)
        if J<0 or not valid[J,Y,X]:return -1,y,x
        J,Y,X=adjacent(k,r,c,0,b,nb,h,w)
        if J<0 or not valid[J,Y,X]:return -1,y,x
    return j,y,x

@njit
def fill(target,valid,wet,nb,ns,ew):
    n,h,w=target.shape;out=np.full_like(target,np.inf);q=[(0.,0)];q.pop()
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if wet[k,r,c]:
                    out[k,r,c]=0.;heapq.heappush(q,(0.,(k*h+r)*w+c))
    while q:
        z,p=heapq.heappop(q);k=p//(h*w);r=(p//w)%h;c=p%w
        if z!=out[k,r,c]:continue
        for a,b in MOVES:
            j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
            if j<0 or wet[j,y,x]:continue
            proposal=max(target[j,y,x],z+.00002*np.hypot(a*ns,b*(ew[k]+ew[j])*.5))
            if proposal<out[j,y,x]:
                out[j,y,x]=proposal;heapq.heappush(q,(proposal,(j*h+y)*w+x))
    return out

@njit
def direction(z,valid,wet,nb,ns,ew):
    n,h,w=z.shape;code=np.zeros(z.shape,np.uint8)
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if not valid[k,r,c] or wet[k,r,c]:continue
                best=0.
                for m,(a,b) in enumerate(MOVES):
                    j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
                    if j<0:continue
                    slope=(z[k,r,c]-z[j,y,x])/np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
                    if slope>best:code[k,r,c]=m+1;best=slope
    return code
