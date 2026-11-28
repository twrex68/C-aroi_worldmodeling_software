"""Grade new raised terrain to multiple exact inherited dry-ground faces."""

import heapq

from numba import njit
import numpy as np

from world_model.evidence.ht35.routing import direction, reach


MOVES=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])


@njit
def carry_exact_receivers(target,valid,fixed,nb,ns,ew):
    n,h,w=target.shape
    out=np.full_like(target,np.inf)
    q=[(0.,0)]; q.pop()
    for k in range(n):
        for r in range(h):
            for c in range(w):
                if fixed[k,r,c]:
                    height=target[k,r,c]; out[k,r,c]=height
                    heapq.heappush(q,(height,(k*h+r)*w+c))
    while q:
        z,point=heapq.heappop(q);k=point//(h*w);r=point//w%h;c=point%w
        if z!=out[k,r,c]:continue
        for a,b in MOVES:
            j,y,x=reach(k,r,c,a,b,nb,h,w,valid)
            if j<0 or fixed[j,y,x]:continue
            step=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            grade=max(target[j,y,x],z+.00002*step)
            if grade<out[j,y,x]:
                out[j,y,x]=grade
                heapq.heappush(q,(grade,(j*h+y)*w+x))
    return out


def grade_from_dry_faces(target,valid,fixed,neighbors,ns,ew):
    assert np.any(fixed) and np.isfinite(target[valid]).all() and np.all(valid[fixed])
    terrain=carry_exact_receivers(target,valid,fixed,neighbors,ns,ew)
    terrain[~valid]=np.nan
    np.testing.assert_array_equal(terrain[fixed],target[fixed])
    assert np.isfinite(terrain[valid]).all()
    receivers=direction(terrain,valid,fixed,neighbors,ns,ew)
    assert np.all(receivers[valid&~fixed]>0) and not receivers[fixed].any()
    return terrain,receivers
