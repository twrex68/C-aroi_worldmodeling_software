"""Route a set of fixed sources to a single lower control on a D8 graph."""
import numpy as np
from numba import njit
from heapq import heappush,heappop

@njit
def _tree(cost,source,sink,left):
    # Reverse edges. A source can be reached once but never expanded through.
    w=cost.shape[1]
    d=np.full(cost.size,np.inf)
    nxt=np.full(cost.size,-1,np.int64)
    q=[(0.,np.int64(sink))]
    d[sink]=0.
    while q and left:
        value,u=heappop(q)
        if d[u]!=value:continue
        if source[u]:
            left-=1
            continue
        y,x=divmod(u,w)
        for a in (-1,0,1):
            for b in (-1,0,1):
                if not (a or b) or not (0<=a+y<cost.shape[0] and 0<=b+x<w):continue
                j=u+a*w+b
                if d[j]<=value:continue
                step=cost.flat[j] if not source[j] else 1.
                t=value+step*(1.4142135623730951 if a and b else 1.)
                if t<d[j]:
                    nxt[j]=u;d[j]=t;heappush(q,(t,j))
    return nxt

def solve(cost,starts,sink,level):
    """Fixed endpoints are explicit exceptions to the transit mask.
    Return complete paths and node levels or raise. No edits to the DEM.
    """
    if not starts or sink in starts or any(i<0 or i>=cost.size for i in [sink,*starts]):
        raise ValueError('invalid endpoint')
    if not np.isfinite(level) or any(not np.isfinite(z) or z<=level for z in starts.values()):
        raise ValueError('no head')
    if not (cost>0).all():raise ValueError('invalid cost')
    src=np.zeros(cost.size,np.bool_)
    src[list(starts)]=True
    nxt=_tree(cost,src,sink,len(starts))
    failed=[i for i in starts if nxt[i]<0]
    if failed:raise ValueError(('unreachable',failed))
    paths={};height={sink:level}
    for i in sorted(starts,key=lambda k:(starts[k],k)):
        path=[i]
        while path[-1]!=sink:
            j=int(nxt[path[-1]])
            if j<0 or len(path)>cost.size:raise ValueError('invalid successor')
            path.append(j)
        k=next(m for m,u in enumerate(path) if u in height)
        y,x=np.divmod(path[:k+1],cost.shape[1])
        d=np.r_[0.,np.cumsum(np.hypot(np.diff(y),np.diff(x)))]
        z=starts[i]+(height[path[k]]-starts[i])*d/d[-1]
        height.update(zip(path[:k],z[:-1]))
        if any(height[p]<=height[q] for p,q in zip(path,path[1:])):
            raise ValueError('non-descending join')
        paths[i]=path
    return paths,height
