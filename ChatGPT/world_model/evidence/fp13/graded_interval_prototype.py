"""Metric-drop extension of the analytic interval proof; not a terrain recipe."""
import numpy as np
from numba import njit
from interval_prototype import validate_forest


@njit(cache=False)
def up(value,drop):
    exact=float(value)+drop;rounded=np.float32(exact)
    if float(rounded)<exact:rounded=np.nextafter(rounded,np.float32(np.inf))
    if rounded<=value:rounded=np.nextafter(value,np.float32(np.inf))
    return rounded


@njit(cache=False)
def down(value,drop):
    exact=float(value)-drop;rounded=np.float32(exact)
    if float(rounded)>exact:rounded=np.nextafter(rounded,np.float32(-np.inf))
    if rounded>=value:rounded=np.nextafter(value,np.float32(-np.inf))
    return rounded


@njit(cache=False)
def close_intervals(lower,upper,receiver,order,drops):
    lo=lower.copy();hi=upper.copy()
    for node in order:
        parent=receiver[node]
        if parent>=0:hi[parent]=min(hi[parent],down(hi[node],drops[node]))
    for k in range(len(order)-1,-1,-1):
        node=order[k];parent=receiver[node]
        if parent>=0:lo[node]=max(lo[node],up(lo[parent],drops[node]))
    return lo,hi


@njit(cache=False)
def select_analytic(desired,lo,hi,receiver,order,drops):
    z=desired.copy()
    for k in range(len(order)-1,-1,-1):
        node=order[k];parent=receiver[node];floor=lo[node]
        if parent>=0:floor=max(floor,up(z[parent],drops[node]))
        if floor>hi[node]:raise ValueError('Infeasible interval')
        z[node]=min(max(z[node],floor),hi[node])
    return z


def prepare_intervals(base,fixed,ports,receiver,order,down_m,up_m,drops):
    validate_forest(base,fixed,ports,receiver,order)
    b=base.ravel();r=receiver.ravel();locked=fixed.ravel();edge=r>=0
    assert drops.shape==b.shape and np.isfinite(drops).all() and np.all(drops[edge]>0)
    assert np.all(b[edge].astype(float)-b[r[edge]]>=drops[edge])
    assert np.isfinite([down_m,up_m]).all() and min(down_m,up_m)>=0
    rawlo=b.astype(float)-down_m;rawhi=b.astype(float)+up_m
    lo=rawlo.astype(np.float32);hi=rawhi.astype(np.float32)
    lo=np.where(lo.astype(float)<rawlo,np.nextafter(lo,np.float32(np.inf)),lo)
    hi=np.where(hi.astype(float)>rawhi,np.nextafter(hi,np.float32(-np.inf)),hi)
    lo[locked]=b[locked];hi[locked]=b[locked]
    lo,hi=close_intervals(lo,hi,r,order,drops)
    assert np.all(lo<=b) and np.all(b<=hi) and np.all(lo<=hi)
    assert np.array_equal(lo[locked],b[locked]) and np.array_equal(hi[locked],b[locked])
    assert np.all(lo.astype(float)>=rawlo) and np.all(hi.astype(float)<=rawhi)
    return lo,hi
