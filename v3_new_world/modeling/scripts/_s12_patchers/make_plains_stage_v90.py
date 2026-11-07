"""Parameterize the qualified local receiving repair in the existing producer.
REUSE CHECK: F88 local multiport forest, F89 fixed-bank feasibility/inequality
QP; the saved guarded pilot proved actual D8/Dinf closure. The scratch callers
are diagnostic records; this is the single reusable installed entry point.
No new solver, source bank, routing engine, tolerance or morphology waiver.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v89.py').read_text(encoding='utf-8')
new='''

def fit_local_earth_receiving(base_m, desired_m, obligation, valid, metric, anchor_yx,
                              reference_ids, bank_support_m, *, seconds_limit=120.,
                              checkpoint=None, observer=None):
    """Repair actual side captures using complete local receiving continuations.

    ALL terrain families require 6-12 qualified fine GIS/imagery examples before
    and after shaping. Source gradients preserve banks and landforms; physical
    bank/profile comparisons remain required. The support span is not an imposed
    valley width. Never trim the obligation mask to hide an unresolved capture.
    """
    import l3_source_support_v23 as support
    b=np.asarray(base_m,float);d=np.asarray(desired_m,float);a=np.asarray(obligation);v=np.asarray(valid)
    if b.ndim!=2 or any(x.shape!=b.shape for x in (d,a,v)) or a.dtype.kind!='b' or v.dtype.kind!='b' or not v.all():raise ValueError('Complete registered local frame required')
    if not np.isfinite(b).all() or not np.isfinite(d).all() or not 6<=len(set(reference_ids))<=12 or bank_support_m<=0:raise ValueError('Finite terrain, reference coverage and measured support required')
    h,w=b.shape;anchor=int(np.ravel_multi_index(tuple(anchor_yx),b.shape));raw=support.raw_drainage_transfer(b,v,metric)
    good=raw['terminals']==anchor;bad=a&~good
    if not bad.any():return b.copy(),dict(status='LOCAL_RECEIVING_NULL_ALREADY_ROUTES',bad_before=0,free_cells=0)
    step_y=float(np.mean(np.hypot(metric['gyy'],metric['gyx']))*1000);step_x=float(np.mean(np.hypot(metric['gxy'],metric['gxx']))*1000)
    free=ndimage.distance_transform_edt(~bad,sampling=(step_y,step_x))<=bank_support_m
    if free[[0,-1],:].any() or free[:,[0,-1]].any():raise ValueError('Local bank support reaches frame edge; additional context must be qualified')
    rf=raw['receivers'].ravel();ff=free.ravel();ends=np.arange(b.size,dtype=np.int32);linked=np.flatnonzero((rf>=0)&~ff);ends[linked]=rf[linked]
    for _ in range(b.size.bit_length()+1):
        nxt=ends[ends]
        if np.array_equal(nxt,ends):break
        ends=nxt
    else:raise ValueError('Fixed continuation cycle')
    ids=np.flatnonzero(ff);lookup=np.full(b.size,-1,np.int32);lookup[ids]=np.arange(len(ids));yy,xx=np.divmod(ids,w);pairs=[];ports=[]
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        q=ids+dy*w+dx;move=ff[q]
        if (dy>0 or dy==0 and dx>0) and move.any():pairs.append((ids[move],q[move],dy,dx))
        take=~move&(ends[q]==anchor)
        if take.any():ports.append(np.column_stack((ids[take],q[take])))
    if not ports:raise ValueError('No local verified fixed receiving continuation')
    ports=np.concatenate(ports);parent,tree=_earth_basin_spill_tree(d,free,metric,ids,lookup,0,pairs,ports=ports,fixed_base=b)
    combined=raw['receivers'].copy();combined.ravel()[ids]=parent
    y0,y1=int(yy.min()-1),int(yy.max()+2);x0,x1=int(xx.min()-1),int(xx.max()+2);sl=np.s_[y0:y1,x0:x1];bh,bw=b[sl].shape
    rr=combined[sl];ry,rx=np.divmod(np.maximum(rr,0),w);inside=(rr>=0)&(ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1);rc=np.where(inside,(ry-y0)*bw+rx-x0,-1)
    fc=free[sl];local_ids=np.flatnonzero(fc);outside_bad=~good[sl]&~fc;guards=[]
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        q=local_ids+dy*bw+dx;take=outside_bad.ravel()[q]
        if take.any():guards.append(np.column_stack((q[take],local_ids[take])))
    if not guards:raise ValueError('Unexpected missing capture-bank guard')
    guards=np.unique(np.concatenate(guards),axis=0);vc=np.ones((bh,bw),bool)
    witness,edges,drops,proof=guarded_earth_forest_witness(b[sl],d[sl],vc,fc,rc,guards)
    report=dict(status='LOCAL_RECEIVING_PREFLIGHT',bad_before=int(bad.sum()),free_cells=int(free.sum()),ports=len(ports),guard_edges=len(guards),tree=tree,proof=proof,bbox_yxyx=[y0,y1,x0,x1],support_m=float(bank_support_m),reference_ids=list(reference_ids))
    if witness is None:
        if checkpoint:checkpoint({},report)
        raise ValueError('Local capture requires further receiving support: '+str(proof))
    if checkpoint:checkpoint(dict(base_m=b[sl],desired_m=d[sl],free=fc,edges=edges,drops=drops,witness_m=witness),report)
    fitted,fit=join_earth_gradients(b[sl],vc,~fc,np.diff(d[sl],axis=1),np.diff(d[sl],axis=0),np.ones((bh,bw-1)),np.ones((bh-1,bw)),
        drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=min(1e-7,float(drops.min())/4),
        constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=seconds_limit,
        constraint_observer=observer,fixed_bank_guards=True)
    result=b.copy();result[sl]=fitted;assert np.array_equal(result[~free],b[~free])
    actual=support.raw_drainage_transfer(result,v,metric);report.update(status='LOCAL_RECEIVING_RESULT_REQUIRES_INDEPENDENT_CHECKS',fit=fit,
        analysis_cells=int(a.sum()),actual_d8_at_anchor=int(np.sum(actual['terminals'][a]==anchor)),maximum_local_change_m=float(np.max(abs(fitted-b[sl]))),
        limitations=['Dinf, full receiving context, longitudinal/lateral morphology and source fidelity remain independent gates.','No exact source copy or final terrain acceptance implied.'])
    return result,report
'''
target=p/'l3_plains_stage_v90.py';assert not target.exists();target.write_text(s+new,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s+new).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items());print(target)
