"""Bound the existing rectangular DST join's allocation, not its equations.
REUSE CHECK: F96 rectangular_direct already uses this Dirichlet Laplacian.
The opt-in route avoids constructing the unused full sparse matrix/edge lists.
Legacy and all constrained fitting remain unchanged; no terrain admission.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'l3_plains_stage_v96.py').read_text(encoding='utf-8')
needle="constraint_direct_solver='qdldl'):"
assert old.count(needle)==1
new=old.replace(needle,"constraint_direct_solver='qdldl', rectangular_bounded=False):")
needle="    h,w=base.shape;n=base.size;free=v&~fixed\n"
assert new.count(needle)==1
new=new.replace(needle,"""    if type(rectangular_bounded) is not bool:raise ValueError('Bounded rectangular mode must be boolean')
    if rectangular_bounded:
        if (rectangular_direct is not True or drainage_edges is not None or skip_screen or
            gradient_preconditioner!='jacobi' or
            (gradient_observer is not None and not callable(gradient_observer))):
            raise ValueError('Bounded rectangle is the unconstrained direct path only')
        return _bounded_rectangular_gradient_join(base,v,fixed,east_difference_m,
            south_difference_m,east_conductance,south_conductance,rtol,atol)
"""+needle)
new += '''

def _bounded_rectangular_gradient_join(base, valid, fixed, east, south, ce, cs, rtol, atol):
    """Same unit-weight Dirichlet least-squares fit, using bounded stencils.

    ALL terrain families require 6-12 varied qualified fine GIS/imagery
    references before shaping and after saved-output readback. This numerical
    allocation change supplies no bank, morphology, drainage or novelty proof.
    """
    from scipy.fft import dstn,idstn
    h,w=base.shape
    if not valid.all():raise ValueError('Rectangular direct path is all-valid only')
    free=~fixed
    m=int(np.count_nonzero(free))
    east=np.asarray(east);south=np.asarray(south);ce=np.asarray(ce);cs=np.asarray(cs)
    for g,c,shape in ((east,ce,(h,w-1)),(south,cs,(h-1,w))):
        if g.shape!=shape or c.shape!=shape:raise ValueError('Join edge registration')
        for y in range(0,shape[0],64):
            if not np.isfinite(g[y:y+64]).all() or not np.all(c[y:y+64]==1.):
                raise ValueError('Rectangular direct path requires finite differences/unit conductance')
    if not m:return base.copy(),dict(status='JOIN_NULL_NO_FREE_CELLS',iterations=0,free_cells=0)
    ry=np.flatnonzero(free.any(axis=1));rx=np.flatnonzero(free.any(axis=0))
    y0,y1=int(ry[0]),int(ry[-1]+1);x0,x1=int(rx[0]),int(rx[-1]+1)
    if y0<1 or x0<1 or y1>=h or x1>=w or m!=(y1-y0)*(x1-x0) or not free[y0:y1,x0:x1].all():
        raise ValueError('Rectangular direct path requires one interior rectangle')
    rh,rw=y1-y0,x1-x0
    rhs=np.empty((rh,rw),np.float64)
    # Incoming residuals minus outgoing residuals: exact normal equations.
    for a in range(y0,y1,64):
        b=min(a+64,y1);z=np.asarray(base[a:b,x0:x1],dtype=np.float64)
        r=rhs[a-y0:b-y0]
        r[:]=np.asarray(east[a:b,x0-1:x1-1],dtype=float)-(z-base[a:b,x0-1:x1-1])
        r-=np.asarray(east[a:b,x0:x1],dtype=float)-(base[a:b,x0+1:x1+1]-z)
        r+=np.asarray(south[a-1:b-1,x0:x1],dtype=float)-(z-base[a-1:b-1,x0:x1])
        r-=np.asarray(south[a:b,x0:x1],dtype=float)-(base[a+1:b+1,x0:x1]-z)
    correction=dstn(rhs,type=1,norm='ortho',workers=1)
    ey=2.-2.*np.cos(np.pi*np.arange(1,rh+1)/(rh+1))
    ex=2.-2.*np.cos(np.pi*np.arange(1,rw+1)/(rw+1))
    for a in range(0,rh,64):correction[a:a+64]/=ey[a:a+64,None]+ex[None,:]
    correction=idstn(correction,type=1,norm='ortho',workers=1,overwrite_x=True)
    # Independent of DST eigenvalues: five-point residual with zero correction
    # on every held neighbour; streaming avoids a second full-frame matrix.
    error2=rhs2=0.;maximum=0.
    for a in range(0,rh,64):
        b=min(a+64,rh);c=correction[a:b]
        if not np.isfinite(c).all():raise ValueError('Nonfinite rectangular solution')
        error=4.*c-rhs[a:b]
        error[:,1:]-=c[:,:-1];error[:,:-1]-=c[:,1:]
        if a: error-=correction[a-1:b-1]
        else: error[1:]-=correction[:b-1]
        if b<rh:error-=correction[a+1:b+1]
        else:error[:-1]-=correction[a+1:b]
        error2+=float(np.einsum('ij,ij->',error,error))
        rhs2+=float(np.einsum('ij,ij->',rhs[a:b],rhs[a:b]))
        maximum=max(maximum,float(np.max(np.abs(c))))
    limit=max(atol,rtol*np.sqrt(rhs2));residual=float(np.sqrt(error2))
    if residual>limit:raise ValueError('Source-gradient join failed convergence: '+str((residual,limit)))
    result=base.astype(np.float64,copy=True);result[y0:y1,x0:x1]+=correction
    del rhs,correction,free
    before=after=0.
    for axis,g in ((1,east),(0,south)):
        for a in range(0,g.shape[0],64):
            b=min(a+64,g.shape[0]);target=np.asarray(g[a:b],dtype=np.float64)
            if axis==1:
                original=np.asarray(base[a:b,1:],dtype=float)-base[a:b,:-1]-target
                final=result[a:b,1:]-result[a:b,:-1]-target
            else:
                original=np.asarray(base[a+1:b+1],dtype=float)-base[a:b]-target
                final=result[a+1:b+1]-result[a:b]-target
            before+=float(np.einsum('ij,ij->',original,original))
            after+=float(np.einsum('ij,ij->',final,final))
    return result,dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,
        edges=h*(w-1)+(h-1)*w,iterations=1,residual_l2=residual,residual_limit=float(limit),
        edge_error_energy_before=before,edge_error_energy_after=after,
        maximum_correction_m=maximum,held_values_exact=True,
        allocation='bounded rectangular stencils; no sparse matrix/flattened edge lists',
        limitations=['No physical erosion or material law.','No feature assignment, channel or outlet invented.',
        'Harmonic interior changes can alter slope and drainage; saved checks remain required.',
        'No bank, morphology, no-copy or full terrain admission.'])
'''
ast.parse(new)
target=p/'l3_plains_stage_v97.py'
assert not target.exists()
target.write_text(new,encoding='utf-8')
print(target)
