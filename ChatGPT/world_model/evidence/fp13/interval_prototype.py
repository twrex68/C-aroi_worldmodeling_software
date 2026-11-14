"""Analytic witness-forest proof only. Not installed in the production route.

For each edge child -> parent, require a representable strict decrease.
Propagate upper ceilings toward roots and lower floors toward leaves. Then
root-first selection within these intervals always has room for that edge.
The resulting choice is a local greedy projection, not an optimal fit or a
terrain recipe. No minimum physical slope, morphology or novelty is implied.
"""
import numpy as np
from numba import njit


@njit(cache=False)
def close_intervals(lower, upper, receiver, upstream_order):
    lo=lower.copy();hi=upper.copy()
    for node in upstream_order:
        parent=receiver[node]
        if parent>=0:
            ceiling=np.nextafter(hi[node],np.float32(-np.inf))
            if ceiling<hi[parent]:hi[parent]=ceiling
    for k in range(len(upstream_order)-1,-1,-1):
        node=upstream_order[k];parent=receiver[node]
        if parent>=0:
            floor=np.nextafter(lo[parent],np.float32(np.inf))
            if floor>lo[node]:lo[node]=floor
    return lo,hi


@njit(cache=False)
def select_analytic(desired,lo,hi,receiver,upstream_order):
    """Call on manufactured fixtures only in this evidence pass."""
    z=desired.copy()
    for k in range(len(upstream_order)-1,-1,-1):
        node=upstream_order[k];parent=receiver[node];floor=lo[node]
        if parent>=0:floor=max(floor,np.nextafter(z[parent],np.float32(np.inf)))
        if floor>hi[node]:raise ValueError('Infeasible interval')
        z[node]=min(max(z[node],floor),hi[node])
    return z


def validate_forest(base,fixed,ports,receiver,order):
    b=base.ravel();r=receiver.ravel();o=ports.ravel()
    assert b.dtype==np.float32 and np.isfinite(b).all()
    assert fixed.shape==ports.shape==base.shape and fixed.dtype==ports.dtype==bool
    assert len(order)==len(r)==len(b) and np.array_equal(np.sort(order),np.arange(len(r)))
    assert np.all(r>=-1) and np.all(r<len(r)) and np.array_equal(r<0,o)
    ids=np.flatnonzero(r>=0);assert np.all(b[ids]>b[r[ids]]) and np.all(fixed[ports])
    y,x=np.divmod(ids,base.shape[1]);py,px=np.divmod(r[ids],base.shape[1])
    assert np.all(np.maximum(abs(y-py),abs(x-px))==1)
    position=np.empty(len(r),np.int32);position[order]=np.arange(len(r))
    assert np.all(position[ids]<position[r[ids]])


def prepare_intervals(base,fixed,ports,receiver,order,down_m,up_m):
    validate_forest(base,fixed,ports,receiver,order)
    assert np.isfinite([down_m,up_m]).all() and min(down_m,up_m)>=0
    b=base.ravel();locked=fixed.ravel()
    # Round INTO the declared real-valued bounds, not beyond the allowed cut.
    raw_lo=b.astype(float)-down_m;raw_hi=b.astype(float)+up_m
    lower=raw_lo.astype(np.float32);upper=raw_hi.astype(np.float32)
    lower=np.where(lower.astype(float)<raw_lo,np.nextafter(lower,np.float32(np.inf)),lower)
    upper=np.where(upper.astype(float)>raw_hi,np.nextafter(upper,np.float32(-np.inf)),upper)
    lower[locked]=b[locked];upper[locked]=b[locked]
    lo,hi=close_intervals(lower,upper,receiver.ravel(),order)
    assert np.all(lo<=b) and np.all(b<=hi) and np.all(lo<=hi)
    assert np.array_equal(lo[locked],b[locked]) and np.array_equal(hi[locked],b[locked])
    assert np.all(lo.astype(float)>=raw_lo) and np.all(hi.astype(float)<=raw_hi)
    return lo,hi
