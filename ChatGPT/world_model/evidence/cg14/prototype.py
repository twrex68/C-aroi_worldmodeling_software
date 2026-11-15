"""Generic bounded preference-floor proposal using only existing numerical kernels."""
import numpy as np
from world_model import drainage_contracts as dc
ORIGINAL=dc.project_requested

def guided(origin,desired,fixed,ports,geometry,*,down_m,up_m,minimum_grade,
           cell_limit=262144,selection='bounded_tree_l2',path_guidance='request_floor'):
    old=ORIGINAL(origin,desired,fixed,ports,geometry,down_m=down_m,up_m=up_m,minimum_grade=minimum_grade,
        cell_limit=cell_limit,selection=selection,path_guidance='request_floor')
    meta=dict(old[5]);meta['ceiling_guidance_attempted']=False
    if meta['guidance_pointwise_squared_error_bound_attained']:return (*old[:5],meta)
    z=origin.ravel();locked=fixed.ravel();wish=np.asarray(desired,dtype=np.float32).copy().ravel();wish[locked]=z[locked]
    lower,upper=dc._rounded_interval(z.astype(float)-np.broadcast_to(down_m,origin.shape).ravel(),
        z.astype(float)+np.broadcast_to(up_m,origin.shape).ravel());lower[locked]=upper[locked]=z[locked]
    error=meta['error_bracket_m'][1]
    lo,hi=dc._rounded_interval(np.maximum(lower.astype(float),wish.astype(float)-error),
        np.minimum(upper.astype(float),wish.astype(float)+error))
    ceiling=old[2].ravel();r0,d0=old[3],old[4];edge0=r0>=0
    assert np.all(ceiling>=lo) and np.all(ceiling<=hi)
    assert np.array_equal(ceiling[locked],z[locked])
    assert np.all(ceiling[edge0].astype(float)-ceiling[r0[edge0]]>=d0[edge0])
    preference=np.minimum(np.maximum(wish,lo),ceiling)
    vectors=tuple(np.asarray(geometry[k],dtype=float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    levels,r,order,drops=dc._interval_flood(z,preference,hi,ports.ravel(),vectors,*origin.shape,minimum_grade)
    assert len(order)==z.size
    closedlo,closedhi=dc._close_witness_intervals(lo,hi,r,order,drops);assert np.all(closedlo<=closedhi)
    continuous,pooled=dc._least_squares_forest(wish,closedlo,closedhi,r,order,drops)
    result=dc._select_witness(np.clip(continuous,closedlo,closedhi).astype(np.float32),closedlo,closedhi,r,order,drops)
    sse=float(np.sum((result.astype(float)-wish)**2));maximum=float(np.max(abs(result.astype(float)-wish)))
    old_sse=float(np.sum((old[0].ravel().astype(float)-wish)**2));old_max=float(np.max(abs(old[0].ravel().astype(float)-wish)))
    accepted=sse<old_sse and maximum<=old_max
    meta.update(ceiling_guidance_attempted=True,ceiling_guidance_accepted=accepted,ceiling_proposed_sse=sse,
        ceiling_prior_sse=old_sse,ceiling_proposed_maximum_error_m=maximum,ceiling_prior_maximum_error_m=old_max,
        ceiling_complete_cells=len(order),ceiling_conflicts=0,ceiling_preference_clipped_cells=int(np.count_nonzero(preference!=np.clip(wish,lo,hi))))
    if not accepted:return (*old[:5],meta)
    edge=r>=0;ids=np.flatnonzero(edge);parents=r[ids];width=origin.shape[1]
    dy=parents//width-ids//width;dx=parents%width-ids%width
    lengths=np.hypot(dy*vectors[0][ids]+dx*vectors[2][ids],dy*vectors[1][ids]+dx*vectors[3][ids])*1000.
    assert np.array_equal(result[locked],z[locked]) and np.all(result>=lower) and np.all(result<=upper)
    assert np.all(result[ids].astype(float)-result[parents]>=drops[ids])
    meta.update(guidance_selected='ceiling_guided_topology',guidance_final_sse=sse,maximum_request_error_m=maximum,
        adaptive_edges=int(np.sum(drops[ids]<minimum_grade*lengths)),minimum_witness_grade=float(np.min(drops[ids]/lengths)),
        selection_continuous_blocks_pooled=int(pooled),selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))))
    return result.reshape(origin.shape),closedlo.reshape(origin.shape),closedhi.reshape(origin.shape),r,drops,meta
