"""Experimental headroom guidance in the PHYSICAL box only. Evidence round rd15, not production.

REUSE CHECK: this is hg14/prototype.py with the original-error box and the prior-maximum-error
rejection removed, as licensed by the author's comparator decision of 15 November 2026 (RUNBOOK.md).
Floor, closure, forest fit and selection are the unchanged drainage_contracts functions.
"""
import numpy as np
from world_model import drainage_contracts as dc
ORIGINAL=dc.project_requested
OBSERVATIONS=[]

def guided(origin,desired,fixed,ports,geometry,*,down_m,up_m,minimum_grade,
           cell_limit=262144,selection='bounded_tree_l2',path_guidance='ceiling_guided'):
    if origin.size>262144:raise ValueError('Headroom guidance remains component-size only')
    prior=ORIGINAL(origin,desired,fixed,ports,geometry,down_m=down_m,up_m=up_m,minimum_grade=minimum_grade,
        cell_limit=cell_limit,selection=selection,path_guidance='ceiling_guided')
    shape=origin.shape;n=origin.size;z=origin.ravel();locked=fixed.ravel()
    wish=np.asarray(desired,dtype=np.float32).copy().ravel();wish[locked]=z[locked]
    meta=dict(prior[5]);meta.update(headroom_guidance_attempted=False,experimental_guidance=True,production_adoption=False,
        error_reference='original float32 request with exact fixed controls; comparator only')
    if meta['guidance_pointwise_squared_error_bound_attained']:
        OBSERVATIONS.append(dict(null=True));return (*prior[:5],meta)
    lo,hi=dc._rounded_interval(z.astype(float)-np.broadcast_to(down_m,shape).ravel(),z.astype(float)+np.broadcast_to(up_m,shape).ravel())
    lo[locked]=hi[locked]=z[locked]
    vectors=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    floor,r0,order0,d0=dc._interval_flood(z,lo,hi,ports.ravel(),vectors,*shape,minimum_grade);assert len(order0)==n
    _,ceiling=dc._close_witness_intervals(lo,hi,r0,order0,d0);assert np.all(floor<=ceiling) and np.all(ceiling<=hi)
    width=hi.astype(float)-lo
    raw_q=np.divide(wish.astype(float)-lo,width,out=np.zeros(n),where=width>0);q=np.clip(raw_q,0.,1.)
    guidance=np.clip((floor.astype(float)+(ceiling.astype(float)-floor)*q).astype(np.float32),floor,ceiling);guidance[locked]=z[locked]
    _,r,order,d=dc._interval_flood(z,guidance,hi,ports.ravel(),vectors,*shape,minimum_grade);assert len(order)==n
    cl,ch=dc._close_witness_intervals(lo,hi,r,order,d);assert np.all(cl<=ch)
    continuous,pooled=dc._least_squares_forest(guidance,cl,ch,r,order,d)
    result=dc._select_witness(np.clip(continuous,cl,ch).astype(np.float32),cl,ch,r,order,d)
    ids=np.flatnonzero(r>=0);parents=r[ids];dy=parents//shape[1]-ids//shape[1];dx=parents%shape[1]-ids%shape[1]
    length=np.hypot(dy*vectors[0][ids]+dx*vectors[2][ids],dy*vectors[1][ids]+dx*vectors[3][ids])*1000.
    assert np.array_equal(result[locked],z[locked]) and np.all(result>=lo) and np.all(result<=hi)
    assert np.all(result[ids].astype(float)-result[parents]>=d[ids])
    maximum=float(np.max(abs(result.astype(float)-wish)));sse=float(np.sum((result.astype(float)-wish)**2))
    free=~locked
    OBSERVATIONS.append(dict(null=False,floor=floor.reshape(shape),ceiling=ceiling.reshape(shape),guidance=guidance.reshape(shape),
        physical_lower=lo.reshape(shape),physical_upper=hi.reshape(shape),original_request=wish.reshape(shape),
        q_below_zero=int(np.sum(free&(raw_q<0))),q_above_one=int(np.sum(free&(raw_q>1))),free_cells=int(free.sum())))
    meta.update(headroom_guidance_attempted=True,guidance_selected='experimental_physical_headroom_guidance',
        headroom_mapping='physical-interval fraction mapped between physical-box floor and its closed physical ceiling',
        maximum_request_error_m=maximum,guidance_final_sse=sse,
        prior_request_sse=float(np.sum((prior[0].ravel().astype(float)-wish)**2)),
        prior_maximum_request_error_m=float(np.max(abs(prior[0].ravel().astype(float)-wish))),
        selection_objective='internal drainage-headroom guidance; request error reported as comparator only',
        selection_continuous_blocks_pooled=int(pooled),selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))),
        adaptive_edges=int(np.sum(d[ids]<minimum_grade*length)),minimum_witness_grade=float(np.min(d[ids]/length)))
    return result.reshape(shape),cl.reshape(shape),ch.reshape(shape),r,d,meta
