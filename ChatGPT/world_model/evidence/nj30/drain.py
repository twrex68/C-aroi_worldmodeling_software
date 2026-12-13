"""Route editable depressions to the immutable graded front, starting each anchor at its actual bed."""
import heapq
import numpy as np
from world_model.lp_plain_catchment import OFFSETS, raw_receivers


def repair(z, margin, receiving, dy, dx, vertical=False):
    rec=raw_receivers(z, ~receiving, dy, dx)
    stalled=(rec<0)&~receiving
    if not stalled.any():
        return z, dict(raw_sinks=0, raises=0, maximum_raise_m=0.)
    if stalled[margin].any():
        raise ValueError('An immutable panel anchor lacks a lower neighbour')
    # Every fixed side row descends west to the receiving face. The last two fixed
    # columns may also send flow into the interior. Seed the west, north and south
    # faces only, to avoid treating a stranded high-margin island as an outlet.
    side=receiving.copy()
    if vertical:
        side[:,0]=side[:,-1]=True
    else:
        side[0]=side[-1]=True
    seen=side.copy()
    fitted=z.astype(np.float64,copy=True)
    q=[(float(fitted[i,j]),int(i),int(j)) for i,j in np.argwhere(side)]
    heapq.heapify(q)
    h,w=z.shape
    while q:
        level,y,x=heapq.heappop(q)
        for v,u in OFFSETS:
            yy,xx=y+v,x+u
            if not(0<=yy<h and 0<=xx<w) or seen[yy,xx]:
                continue
            if margin[yy,xx] and fitted[yy,xx]<=level:
                # Its own lower, unchanged neighbour will reach this anchor later.
                continue
            seen[yy,xx]=True
            if not margin[yy,xx]:
                fitted[yy,xx]=max(fitted[yy,xx],level+0.000002)
            heapq.heappush(q,(fitted[yy,xx],yy,xx))
    assert seen.all() and np.array_equal(fitted[margin],z[margin])
    assert not np.any((raw_receivers(fitted,~receiving,dy,dx)<0)&~receiving)
    delta=fitted-z
    return fitted,dict(raw_sinks=int(stalled.sum()),raises=int((delta>0).sum()),maximum_raise_m=float(delta.max()))


def fixtures():
    for h,w in ((77,111),(136,161)):
        base=np.broadcast_to(.5+np.arange(w)*.002,(h,w)).copy()
        surface=base.copy()
        surface[h//2-2:h//2+3,w//2-2:w//2+3]-=.015
        fixed=np.zeros((h,w),bool)
        fixed[[0,-1]]=True
        fixed[:,[0,1,-1,-2]]=True
        wet=np.zeros_like(fixed)
        wet[:,0]=True
        fitted,report=repair(surface,fixed,wet,49.,np.full(h,49.5))
        assert report['raises']>0 and report['maximum_raise_m']<.016
        assert np.array_equal(fitted[fixed],base[fixed])
