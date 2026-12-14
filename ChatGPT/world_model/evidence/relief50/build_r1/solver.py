"""Recover tributary shoulders while preserving an existing steepest-flow graph."""
import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter, minimum_filter

from .channel_network import forest


def _ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def shoulder_target(z, area, fixed, pitch, seed):
    """Use broad valley distance, local relief deficit and variable hillslope grain."""
    def blur(a,length):
        return gaussian_filter(a,length/pitch,mode='reflect')
    rng=np.random.default_rng(seed)
    def noise(length):
        a=blur(rng.standard_normal(z.shape),length)
        return a/max(a.std(),1.e-9)
    span=2*round(500./pitch)+1
    relief=maximum_filter(z,span)-minimum_filter(z,span)
    deficit=blur(_ease((45.-relief)/34.),210.)
    mask=_ease((deficit-.04)/.86)
    def shoulder(threshold,width):
        channels=area>=threshold
        if not channels.any():
            return np.zeros_like(z)
        d=distance_transform_edt(~channels)*pitch
        return _ease(blur(d,90.)/width)
    broad=shoulder(1.,670.)
    minor=shoulder(.19,330.)
    grain=.63*noise(430.)+.46*noise(205.)+.24*noise(95.)
    shape=(.58*broad+.42*minor)*(.95+.37*np.tanh(grain))
    clearance=distance_transform_edt(~fixed)*pitch
    return 51.*mask*shape*_ease(clearance/210.)


@njit
def _limit(z, rec, inc, ids, w, passes):
    # For each chosen neighbour r and alternative j the height gains must obey
    # u[r] + (q-1)u[i] - q*u[j] <= slack, q = distance(i,r)/distance(i,j).
    # All initial gains are upper bounds. Lowering either positive term is
    # sufficient. The original graph with zero gains is always feasible.
    diag=np.sqrt(2.)
    for k in range(passes):
        changes=0
        for t in range(ids.size):
            i=ids[t if k%2==0 else ids.size-1-t]
            r=rec[i]
            if inc[r]==0. and inc[i]==0.:
                continue
            dr=diag if abs(i-r)!=1 and abs(i-r)!=w else 1.
            fall=z[i]-z[r]
            cap=inc[i]+.999*fall
            if inc[r]>cap:
                inc[r]=cap
                changes+=1
            for d in (-w-1,-w,-w+1,-1,1,w-1,w,w+1):
                j=i+d
                if j==r:continue
                dj=diag if abs(d)!=w and abs(d)!=1 else 1.
                q=dr/dj
                slack=max(0.,fall-q*(z[i]-z[j]))
                # Reserve a small slope advantage, including near-ties.
                budget=max(0.,slack-1.e-7)+q*inc[j]
                excess=inc[r]+(q-1.)*inc[i]-budget
                if excess<=0.:continue
                changes+=1
                cut=excess+1.e-8
                if q>1. and cut>inc[r]:
                    inc[i]=max(0.,inc[i]-(cut-inc[r])/(q-1.))
                    inc[r]=0.
                else:
                    inc[r]=max(0.,inc[r]-cut)
        if changes==0:return k+1
    raise ValueError('Valley slope constraints did not converge')


def restore(z, inside, seeds, editable, pitch, seed=0):
    """Return a bounded positive uplift. Never modify mapped beds or outlet stages."""
    if z.ndim!=2 or z.dtype!=np.float64 or not np.isfinite(z).all() or pitch<=0:
        raise ValueError('Expected finite float64 heights and positive spacing')
    if not inside.all() or not (seeds[[0,-1],:].all() and seeds[:,[0,-1]].all()):
        raise ValueError('Supply a complete rectangular panel with its perimeter bound')
    rec,counts,order=forest(z,inside,seeds)
    area=counts.reshape(z.shape)*(pitch**2/1.e6)
    fixed=seeds | ~editable | (area>=1.)
    goal=shoulder_target(z,area,fixed,pitch,seed)
    inc=goal.ravel().copy()
    ids=order[~seeds.ravel()[order]]
    n=_limit(z.ravel(),rec,inc,ids,z.shape[1],500)
    result=z+inc.reshape(z.shape)
    graph,totals,_=forest(result,inside,seeds)
    if not np.array_equal(rec,graph) or not np.array_equal(counts,totals):
        raise ValueError('Changed drainage graph')
    if not np.array_equal(result[fixed],z[fixed]):
        raise ValueError('Changed a fixed height')
    return result,dict(sweeps=n,changed=int((result!=z).sum()),max_m=float(inc.max()),
                       requested_mean_m=float(goal.mean()),realized_mean_m=float(inc.mean()))
