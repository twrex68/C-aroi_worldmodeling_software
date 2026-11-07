"""Constrain the same Stage F gradient fit to supplied downhill edges.

REUSE CHECK: v22 preserves fine source curvature but its real-source atlas
increases raw interior terminals. Source-support v19 checks actual raw paths;
erosion v4's priority flood supplies engineering fixtures, not new erosion.
No constrained gradient fitter was found by ADMM/isotonic/inequality searches.
Extend v22 and retain its exact unconstrained branch. Derivation and numerical
authority are in modeling/derivations/earth_feature_adaptation_v1.md.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v22.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='6599853155dae5a2317567db0fb4359c2c0421d98a85afc1c0bc60221213ad0b'
addition=r'''


def _downhill_gradient_fit(matrix, rhs, initial, base, valid, held, lookup,
                           edges, drops, witness, tol, outer_limit, inner_limit):
    """Convex numerical constraint solve; creates no channels or terrain class."""
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import cg
    e=np.asarray(edges);drop=np.asarray(drops,dtype=float);proof=np.asarray(witness)
    if e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in 'iu' or len(e)==0:
        raise ValueError('Downhill edges must be nonempty integer pairs')
    if drop.shape!=(len(e),) or not np.isfinite(drop).all() or np.any(drop<=2*tol):
        raise ValueError('Downhill drops must exceed numerical uncertainty')
    if not (np.isfinite(tol) and tol>0 and isinstance(outer_limit,int) and outer_limit>0):
        raise ValueError('Downhill convergence controls')
    if np.any(e<0) or np.any(e>=base.size) or len(np.unique(e[:,0]))!=len(e):
        raise ValueError('Invalid or multiple downstream receiver')
    if not valid.ravel()[e].all():raise ValueError('Downhill edge outside valid support')
    y=e//base.shape[1];x=e%base.shape[1]
    if np.any(np.maximum(abs(np.diff(y,axis=1)),abs(np.diff(x,axis=1)))!=1):
        raise ValueError('Downhill edge is not a D8 neighbour')
    if proof.shape!=base.shape or not np.isfinite(proof[valid]).all() or not np.array_equal(proof[valid&held],base[valid&held]):
        raise ValueError('Downhill witness held-height/registration mismatch')
    if np.any(proof.ravel()[e[:,0]]-proof.ravel()[e[:,1]]<drop):
        raise ValueError('Infeasible supplied downhill witness')
    pi=lookup[e[:,0]];qi=lookup[e[:,1]];active=(pi>=0)|(qi>=0)
    active_edges=e[active];pi=pi[active];qi=qi[active];k=len(pi);row=np.arange(k)
    fp=pi>=0;fq=qi>=0
    C=coo_matrix((np.r_[np.ones(fp.sum()),-np.ones(fq.sum())],(np.r_[row[fp],row[fq]],np.r_[pi[fp],qi[fq]])),shape=(k,len(rhs))).tocsr()
    lower=drop[active]-(base.ravel()[active_edges[:,0]]-base.ravel()[active_edges[:,1]])
    d=initial.copy();cd=C@d
    if np.all(cd>=lower):return d,dict(status='DOWNHILL_CONSTRAINTS_INACTIVE_EXACT',iterations=0,edges=len(e))
    rho=1.;system=(matrix+rho*(C.T@C)).tocsr();pre=diags(1./system.diagonal());v=np.maximum(lower,cd);dual=np.zeros(k)
    primal=float('inf');dual_error=float('inf');cg_total=0
    for iteration in range(1,outer_limit+1):
        target=rhs+rho*(C.T@(v-dual));counter=[0]
        def tick(x):counter[0]+=1
        d,info=cg(system,target,x0=d,M=pre,rtol=1e-12,atol=tol*.01,maxiter=inner_limit,callback=tick)
        cg_total+=counter[0]
        if info!=0 or not np.isfinite(d).all():raise ValueError('Downhill inner solve failed: '+str(info))
        cd=C@d;old=v;v=np.maximum(lower,cd+dual);dual+=cd-v
        primal=float(np.max(abs(cd-v)));dual_error=float(np.max(abs(rho*(C.T@(v-old)))))
        if primal<=tol and dual_error<=tol:break
    else:raise ValueError('Downhill constrained fit did not converge: '+str((primal,dual_error,outer_limit)))
    violation=float(np.max(np.maximum(lower-cd,0.)))
    if violation>tol:raise ValueError('Downhill reconstruction violates supplied graph')
    return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',iterations=iteration,cg_iterations=cg_total,
        edges=len(e),primal_max_m=primal,dual_max=dual_error,max_violation_m=violation,
        stationarity_max=float(np.max(abs(matrix@d-rhs+rho*(C.T@dual)))),
        tolerance_m=tol,rho=rho,source='explicit caller edges and feasible held-height-compatible witness',
        limitation='Not actual steepest-flow destination, hydrology or morphology acceptance.')
'''
body=raw.decode('utf-8')
old='                         atol=1e-9, maxiter=4000):'
new='''                         atol=1e-9, maxiter=4000, drainage_edges=None,
                         minimum_drop_m=None, drainage_witness_m=None,
                         constraint_tol_m=1e-7, constraint_maxiter=2000):'''
assert body.count(old)==1;body=body.replace(old,new)
needle="    if not m:return base.copy(),dict(status='JOIN_NULL_NO_FREE_CELLS',iterations=0,free_cells=0)"
assert body.count(needle)==1
body=body.replace(needle,"    if not m and drainage_edges is not None:raise ValueError('All-held constrained join: verify unchanged field directly')\n"+needle)
needle='    result=base.astype(np.float64,copy=True);result[free]+=correction\n'
repl='''    drainage_report=None
    if drainage_edges is not None:
        correction,drainage_report=_downhill_gradient_fit(matrix,rhs,correction,base.astype(float),v,fixed,lookup,
            drainage_edges,minimum_drop_m,drainage_witness_m,constraint_tol_m,constraint_maxiter,maxiter)
    result=base.astype(np.float64,copy=True);result[free]+=correction
    if drainage_edges is not None:
        e=np.asarray(drainage_edges);actual=result.ravel()[e[:,0]]-result.ravel()[e[:,1]]
        if np.any(actual<=0) or np.any(actual<np.asarray(minimum_drop_m)-constraint_tol_m):
            raise ValueError('Absolute saved-height reconstruction loses downhill constraint')
        drainage_report['minimum_actual_drop_m']=float(actual.min())
'''
assert body.count(needle)==1;body=body.replace(needle,repl)
needle='    return result,report\n';assert body.count(needle)==1
body=body.replace(needle,"""    if drainage_report is not None:
        report['downhill_constraints']=drainage_report
        report['unconstrained_normal_residual_l2']=report.pop('residual_l2')
        report['unconstrained_normal_residual_limit']=report.pop('residual_limit')
"""+needle)
body='# REUSE CHECK v23: explicit downhill constraints; see make_plains_stage_v23.py.\n'+body+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='join_earth_gradients')
tail='if __name__ == "__main__":\n    main()'
if tail in body:body=body.replace(tail,'')+'\n'+tail+'\n'
p=here/'l3_plains_stage_v23.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
