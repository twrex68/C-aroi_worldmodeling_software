"""Generic experimental guidance; original request remains the error reference."""
import numpy as np
from world_model import drainage_contracts as dc
ORIGINAL=dc.project_requested
OBSERVATIONS=[]

def guided(origin,desired,fixed,ports,geometry,*,down_m,up_m,minimum_grade,
           cell_limit=262144,selection='bounded_tree_l2',path_guidance='ceiling_guided'):
    if origin.size>262144:raise ValueError('Headroom guidance remains component-size only')
    prior=ORIGINAL(origin,desired,fixed,ports,geometry,down_m=down_m,up_m=up_m,minimum_grade=minimum_grade,
        cell_limit=cell_limit,selection=selection,path_guidance='ceiling_guided')
    shape=origin.shape;z=origin.ravel();locked=fixed.ravel();wish=np.asarray(desired,dtype=np.float32).copy().ravel();wish[locked]=z[locked]
    meta=dict(prior[5]);meta.update(headroom_guidance_attempted=False,experimental_guidance=True,production_adoption=False,
        error_reference='original float32 request with exact fixed controls')
    if meta['guidance_pointwise_squared_error_bound_attained']:
        OBSERVATIONS.append(dict(null=True,origin=origin.copy(),original_request=wish.reshape(shape),prior=prior))
        return (*prior[:5],meta)
    physical_lo,physical_hi=dc._rounded_interval(z.astype(float)-np.broadcast_to(down_m,shape).ravel(),z.astype(float)+np.broadcast_to(up_m,shape).ravel())
    physical_lo[locked]=physical_hi[locked]=z[locked]
    cap=meta['error_bracket_m'][1]
    lo,hi=dc._rounded_interval(np.maximum(physical_lo.astype(float),wish.astype(float)-cap),np.minimum(physical_hi.astype(float),wish.astype(float)+cap))
    vectors=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    floor,_,order,_=dc._interval_flood(z,lo,hi,ports.ravel(),vectors,*shape,minimum_grade)
    assert len(order)==z.size
    ceiling=prior[2].ravel();assert np.all(floor<=ceiling) and np.all(ceiling<=hi)
    r0,d0=prior[3:5];edge0=r0>=0
    assert np.all(ceiling[edge0].astype(float)-ceiling[r0[edge0]]>=d0[edge0])
    width=physical_hi.astype(float)-physical_lo
    q=np.divide(wish.astype(float)-physical_lo,width,out=np.zeros(z.size),where=width>0)
    q=np.clip(q,0.,1.)
    guidance=np.clip((floor.astype(float)+(ceiling.astype(float)-floor)*q).astype(np.float32),floor,ceiling)
    guidance[locked]=z[locked]
    _,r,order,d=dc._interval_flood(z,guidance,hi,ports.ravel(),vectors,*shape,minimum_grade)
    assert len(order)==z.size
    cl,ch=dc._close_witness_intervals(lo,hi,r,order,d);assert np.all(cl<=ch)
    continuous,pooled=dc._least_squares_forest(guidance,cl,ch,r,order,d)
    result=dc._select_witness(np.clip(continuous,cl,ch).astype(np.float32),cl,ch,r,order,d)
    edge=r>=0;ids=np.flatnonzero(edge);parents=r[ids];dy=parents//shape[1]-ids//shape[1];dx=parents%shape[1]-ids%shape[1]
    length=np.hypot(dy*vectors[0][ids]+dx*vectors[2][ids],dy*vectors[1][ids]+dx*vectors[3][ids])*1000.
    assert np.array_equal(result[locked],z[locked]) and np.all(result>=physical_lo) and np.all(result<=physical_hi)
    assert np.all(result[ids].astype(float)-result[parents]>=d[ids])
    maximum=float(np.max(abs(result.astype(float)-wish)));prior_max=float(np.max(abs(prior[0].ravel().astype(float)-wish)))
    # The original minimax search bracket can exceed the realized old maximum
    # by less than one ULP. Do not substitute that looser number for the cap.
    within=maximum<=prior_max
    sse=float(np.sum((result.astype(float)-wish)**2));prior_sse=float(np.sum((prior[0].ravel().astype(float)-wish)**2))
    OBSERVATIONS.append(dict(null=False,origin=origin.copy(),original_request=wish.reshape(shape),guidance=guidance.reshape(shape),floor=floor.reshape(shape),
        ceiling=ceiling.reshape(shape),physical_lower=physical_lo.reshape(shape),physical_upper=physical_hi.reshape(shape),
        error_lower=lo.reshape(shape),error_upper=hi.reshape(shape),prior=prior,proposal=result.reshape(shape),proposal_receiver=r.reshape(shape),proposal_drop=d.reshape(shape)))
    meta.update(headroom_guidance_attempted=True,headroom_original_error_cap_pass=within,
        headroom_original_sse=sse,headroom_prior_original_sse=prior_sse,headroom_original_sse_nonregression=sse<=prior_sse,
        headroom_original_maximum_error_m=maximum,headroom_prior_maximum_error_m=prior_max,
        headroom_guidance_changed_cells=int(np.count_nonzero(guidance!=wish)),headroom_mapping='physical-interval fraction mapped between original-box floor and retained feasible ceiling')
    if not within:
        meta['headroom_rejection']='original_realized_error_cap_exceeded'
        return (*prior[:5],meta)
    # This is an experimental candidate, not adoption under the production
    # SSE gate. Retain the failed SSE gate prominently if it fails.
    meta.update(guidance_selected='experimental_headroom_guidance',maximum_request_error_m=maximum,
        guidance_final_sse=sse,selection_objective='internal drainage-headroom guidance; original request retained as error reference',
        selection_continuous_blocks_pooled=int(pooled),selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))),
        adaptive_edges=int(np.sum(d[ids]<minimum_grade*length)),minimum_witness_grade=float(np.min(d[ids]/length)))
    return result.reshape(shape),cl.reshape(shape),ch.reshape(shape),r,d,meta
