"""Assemble the existing constrained join directly as five-point CSR.
REUSE CHECK: F98 objective, F96 installed Faer/Clarabel constraints and KKT.
No new optimizer, geographic locks, reference method or numerical tolerances.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];new=(p/'l3_plains_stage_v98.py').read_text(encoding='utf-8')
a='rectangular_bounded=False):';assert new.count(a)==1
new=new.replace(a,'rectangular_bounded=False, bounded_constraints=False):')
a='    if type(rectangular_bounded) is not bool:';assert new.count(a)==1
new=new.replace(a,'''    if type(bounded_constraints) is not bool:raise ValueError('Bounded constraints must be boolean')
    if bounded_constraints:
        if (rectangular_direct or rectangular_bounded or drainage_edges is None or
            constraint_quadratic_solver!='clarabel' or not constraint_generation or
            not skip_screen or gradient_preconditioner!='jacobi'):
            raise ValueError('Bounded constraints require screen-free existing Clarabel mode')
        return _bounded_constrained_gradient_join(base,v,fixed,east_difference_m,south_difference_m,
            east_conductance,south_conductance,drainage_edges,minimum_drop_m,drainage_witness_m,
            constraint_tol_m,constraint_maxiter,maxiter,constraint_linear_solver,constraint_adaptive_penalty,
            constraint_solver_time_limit_s,constraint_observer,constraint_generation_seed,constraint_resume,
            constraint_checkpoint,constraint_all_rows,fixed_bank_guards,constraint_direct_solver)
'''+a)
new+='''

_BOUNDED_JOIN_KERNEL = None

def _bounded_constrained_gradient_join(base, valid, held, east, south, ce, cs,
        edges, drops, witness, tol, outer_limit, inner_limit, linear_solver,
        adaptive_penalty, time_limit, observer, seed, resume, checkpoint, all_rows, guards, backend):
    """Existing quadratic objective and constraints, without global edge copies.

    ALL terrain families need 6-12 varied fine GIS/imagery references before
    shaping and saved morphology comparisons afterward. Memory qualification
    cannot approve banks, remove landforms, choose a route or admit terrain.
    """
    global _BOUNDED_JOIN_KERNEL
    from scipy.sparse import csr_matrix
    from numba import njit
    h,w=base.shape;n=base.size
    if n>np.iinfo(np.int32).max:raise ValueError('Bounded join index capacity')
    free=valid&~held;m=int(free.sum())
    if not m:raise ValueError('All-held constrained join: verify unchanged field directly')
    labels,nlabels=ndimage.label(valid,ndimage.generate_binary_structure(2,1))
    anchored=np.zeros(nlabels+1,bool);anchored[labels[valid&held]]=True
    if np.any(~anchored[labels[free]]):raise ValueError('Unanchored connected join component')
    del labels,anchored
    east=np.asarray(east);south=np.asarray(south);ce=np.asarray(ce);cs=np.asarray(cs)
    for axis,g,c,shape in ((1,east,ce,(h,w-1)),(0,south,cs,(h-1,w))):
        if g.shape!=shape or c.shape!=shape:raise ValueError('Join edge registration')
        for a in range(0,shape[0],64):
            b=min(a+64,shape[0]);use=(valid[a:b,:-1]&valid[a:b,1:]) if axis else (valid[a:b]&valid[a+1:b+1])
            if not np.isfinite(g[a:b][use]).all() or not np.isfinite(c[a:b][use]).all() or np.any(c[a:b][use]<=0):
                raise ValueError('Join edge differences/conductance')
    nodes=np.flatnonzero(free).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[nodes]=np.arange(m,dtype=np.int32)
    if _BOUNDED_JOIN_KERNEL is None:
        @njit(cache=False)
        def assemble(base,valid,nodes,lookup,east,south,ce,cs,h,w):
            m=len(nodes);ptr=np.empty(m+1,np.int64);ptr[0]=0
            for row in range(m):
                p=nodes[row];y=p//w;x=p%w;count=1
                if y>0 and lookup[p-w]>=0:count+=1
                if x>0 and lookup[p-1]>=0:count+=1
                if x+1<w and lookup[p+1]>=0:count+=1
                if y+1<h and lookup[p+w]>=0:count+=1
                ptr[row+1]=ptr[row]+count
            ind=np.empty(ptr[-1],np.int32);val=np.empty(ptr[-1],np.float64);rhs=np.empty(m,np.float64)
            for row in range(m):
                p=nodes[row];y=p//w;x=p%w;k=ptr[row];diag=0.;r=0.;z=float(base[y,x])
                # Ordered global neighbours give sorted CSR columns. The
                # exact same incident edges set the diagonal and gradient RHS.
                for direction in range(4):
                    if direction==0:
                        if y==0 or not valid[y-1,x]:continue
                        q=p-w;c=float(cs[y-1,x]);target=float(south[y-1,x])-(z-float(base[y-1,x]));sign=1.
                    elif direction==1:
                        if x==0 or not valid[y,x-1]:continue
                        q=p-1;c=float(ce[y,x-1]);target=float(east[y,x-1])-(z-float(base[y,x-1]));sign=1.
                    elif direction==2:
                        ind[k]=row;diag_slot=k;k+=1
                        if x+1==w or not valid[y,x+1]:continue
                        q=p+1;c=float(ce[y,x]);target=float(east[y,x])-(float(base[y,x+1])-z);sign=-1.
                    else:
                        if y+1==h or not valid[y+1,x]:continue
                        q=p+w;c=float(cs[y,x]);target=float(south[y,x])-(float(base[y+1,x])-z);sign=-1.
                    diag+=c;r+=sign*c*target
                    if lookup[q]>=0:ind[k]=lookup[q];val[k]=-c;k+=1
                val[diag_slot]=diag;rhs[row]=r
            return ptr,ind,val,rhs
        _BOUNDED_JOIN_KERNEL=assemble
    ptr,indices,values,rhs=_BOUNDED_JOIN_KERNEL(base,valid,nodes,lookup,east,south,ce,cs,h,w)
    matrix=csr_matrix((values,indices,ptr),shape=(m,m));del ptr,indices,values
    if np.any(matrix.diagonal()<=0):raise ValueError('Isolated free join node')
    if observer:observer(dict(phase='bounded_assembly',free_cells=m,nonzeros=int(matrix.nnz),
        matrix_bytes=int(matrix.data.nbytes+matrix.indices.nbytes+matrix.indptr.nbytes),lookup_bytes=int(lookup.nbytes)))
    correction,report=_downhill_gradient_fit(matrix,rhs,np.zeros(m),base,valid,held,lookup,
        edges,drops,witness,tol,outer_limit,inner_limit,linear_solver,adaptive_penalty,'clarabel',
        time_limit,True,observer,seed,resume,checkpoint,all_rows,guards,backend)
    result=base.astype(np.float64,copy=True);result.ravel()[nodes]+=correction
    del matrix,lookup,free,rhs
    actual=result.ravel()[np.asarray(edges)[:,0]]-result.ravel()[np.asarray(edges)[:,1]]
    if np.any(actual<=0) or np.any(actual<np.asarray(drops)-tol):raise ValueError('Absolute saved-height reconstruction loses downhill constraint')
    report['minimum_actual_drop_m']=float(actual.min())
    before=after=0.;count=0
    for axis,g,c in ((1,east,ce),(0,south,cs)):
        for a in range(0,g.shape[0],64):
            b=min(a+64,g.shape[0]);target=np.asarray(g[a:b],dtype=float)
            if axis:
                use=valid[a:b,:-1]&valid[a:b,1:]
                initial=np.asarray(base[a:b,1:],dtype=float)-base[a:b,:-1]-target
                final=result[a:b,1:]-result[a:b,:-1]-target
            else:
                use=valid[a:b]&valid[a+1:b+1]
                initial=np.asarray(base[a+1:b+1],dtype=float)-base[a:b]-target
                final=result[a+1:b+1]-result[a:b]-target
            weight=np.asarray(c[a:b][use],dtype=float)
            before+=float(np.dot(weight,initial[use]**2));after+=float(np.dot(weight,final[use]**2));count+=int(use.sum())
    return result,dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,edges=count,
        iterations=0,unconstrained_screen_skipped=True,edge_error_energy_before=before,edge_error_energy_after=after,
        maximum_correction_m=float(np.max(abs(correction))),held_values_exact=True,downhill_constraints=report,
        allocation='direct incident-edge CSR; no global endpoint/COO edge lists',
        limitations=['Same constrained gradient objective, not a new geomorphology model.',
        'Actual saved drainage, banks, morphology and no-copy remain independent gates.'])
'''
ast.parse(new);target=p/'l3_plains_stage_v99.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
