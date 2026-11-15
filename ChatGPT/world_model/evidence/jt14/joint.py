"""Experimental shared-forest reduction with retained generated incision."""
import numpy as np
from numba import njit
import cearoi_erosion_v4 as erosion
from world_model import drainage_contracts as dc

@njit(cache=True)
def flood(base,cut,lower,upper,ports,vectors,h,w,grade):
    n=base.size;levels=np.full(n,np.inf,np.float32);receiver=np.full(n,-1,np.int32);drops=np.zeros(n)
    order=np.empty(n,np.int64);settled=np.zeros(n,np.uint8);hz=np.empty(9*n);hi=np.empty(9*n,np.int32);size=count=0
    for i in range(n):
        if ports[i]:
            levels[i]=lower[i];size=erosion._heap_push(hz,hi,size,float(levels[i]),i)
    while size:
        level,parent,size=erosion._heap_pop(hz,hi,size)
        if settled[parent]:continue
        settled[parent]=1;order[count]=parent;count+=1;py,px=parent//w,parent%w
        for direction in range(8):
            dy,dx=erosion.D8_DY[direction],erosion.D8_DX[direction];y,x=py+dy,px+dx
            if not(0<=y<h and 0<=x<w):continue
            child=y*w+x
            if settled[child] or ports[child]:continue
            length=erosion._step_len_m(vectors[0],vectors[1],vectors[2],vectors[3],child,-dy,-dx);target=grade*length
            fall=float(base[child])-float(base[parent]);initial=min(target,.5*fall) if fall>0 else target
            delta=cut[child]-cut[parent];drop=max(initial-delta,min(target,delta))
            value=max(lower[child],dc._inward_up(np.float32(level),drop))
            if value<=upper[child] and value<levels[child]:
                levels[child]=value;receiver[child]=parent;drops[child]=drop;size=erosion._heap_push(hz,hi,size,float(value),child)
    return levels,receiver,order[:count][::-1].copy(),drops

def propose(base,cut,lower,upper,ports,geometry,initial_reference,final_reference,grade):
    assert base.dtype==np.float32 and base.size<=262144 and np.all(cut>=0)
    assert np.all(lower<=upper)
    vectors=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    floor,r,order,drop=flood(base.ravel(),cut.ravel(),lower.ravel(),upper.ravel(),ports.ravel(),vectors,*base.shape,grade)
    report=dict(complete_cells=len(order),total_cells=base.size,shared_forest=True,retained_incision=True)
    if len(order)!=base.size:return None,(floor,r,drop),report
    lo,hi=dc._close_witness_intervals(lower.ravel(),upper.ravel(),r,order,drop)
    assert np.all(lo<=hi)
    preference=.5*(initial_reference.astype(float).ravel()-cut.ravel()+final_reference.ravel())
    continuous,pooled=dc._least_squares_forest(preference,lo,hi,r,order,drop)
    final=dc._select_witness(np.clip(continuous,lo,hi).astype(np.float32),lo,hi,r,order,drop)
    exact_initial=final.astype(float)+cut.ravel();initial=exact_initial.astype(np.float32)
    report.update(initial_exactly_representable=bool(np.array_equal(initial.astype(float),exact_initial)),pooled_blocks=int(pooled),
        internal_objective='unweighted sum of squared errors to the two unchanged original references')
    return dict(initial=initial.reshape(base.shape),final=final.reshape(base.shape),lower=lo.reshape(base.shape),upper=hi.reshape(base.shape),
        receiver=r.reshape(base.shape),drop=drop.reshape(base.shape),preference=preference.reshape(base.shape)),(floor,r,drop),report
