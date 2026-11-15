"""Certificate-preserving segment test, not a terrain amplitude search."""
import numpy as np

def constrain_segment(initial,proposal,final,initial_lower,initial_upper,cut_budget,
                      initial_receiver,initial_drop,final_receiver,metric_target):
    """Intersect linear obligations along one prescribed initialization direction.

    The known final field stays a witness only. It is not made the error
    reference. Every caller supplies already bound original reference boxes.
    No geography, scalar blend parameter, or morphology target is read here.
    """
    z=np.asarray(initial,np.float32).ravel();p=np.asarray(proposal,np.float32).ravel();f=np.asarray(final,np.float32).ravel()
    lo=np.maximum(np.asarray(initial_lower,float).ravel(),f.astype(float))
    hi=np.minimum(np.asarray(initial_upper,float).ravel(),f.astype(float)+np.broadcast_to(cut_budget,initial.shape).ravel())
    ri=np.asarray(initial_receiver).ravel();di=np.asarray(initial_drop,float).ravel();rf=np.asarray(final_receiver).ravel();tgt=np.asarray(metric_target,float).ravel()
    assert z.size<=262144 and all(v.size==z.size for v in (p,f,lo,hi,ri,di,rf,tgt))
    delta=p.astype(float)-z;rows=[]
    def add(name,slack,velocity,ids,strict=False):
        slack=np.asarray(slack,float);velocity=np.asarray(velocity,float)
        assert np.all(slack>0) if strict else np.all(slack>=0),(name,float(slack.min()))
        decreasing=velocity<0
        for i in np.flatnonzero(decreasing):
            limit=float(slack[i]/-velocity[i])
            if limit<=1:rows.append(dict(kind=name,cell=int(ids[i]),limit=limit,strict=strict,slack=float(slack[i]),velocity=float(velocity[i])))
    ids=np.arange(z.size)
    add('initial_or_final_lower',z.astype(float)-lo,delta,ids)
    add('initial_or_cut_upper',hi-z.astype(float),-delta,ids)
    ei=np.flatnonzero(ri>=0);pi=ri[ei]
    add('initial_witness_drop',z[ei].astype(float)-z[pi]-di[ei],delta[ei]-delta[pi],ei)
    ef=np.flatnonzero(rf>=0);pf=rf[ef];fall=f[ef].astype(float)-f[pf];assert np.all(fall>0)
    low=fall<tgt[ef];ef,pf,fall=ef[low],pf[low],fall[low]
    idiff=z[ef].astype(float)-z[pf];ddiff=delta[ef]-delta[pf]
    add('final_low_drop_positive_initial_fall',idiff,ddiff,ef,strict=True)
    add('final_low_drop_upper_initial_fall',2*fall-idiff,-ddiff,ef)
    bound=min([1.]+[v['limit'] for v in rows]);limiting=[v for v in rows if v['limit']==bound]
    # Evaluate exactly the derived endpoint once. No ULP backoff or blend sweep.
    candidate=(z.astype(float)+bound*delta).astype(np.float32).reshape(initial.shape)
    return candidate,dict(continuous_endpoint=bound,endpoint_open=any(v['strict'] for v in limiting),limiting=limiting,
        low_drop_final_edges=len(ef),all_limits=rows,method='intersection of original linear obligations on one prescribed segment',parameter_tuning=False)

def pair_check(initial,final,lower,upper,cut_budget,ri,di,rf,target,reference,cap,fixed,base):
    """Strict stored-height test; no numerical or physical tolerance."""
    z=np.asarray(initial).ravel();f=np.asarray(final).ravel();ri=ri.ravel();rf=rf.ravel();di=di.ravel();target=target.ravel()
    ei=np.flatnonzero(ri>=0);ef=np.flatnonzero(rf>=0)
    fall=z[ef].astype(float)-z[rf[ef]];required=np.where(fall>0,np.minimum(target[ef],.5*fall),target[ef])
    checks=dict(initial_lower=bool(np.all(z>=lower.ravel())),initial_upper=bool(np.all(z<=upper.ravel())),
        fixed_initial=bool(np.array_equal(initial[fixed],base[fixed])),fixed_final=bool(np.array_equal(final[fixed],base[fixed])),
        cut_only=bool(np.all(f<=z)),cut_budget=bool(np.all(z.astype(float)-f<=np.broadcast_to(cut_budget,initial.shape).ravel())),
        initial_edges=bool(np.all(z[ei].astype(float)-z[ri[ei]]>=di[ei])),
        final_edges=bool(np.all(f[ef].astype(float)-f[rf[ef]]>=required)),
        original_initial_error=bool(np.max(abs(z.astype(float)-reference.ravel()))<=cap))
    return dict(passed=all(checks.values()),checks=checks,final_required_drop=required,final_edge_ids=ef)
