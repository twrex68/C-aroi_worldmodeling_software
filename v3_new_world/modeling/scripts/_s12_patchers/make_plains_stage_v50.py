"""Extend the existing witness to a fixed-boundary partial forest.
REUSE CHECK: F48/F27 bound propagation and epsilon derivation; route v3 Kahn
order. No new drainage topology, erosion model, source sampling or height fit.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v48.py').read_text(encoding='utf-8')
addition=r'''


@_earth_njit(cache=False)
def _earth_forest_bounds(base,free,receiver,order,epsilon):
    cap=np.full(base.size,np.inf);depth=np.zeros(base.size,np.int64)
    headroom=np.inf;worst=-1;longest=0
    for i in order:
        r=receiver[i]
        if not free[i]:
            if depth[i]>0:
                gap=cap[i]-base[i]
                if gap<headroom:headroom=gap;worst=i
            cap[i]=base[i];depth[i]=0
        if r>=0:
            if free[i] or free[r]:
                cap[r]=min(cap[r],cap[i]-epsilon)
                depth[r]=max(depth[r],depth[i]+1)
                longest=max(longest,depth[r])
    return cap,headroom,worst,longest


@_earth_njit(cache=False)
def _earth_forest_reconstruct(base,desired,free,receiver,order,cap,epsilon):
    result=base.copy()
    for j in range(len(order)-1,-1,-1):
        i=order[j]
        if free[i]:
            r=receiver[i]
            if r<0:raise ValueError('Editable terminal in prescribed forest')
            low=result[r]+epsilon
            if low>cap[i]:raise ValueError('Incompatible fixed forest bounds')
            result[i]=max(low,min(desired[i],cap[i]))
    return result


def prescribed_forest_witness(base_m,proposal_m,valid,allowed,receivers):
    """Feasibility of actual fixed interfaces; never a terrain acceptance.

    ALL terrain families require 6-12 fine GIS/scientific-image examples,
    retained source organization, and matched final morphology/novelty checks.
    Numerical epsilon is a strict-order device, not a geomorphic slope target.
    """
    import cearoi_route_v3 as route
    from numba import njit
    b=np.asarray(base_m,dtype=float);d=np.asarray(proposal_m,dtype=float)
    v=np.asarray(valid);f=np.asarray(allowed);r=np.asarray(receivers)
    if b.ndim!=2 or any(a.shape!=b.shape for a in (d,v,f,r)) or v.dtype.kind!='b' or f.dtype.kind!='b' or r.dtype.kind not in 'iu':
        raise ValueError('Forest registration')
    if np.any(f&~v) or not np.isfinite(b[v]).all() or not np.isfinite(d[v]).all():raise ValueError('Forest support')
    if np.any((r[v]<-1)|(r[v]>=b.size)):raise ValueError('Forest receiver range')
    ids=np.flatnonzero(v.ravel()&(r.ravel()>=0));dest=r.ravel()[ids]
    if not v.ravel()[dest].all():raise ValueError('Forest leaves valid domain')
    h,w=b.shape
    if np.any(np.maximum(abs(ids//w-dest//w),abs(ids%w-dest%w))!=1):raise ValueError('Non-neighbour forest edge')
    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(r.ravel(),v.ravel())
    if not acyclic or len(order)!=int(v.sum()):raise ValueError('Cyclic forest')
    cap,headroom,worst,depth=_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,0.)
    report=dict(status='PRESCRIBED_FOREST_BOUND_CHECK',fixed_headroom_m=float(headroom) if np.isfinite(headroom) else None,worst_fixed_node=int(worst),maximum_free_path_edges=int(depth),free_cells=int(f.sum()),terrain_attempts=0)
    if headroom<=0:
        report['status']='INCOMPATIBLE_FIXED_HEIGHT_ORDER';return None,None,None,report
    epsilon=min(1e-4,headroom/(4*(depth+2)))
    rounding=64*np.finfo(float).eps*max(1.,float(np.max(abs(b[v]))))
    if epsilon<=rounding:raise ValueError('Forest headroom below numerical resolution')
    cap,remaining,_,_=_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,epsilon)
    if remaining<0:raise ValueError('Derived strict-order bound failed')
    z=_earth_forest_reconstruct(b.ravel(),d.ravel(),f.ravel(),r.ravel(),order,cap,epsilon).reshape(b.shape)
    keep=f.ravel()[ids]|f.ravel()[dest];edges=np.column_stack((ids[keep],dest[keep]))
    actual=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]
    if not len(edges) or np.any(actual<=0) or not np.array_equal(z[~f],b[~f],equal_nan=True):raise ValueError('Forest witness reconstruction failed')
    drops=np.minimum(actual*.5,epsilon*.5)
    report.update(status='PRESCRIBED_FOREST_FEASIBLE_NOT_TERRAIN',numerical_epsilon_m=epsilon,minimum_actual_drop_m=float(actual.min()),minimum_constraint_drop_m=float(drops.min()),edges=len(edges),limitations=['Witness is a bounded numerical feasibility certificate, not terrain.','Raw final terminal transfer and source fidelity remain independent requirements.'])
    return z,edges,drops,report
'''
body=old+addition;ast.parse(body);dest=p/'l3_plains_stage_v50.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==body
else:dest.write_text(body,encoding='utf-8')
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
