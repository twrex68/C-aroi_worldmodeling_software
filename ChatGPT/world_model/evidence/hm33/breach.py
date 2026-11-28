"""Find low spill saddles, lower connected valley floors and grade their sides before runoff."""
import heapq
import numpy as np
from numba import njit
from hills import MOVES,walk


@njit
def valley_target(target,lower,marine,neighbors,ns,ew):
    n,h,w=target.shape
    potential=target.ravel()
    floor=lower.ravel()
    count=n*h*w
    cost=np.full(count,np.inf)
    parent=np.full(count,-1,np.int32)
    order=np.empty(count,np.int32)
    q=[(0.,0)];q.pop()
    for k in range(n):
        if marine[k]:
            for i in range(h*w):
                p=k*h*w+i
                cost[p]=0.
                heapq.heappush(q,(0.,p))
    size=0
    while q:
        length,p=heapq.heappop(q)
        if length!=cost[p]:continue
        order[size]=p;size+=1
        k,r,c=p//(h*w),(p//w)%h,p%w
        for a,b in MOVES:
            j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            if j<0 or marine[j]:continue
            v=(j*h+y)*w+x
            step=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            # Going inland against the expected grade pays for each adverse
            # vertical metre. This favours natural low saddles without forcing
            # a straight line across a divide.
            loss=max(0.,potential[p]-potential[v]) if not marine[k] else 0.
            candidate=length+.007*step+loss
            if candidate<cost[v]:
                cost[v]=candidate
                parent[v]=p
                heapq.heappush(q,(candidate,v))
    if size!=count:raise ValueError('Disconnected hill-country flow chart')
    bed=potential.copy()
    for i in range(size-1,-1,-1):
        p=order[i];v=parent[p]
        if v<0:
            bed[p]=0.
            continue
        # Permit a valley breach down to the registered regional envelope.
        # The subsequent raw downhill solve handles any binding lower limit.
        bed[v]=min(bed[v],max(floor[v],bed[p]-.02))
    deep=0.;nt=0
    for p in range(count):
        if not marine[p//(h*w)] and bed[p]<potential[p]-.06:
            heapq.heappush(q,(bed[p],p));nt+=1
            deep=max(deep,potential[p]-bed[p])
    while q:
        z,p=heapq.heappop(q)
        if z!=bed[p]:continue
        k,r,c=p//(h*w),(p//w)%h,p%w
        for a,b in MOVES:
            j,y,x=walk(k,r,c,a,b,neighbors,h,w)
            if j<0 or marine[j]:continue
            v=(j*h+y)*w+x
            step=np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            # Spread cuts into a coherent valley side. Hills already lower
            # than this cap preserve the original detailed hillside.
            cap=max(floor[v],z+.052*step)
            if cap<bed[v]:
                bed[v]=cap
                heapq.heappush(q,(cap,v))
    return bed.reshape(target.shape),nt,deep
