"""Extend existing constrained fit with explicit fixed-bank inequality guards.
REUSE CHECK: F88 gradient QP and forest bound/reconstruction routines. A single
prescribed descending edge cannot prevent actual flow escaping another side.
Default solver semantics retained. Extra inequalities are fixed-bank bounds,
not multiple prescribed physical receivers, source templates or a new engine.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v88.py').read_text(encoding='utf-8')
old='gradient_preconditioner=\'jacobi\', gradient_observer=None):'
assert s.count(old)==1;s=s.replace(old,"gradient_preconditioner='jacobi', gradient_observer=None, fixed_bank_guards=False):")
old='constraint_checkpoint,constraint_all_rows)';assert s.count(old)==1;s=s.replace(old,'constraint_checkpoint,constraint_all_rows,fixed_bank_guards)')
old='checkpoint=None, all_rows=False):';assert s.count(old)==1;s=s.replace(old,'checkpoint=None, all_rows=False, fixed_bank_guards=False):')
old="    if np.any(e<0) or np.any(e>=base.size) or len(np.unique(e[:,0]))!=len(e):\n        raise ValueError('Invalid or multiple downstream receiver')"
new="""    if type(fixed_bank_guards) is not bool or np.any(e<0) or np.any(e>=base.size):
        raise ValueError('Invalid downhill edge or fixed-bank mode')
    nodes,counts=np.unique(e[:,0],return_counts=True)
    if np.any(counts>1) and (not fixed_bank_guards or not held.ravel()[nodes[counts>1]].all()):
        raise ValueError('Multiple editable receivers; only explicit fixed-bank inequalities may repeat')"""
assert s.count(old)==1;s=s.replace(old,new)
newfunc='''

def guarded_earth_forest_witness(base_m, desired_m, valid, free, receivers, bank_edges):
    """Existing forest feasibility with extra immutable-bank upper bounds.

    ALL terrain subclasses require 6-12 varied fine GIS and scientific-image
    comparisons before and after shaping. Boundary guards prevent actual
    unwanted captures; they do not certify natural morphology or authored fit.
    Never remove failing cells from the approved analysis to pass a gate.
    """
    from numba import njit
    import cearoi_route_v3 as route
    b=np.asarray(base_m,float);d=np.asarray(desired_m,float);v=np.asarray(valid);f=np.asarray(free);r=np.asarray(receivers);g=np.asarray(bank_edges)
    if g.ndim!=2 or g.shape[1]!=2 or g.dtype.kind not in 'iu' or not len(g):raise ValueError('Fixed-bank guards required')
    if np.any(g<0) or np.any(g>=b.size) or not v.ravel()[g].all() or f.ravel()[g[:,0]].any() or not f.ravel()[g[:,1]].all():raise ValueError('Guard must be fixed bank to editable neighbour')
    if np.any(np.maximum(abs(g[:,0]//b.shape[1]-g[:,1]//b.shape[1]),abs(g[:,0]%b.shape[1]-g[:,1]%b.shape[1]))!=1):raise ValueError('Guard non-neighbour')
    # Duplicated immutable values exist only in the numerical bound forest;
    # the physical terrain and QP retain their original unique cell IDs.
    n=b.size;bb=np.r_[b.ravel(),b.ravel()[g[:,0]]];dd=np.r_[d.ravel(),b.ravel()[g[:,0]]]
    ff=np.r_[f.ravel(),np.zeros(len(g),bool)];rr=np.r_[r.ravel(),g[:,1]];vv=np.r_[v.ravel(),np.ones(len(g),bool)]
    order,ok=njit(cache=False)(route.kahn_order.py_func)(rr,vv)
    if not ok:raise ValueError('Guard forest cycle')
    cap,room,worst,depth=_earth_forest_bounds(bb,ff,rr,order,0.)
    report=dict(status='FIXED_BANK_FEASIBILITY',guard_edges=len(g),fixed_headroom_m=float(room),worst_fixed_node=int(worst),maximum_free_path_edges=int(depth))
    if room<=0:return None,None,None,dict(report,status='FIXED_BANK_CONTEXT_INCOMPATIBLE')
    epsilon=min(1e-4,room/(4*(depth+2)))
    if epsilon<=64*np.finfo(float).eps*max(1.,float(np.max(abs(bb[vv])))):raise ValueError('Guard below numerical resolution')
    cap,room2,_,_=_earth_forest_bounds(bb,ff,rr,order,epsilon)
    if room2<0:raise ValueError('Guard strict bound')
    z=_earth_forest_reconstruct(bb,dd,ff,rr,order,cap,epsilon)[:n].reshape(b.shape)
    ids=np.flatnonzero(v.ravel()&(r.ravel()>=0));ids=ids[f.ravel()[ids]|f.ravel()[r.ravel()[ids]]]
    edges=np.unique(np.vstack((np.column_stack((ids,r.ravel()[ids])),g)),axis=0)
    actual=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]];drops=np.minimum(actual*.5,epsilon*.5)
    if np.any(actual<=0) or not np.array_equal(z[~f],b[~f]):raise ValueError('Guard witness reconstruction')
    return z,edges,drops,dict(report,status='GUARDED_FOREST_FEASIBLE_NOT_TERRAIN',numerical_epsilon_m=epsilon)
'''
target=p/'l3_plains_stage_v89.py';assert not target.exists();target.write_text(s+newfunc,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse((p/'l3_plains_stage_v88.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
b={n.name:ast.dump(n) for n in ast.parse(s+newfunc).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items() if k not in ('join_earth_gradients','_downhill_gradient_fit'))
print(target)
