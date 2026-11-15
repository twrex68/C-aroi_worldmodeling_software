"""Evidence-only original-error routing built on the existing joint flood."""
import numpy as np
from world_model import drainage_contracts as dc
from joint import flood

def error(z,ref):
    e=z.astype(float)-ref
    return dict(maximum_m=float(abs(e).max()),sse=float(np.sum(e*e)))

def corridor(lower,upper,cut,old_initial,old_final,initial_ref,final_ref):
    ei=abs(old_initial.astype(float)-initial_ref);ef=abs(old_final.astype(float)-final_ref)
    return dc._rounded_interval(np.maximum.reduce([lower.astype(float),initial_ref.astype(float)-ei-cut,final_ref.astype(float)-ef]),
        np.minimum.reduce([upper.astype(float),initial_ref.astype(float)+ei-cut,final_ref.astype(float)+ef]))

def bounds(lower,upper,cut,initial_ref,final_ref):
    # Continuous relaxation is a lower bound even if I=F+C is not representable.
    return {name:float(np.sum((np.clip(ref.astype(float),lower.astype(float)+shift,upper.astype(float)+shift)-ref)**2))
        for name,ref,shift in [('initial',initial_ref,cut),('final',final_ref,0.)]}

def propose(base,cut,lower,upper,ports,geometry,initial_ref,final_ref,old_initial,old_final,grade,mode,upper_witness):
    assert base.dtype==np.float32 and base.size<=262144 and mode in ('pointwise','prior_pair_guided')
    olderrors={k:error(z,ref) for k,z,ref in [('initial',old_initial,initial_ref),('final',old_final,final_ref)]}
    if mode=='pointwise':lo,hi=corridor(lower,upper,cut,old_initial,old_final,initial_ref,final_ref);guide=lo
    else:
        lo,hi=lower.copy(),upper.copy();assert np.all(upper_witness>=lo)&np.all(upper_witness<=hi)
        guide=np.clip(old_final,lo,upper_witness)
    assert np.all(lo<=hi)
    v=tuple(np.asarray(geometry[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    floor,r,order,drops=flood(base.ravel(),cut.ravel(),guide.ravel(),hi.ravel(),ports.ravel(),v,*base.shape,grade)
    arrays=dict(lower=lo,upper=hi,guide=guide,floor=floor.reshape(base.shape),receiver=r.reshape(base.shape),drop=drops.reshape(base.shape))
    report=dict(mode=mode,complete_cells=len(order),total_cells=base.size,old_errors=olderrors,selected=False,accepted_errors=False)
    if len(order)!=base.size:return arrays,dict(report,status='INCOMPLETE_CONSERVATIVE_PROPOSAL')
    closedlo,closedhi=dc._close_witness_intervals(lo.ravel(),hi.ravel(),r,order,drops);assert np.all(closedlo<=closedhi)
    arrays.update(closed_lower=closedlo.reshape(base.shape),closed_upper=closedhi.reshape(base.shape))
    lb=bounds(arrays['closed_lower'],arrays['closed_upper'],cut,initial_ref,final_ref);report['sse_lower_bounds']=lb
    report['excluded_stages']=[k for k in lb if lb[k]>olderrors[k]['sse']]
    if report['excluded_stages']:return arrays,dict(report,status='TREE_EXCLUDED_BEFORE_FITTING')
    wish=.5*(initial_ref.astype(float).ravel()-cut.ravel()+final_ref.ravel())
    fitted,pooled=dc._least_squares_forest(wish,closedlo,closedhi,r,order,drops)
    final=dc._select_witness(np.clip(fitted,closedlo,closedhi).astype(np.float32),closedlo,closedhi,r,order,drops).reshape(base.shape)
    exact=final.astype(float)+cut;initial=exact.astype(np.float32);arrays.update(initial=initial,final=final)
    errors={k:error(z,ref) for k,z,ref in [('initial',initial,initial_ref),('final',final,final_ref)]}
    gates={k:errors[k]['sse']<=olderrors[k]['sse'] and errors[k]['maximum_m']<=olderrors[k]['maximum_m'] for k in errors}
    represented=np.array_equal(initial.astype(float),exact)
    report.update(status='FITTED_REQUIRES_MORPHOLOGY' if all(gates.values()) and represented else 'FITTED_PAIR_REJECTED',selected=True,
        accepted_errors=bool(all(gates.values()) and represented),errors=errors,error_gates=gates,initial_exactly_representable=bool(represented),pooled_blocks=int(pooled))
    return arrays,report
