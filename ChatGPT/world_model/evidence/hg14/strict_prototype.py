"""Same headroom mapping, with explicit immutable downstream obligations."""
import numpy as np
from world_model import drainage_contracts as dc
ORIGINAL=dc.project_requested

def project(origin,desired,fixed,ports,geometry,*,reference,error_cap_m,obligation_lower,obligation_upper,
            down_m,up_m,minimum_grade,cell_limit=262144,selection='bounded_tree_l2',path_guidance='ceiling_guided'):
    if origin.size>262144:raise ValueError('Component-only guidance')
    prior=ORIGINAL(origin,desired,fixed,ports,geometry,down_m=down_m,up_m=up_m,minimum_grade=minimum_grade,
        cell_limit=cell_limit,selection=selection,path_guidance='ceiling_guided')
    shape=origin.shape;z=origin.ravel();locked=fixed.ravel();wish=np.asarray(desired,np.float32).copy().ravel();wish[locked]=z[locked]
    ref=np.asarray(reference,np.float32).copy().ravel();ref[locked]=z[locked]
    pl,ph=dc._rounded_interval(z.astype(float)-np.broadcast_to(down_m,shape).ravel(),z.astype(float)+np.broadcast_to(up_m,shape).ravel())
    pl[locked]=ph[locked]=z[locked]
    current_cap=prior[5]['maximum_request_error_m']
    low=np.maximum.reduce([pl.astype(float),ref.astype(float)-error_cap_m,wish.astype(float)-current_cap,np.asarray(obligation_lower,float).ravel()])
    high=np.minimum.reduce([ph.astype(float),ref.astype(float)+error_cap_m,wish.astype(float)+current_cap,np.asarray(obligation_upper,float).ravel()])
    lo,hi=dc._rounded_interval(low,high)
    empty=int(np.sum(lo>hi))
    if empty:raise ValueError(f'Original-reference/physical obligations have {empty} empty intervals')
    vectors=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    floor,r,order,drop=dc._interval_flood(z,lo,hi,ports.ravel(),vectors,*shape,minimum_grade)
    if len(order)!=z.size:raise ValueError(f'Only {len(order)} of {z.size} cells reach a port inside original obligations')
    # Prefer the existing selected forest when it fits the stricter box.
    # Otherwise the complete certificate supplies the feasible upper witness.
    pr=prior[3];po=np.argsort(-prior[0].ravel(),kind='stable');pd=prior[4]
    dl,dh=dc._close_witness_intervals(lo,hi,pr,po,pd)
    kept_prior=bool(np.all(dl<=dh))
    if kept_prior:ceiling=dh
    else:_,ceiling=dc._close_witness_intervals(lo,hi,r,order,drop)
    assert np.all(floor<=ceiling)
    width=ph.astype(float)-pl
    q=np.clip(np.divide(wish.astype(float)-pl,width,out=np.zeros(z.size),where=width>0),0,1)
    guidance=np.clip((floor.astype(float)+(ceiling.astype(float)-floor)*q).astype(np.float32),floor,ceiling)
    guidance[locked]=z[locked]
    _,r,order,drop=dc._interval_flood(z,guidance,hi,ports.ravel(),vectors,*shape,minimum_grade)
    assert len(order)==z.size
    cl,ch=dc._close_witness_intervals(lo,hi,r,order,drop);assert np.all(cl<=ch)
    continuous,pooled=dc._least_squares_forest(guidance,cl,ch,r,order,drop)
    result=dc._select_witness(np.clip(continuous,cl,ch).astype(np.float32),cl,ch,r,order,drop)
    ids=np.flatnonzero(r>=0);parents=r[ids]
    assert np.all(result>=lo) and np.all(result<=hi) and np.array_equal(result[locked],z[locked])
    assert np.all(result[ids].astype(float)-result[parents]>=drop[ids])
    frozen_error=float(np.max(abs(result.astype(float)-ref)));current_error=float(np.max(abs(result.astype(float)-wish)))
    assert frozen_error<=error_cap_m and current_error<=current_cap
    dy=parents//shape[1]-ids//shape[1];dx=parents%shape[1]-ids%shape[1]
    length=np.hypot(dy*vectors[0][ids]+dx*vectors[2][ids],dy*vectors[1][ids]+dx*vectors[3][ids])*1000.
    meta=dict(prior[5]);meta.update(guidance_selected='experimental_strict_headroom_guidance',maximum_request_error_m=current_error,
        frozen_reference_maximum_error_m=frozen_error,frozen_reference_error_cap_m=error_cap_m,
        frozen_reference_sse=float(np.sum((result.astype(float)-ref)**2)),per_call_prior_error_cap_m=current_cap,
        guidance_final_sse=float(np.sum((result.astype(float)-wish)**2)),
        kept_prior_upper_witness=kept_prior,experimental_guidance=True,production_adoption=False,
        selection_objective='internal headroom guidance subject to both original and current request caps and immutable downstream obligations',
        selection_continuous_blocks_pooled=int(pooled),selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))),
        adaptive_edges=int(np.sum(drop[ids]<minimum_grade*length)),minimum_witness_grade=float(np.min(drop[ids]/length)))
    observation=dict(origin=origin,original_request=ref.reshape(shape),current_request=wish.reshape(shape),guidance=guidance.reshape(shape),
        floor=floor.reshape(shape),ceiling=ceiling.reshape(shape),physical_lower=pl.reshape(shape),physical_upper=ph.reshape(shape),
        error_lower=lo.reshape(shape),error_upper=hi.reshape(shape),proposal=result.reshape(shape),proposal_receiver=r.reshape(shape),proposal_drop=drop.reshape(shape))
    return (result.reshape(shape),cl.reshape(shape),ch.reshape(shape),r,drop,meta),observation
