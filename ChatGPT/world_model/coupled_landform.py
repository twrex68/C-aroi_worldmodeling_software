"""Joint positive-weight floor/wall/ridge construction, opt-in numerical tool.

Reuse: lp_rift_edge and lp_drawn_channel_stages already assemble positive
harmonic systems. This tool generalizes their numerical pattern to float64
surface controls and strictly monotone material coordinates. It neither
dispatches world terrain nor asserts morphological qualification.

Optional explicit target fitting is part of the same constrained objective.
No implicit pit fill, inherited receiver forest, crop-edge outlet, independent
wall envelope or post-solve crest reinsertion is used.
"""
from dataclasses import dataclass
import numpy as np
from scipy import ndimage,sparse
from scipy.sparse.linalg import cg,LinearOperator

# Numerical scope of this float64 constructor, not a lithology or erosion law.
MIN_RELATIVE_CONDUCTANCE=1e-8


class SurfaceRelationshipFailure(ValueError):
    """Retain an infeasible joint problem's certificate without hiding failure."""
    def __init__(self,status,arrays,report):
        super().__init__('Joint surface relationships not solved: '+str(status))
        self.arrays=arrays
        self.report=report


@dataclass(frozen=True)
class MaterialPotential:
    potential: tuple
    height_m: tuple

    def __post_init__(self):
        p=np.asarray(self.potential,float);h=np.asarray(self.height_m,float)
        with np.errstate(over='ignore',invalid='ignore'):
            dp=np.diff(p) if p.ndim==1 else np.array([np.nan])
            dh=np.diff(h) if h.ndim==1 else np.array([np.nan])
        if (p.ndim!=1 or p.shape!=h.shape or len(p)<2 or not np.isfinite(p).all()
                or not np.isfinite(h).all() or not np.isfinite(dp).all() or not np.isfinite(dh).all()
                or np.any(dp<=0) or np.any(dh<=0)):
            raise ValueError('Strictly increasing finite material coordinates required')
        object.__setattr__(self,'potential',tuple(p.tolist()))
        object.__setattr__(self,'height_m',tuple(h.tolist()))

    def encode(self,height):
        return _linear_extrapolation(height,self.height_m,self.potential)

    def decode(self,potential):
        return _linear_extrapolation(potential,self.potential,self.height_m)


def _linear_extrapolation(values,xp,fp):
    values=np.asarray(values,float);xp=np.asarray(xp,float);fp=np.asarray(fp,float)
    out=np.interp(values,xp,fp)
    out=np.where(values<xp[0],fp[0]+(values-xp[0])*(fp[1]-fp[0])/(xp[1]-xp[0]),out)
    return np.where(values>xp[-1],fp[-1]+(values-xp[-1])*(fp[-1]-fp[-2])/(xp[-1]-xp[-2]),out)


class Controls:
    """Reject incompatible native controls instead of cutting one beneath another."""
    def __init__(self,shape):
        self.fixed=np.zeros(shape,bool)
        self.height=np.full(shape,np.nan)
        self.role=np.full(shape,'',dtype='U32')
        self.owner=np.full(shape,'',dtype='U64')

    def add(self,mask,height,*,role,owner):
        mask=np.asarray(mask)
        values=np.broadcast_to(np.asarray(height,float),self.height.shape)
        if (mask.shape!=self.height.shape or mask.dtype!=bool or not isinstance(role,str)
                or not isinstance(owner,str) or not role or not owner):
            raise ValueError('Native control mask, role and owner required')
        if len(role)>32 or len(owner)>64:raise ValueError('Control identifier exceeds storage width')
        if not np.isfinite(values[mask]).all():raise ValueError('Nonfinite fixed height')
        overlap=mask&self.fixed
        incompatible=overlap&((values!=self.height)|(self.role!=role)|(self.owner!=owner))
        if incompatible.any():
            y,x=np.argwhere(incompatible)[0]
            raise ValueError(f'Incompatible controls at ({y},{x}): {self.role[y,x]}/{self.owner[y,x]} and {role}/{owner}')
        self.height[mask]=values[mask];self.fixed[mask]=True
        self.role[mask]=role;self.owner[mask]=owner


def _ordered_solution(matrix,rhs,initial,relation_matrix,upper,free,domain,components,offset,span,normalized_fixed):
    """Solve surface-role inequalities in the same energy problem as heights.

    Reuse the pinned Clarabel sparse-QP pattern in l3_plains_stage_v153. These
    are explicit guide relationships, not an inherited coarse routing forest.
    """
    import clarabel
    import importlib.metadata
    if importlib.metadata.version('clarabel')!='0.11.1':raise ValueError('Unqualified coupled-QP solver version')
    c=sparse.csr_matrix(relation_matrix,dtype=float);upper=np.asarray(upper,float)
    if (c.shape[1]!=domain.size or upper.shape!=(c.shape[0],) or not c.shape[0]
            or np.any(np.diff(c.indptr)==0) or not np.isfinite(c.data).all() or not np.isfinite(upper).all()):
        raise ValueError('Finite nonempty native surface relationships required')
    if np.any(~domain.ravel()[c.indices]):raise ValueError('Surface relationship outside domain')
    if np.max(np.abs(np.asarray(c.sum(axis=1)).ravel()))>1e-12:
        raise ValueError('Surface order must be translation invariant')
    ids=np.repeat(np.arange(c.shape[0]),np.diff(c.indptr))
    label=components.ravel()[c.indices[c.indptr[:-1]]]
    if np.any(components.ravel()[c.indices]!=label[ids]):
        raise ValueError('Surface relationship crosses disconnected components')
    row_scale=span.ravel()[c.indices[c.indptr[:-1]]]
    bound=(upper-np.asarray(c@offset.ravel()).ravel())/row_scale
    fixed=domain&~free
    bound-=np.asarray(c[:,fixed.ravel()]@normalized_fixed[fixed]).ravel()
    a=c[:,free.ravel()].tocsr()
    active=np.diff(a.indptr)>0
    if np.any(bound[~active]<-1e-12):raise ValueError('Fixed surface relationship is infeasible')
    a=a[active].tocsc();bound=bound[active]
    if not len(bound):return initial,dict(solver='harmonic',relationships=c.shape[0],binding_rows=0)
    before_violation=float(np.max(np.maximum(a@initial-bound,0.)))
    if before_violation<=1e-11:
        return initial,dict(solver='harmonic',relationships=c.shape[0],binding_rows=0,
                             initial_relation_violation=before_violation)
    settings=clarabel.DefaultSettings();settings.verbose=False
    settings.max_threads=4;settings.max_iter=200;settings.time_limit=240.
    settings.tol_feas=1e-11;settings.tol_gap_abs=1e-10;settings.tol_gap_rel=1e-10
    qp=clarabel.DefaultSolver(sparse.triu(matrix,format='csc'),-rhs,a,bound,
                             [clarabel.NonnegativeConeT(len(bound))],settings)
    solution=qp.solve()
    if solution.status!=clarabel.SolverStatus.Solved:
        ray=np.asarray(solution.z)
        report=dict(status=str(solution.status),rows=int(a.shape[0]),variables=int(a.shape[1]))
        if ray.shape==bound.shape and np.isfinite(ray).all():
            report.update(dual_ray_stationarity=float(np.max(np.abs(a.T@ray))),
                dual_ray_minimum=float(ray.min()),dual_ray_bound_product=float(bound@ray))
        archived=a.tocsr()
        raise SurfaceRelationshipFailure(solution.status,dict(relation_data=archived.data,relation_indices=archived.indices,
            relation_indptr=archived.indptr,relation_shape=np.array(archived.shape),relation_format=np.array('csr'),relation_bound=bound,
            dual_ray=ray,original_rows=np.flatnonzero(active),free_global_indices=np.flatnonzero(free)),report)
    value=np.asarray(solution.x);multiplier=np.asarray(solution.z)
    violation=float(np.max(np.maximum(a@value-bound,0.)))
    stationarity=float(np.max(np.abs(matrix@value-rhs+a.T@multiplier)/matrix.diagonal()))
    complementarity=float(np.max(np.abs(multiplier*(bound-a@value))))
    if (not np.isfinite(value).all() or not np.isfinite(multiplier).all() or
            violation>2e-9 or stationarity>2e-8 or complementarity>2e-8 or np.min(multiplier)<-1e-10):
        raise ValueError('Independent coupled-QP certificate failed')
    return value,dict(solver='clarabel_0.11.1',relationships=c.shape[0],binding_rows=int(np.count_nonzero(bound-a@value<1e-7)),
        initial_relation_violation=before_violation,max_relation_violation=violation,
        stationarity=stationarity,complementarity=complementarity,iterations=int(solution.iterations),
        normalized_change_from_unconstrained=float(np.max(np.abs(value-initial))))


def solve(domain,controls,*,spacing_m=50.,conductance=None,material=None,allow_constant=False,
          relation_matrix=None,relation_upper_potential=None,target_height_m=None,target_weight=0.):
    """Solve one physical native domain with insulated unspecified exterior faces.

    A chart is a crop of this physical solution, never a new PDE boundary.
    Material coordinates must be spatially uniform and monotone. Different
    terrain families still require distinct guide geometry and evidence.
    """
    domain=np.asarray(domain)
    if domain.ndim!=2 or domain.dtype!=bool or not domain.any() or spacing_m!=50.:
        raise ValueError('Nonempty native 50 m domain required')
    if (relation_matrix is None)!=(relation_upper_potential is None):
        raise ValueError('Surface relationships and bounds must be supplied together')
    # Dimensionless target weights are relative to the component-normalized
    # edge conductances. They are declared fitting choices, not erosion rates.
    fit_weight=np.broadcast_to(np.asarray(target_weight,float),domain.shape)
    if not np.isfinite(fit_weight[domain]).all() or np.any(fit_weight[domain]<0):
        raise ValueError('Finite nonnegative native target weights required')
    screened=bool(np.any(fit_weight[domain]>0))
    if screened and (target_height_m is None or relation_matrix is None):
        raise ValueError('Target fitting requires an explicit target and surface relationships')
    target=None if target_height_m is None else np.asarray(target_height_m,float)
    if target is not None and (target.shape!=domain.shape or not np.isfinite(target[domain]).all()):
        raise ValueError('Finite native target heights required')
    if controls.fixed.shape!=domain.shape or np.any(controls.fixed&~domain):
        raise ValueError('Controls outside physical domain')
    k=np.ones(domain.shape) if conductance is None else np.asarray(conductance,float)
    if k.shape!=domain.shape or not np.isfinite(k[domain]).all() or np.any(k[domain]<=0):
        raise ValueError('Positive finite material conductance required')
    components,count=ndimage.label(domain,structure=np.ones((3,3),int))
    material=material or MaterialPotential((0.,1.),(0.,1.))
    fixed=controls.fixed&domain;free=domain&~fixed
    potential=np.full(domain.shape,np.nan)
    potential[fixed]=material.encode(controls.height[fixed])
    roundtrip=material.decode(potential[fixed])
    allowed_error=64.*np.maximum(np.abs(np.spacing(controls.height[fixed])),np.finfo(float).tiny)
    if np.any(np.abs(roundtrip-controls.height[fixed])>allowed_error):
        raise ValueError('Material precision cannot represent the fixed heights')
    offset=np.zeros(domain.shape);span=np.ones(domain.shape)
    for component in range(1,count+1):
        member=components==component;selected=member&controls.fixed
        if not selected.any():raise ValueError('Unanchored physical component')
        if not allow_constant and np.ptp(controls.height[selected])==0:
            raise ValueError('Constant component needs explicit flat disposition')
        low=float(potential[selected].min());high=float(potential[selected].max())
        with np.errstate(over='ignore',invalid='ignore'):width=high-low
        if not np.isfinite(width):raise ValueError('Unrepresentable material anchor range')
        offset[member]=low;span[member]=width if width>0 else 1.
        scale=float(k[member].max());k=k.copy() if component==1 else k
        k[member]/=scale
        if np.any(k[member]<MIN_RELATIVE_CONDUCTANCE):
            raise ValueError('Material conductance contrast exceeds validated float64 range')
    # Dimensionless component-local coordinates remove arbitrary potential
    # units and datum from solver stopping criteria. No height is altered.
    potential[fixed]=(potential[fixed]-offset[fixed])/span[fixed]
    target_potential=None
    if screened:
        target_potential=np.full(domain.shape,np.nan)
        target_potential[domain]=(material.encode(target[domain])-offset[domain])/span[domain]
        if not np.isfinite(target_potential[domain]).all():raise ValueError('Unrepresentable target potential')
    index=np.full(domain.shape,-1,np.int64);index[free]=np.arange(free.sum())
    y,x=np.nonzero(free);n=len(y)
    diagonal=np.zeros(n);rhs=np.zeros(n);rows=[];cols=[];coefficients=[]
    for dy,dx in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        yy,xx=y+dy,x+dx
        inside=(yy>=0)&(xx>=0)&(yy<domain.shape[0])&(xx<domain.shape[1])
        selected=np.flatnonzero(inside)
        yy,xx=yy[inside],xx[inside]
        good=domain[yy,xx]
        selected=selected[good];yy,xx=yy[good],xx[good]
        a=k[y[selected],x[selected]];b=k[yy,xx]
        smaller=np.minimum(a,b);larger=np.maximum(a,b)
        weight=smaller*(2./(1.+smaller/larger))/(dx*dx+dy*dy)
        diagonal[selected]+=weight
        other_free=free[yy,xx]
        rows.append(selected[other_free]);cols.append(index[yy[other_free],xx[other_free]])
        coefficients.append(-weight[other_free])
        anchored=~other_free
        rhs[selected[anchored]]+=weight[anchored]*potential[yy[anchored],xx[anchored]]
    iterations=0;residual=0.;relationship_report=dict(solver='harmonic',relationships=0,binding_rows=0)
    if n:
        if np.any(diagonal<=0):raise ValueError('Unconnected free cell')
        if screened:
            diagonal+=fit_weight[free]
            rhs+=fit_weight[free]*target_potential[free]
        rows.append(np.arange(n));cols.append(np.arange(n));coefficients.append(diagonal)
        matrix=sparse.coo_matrix((np.concatenate(coefficients),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr()
        def count_iteration(_):
            nonlocal iterations
            iterations+=1
        preconditioner=LinearOperator((n,n),matvec=lambda v:v/diagonal,dtype=np.float64)
        values,info=cg(matrix,rhs,rtol=2e-13,atol=1e-11,maxiter=10000,M=preconditioner,callback=count_iteration)
        residual=float(np.max(np.abs(matrix@values-rhs)/diagonal))
        if info!=0 or not np.isfinite(values).all() or residual>2e-9:
            raise ValueError(f'Coupled solve failed: info={info}, residual={residual}')
        if relation_matrix is not None:
            values,relationship_report=_ordered_solution(matrix,rhs,values,relation_matrix,relation_upper_potential,
                free,domain,components,offset,span,potential)
        potential[free]=values
    elif relation_matrix is not None:
        _,relationship_report=_ordered_solution(sparse.csr_matrix((0,0)),np.empty(0),np.empty(0),
            relation_matrix,relation_upper_potential,free,domain,components,offset,span,potential)
    for component in range(1,count+1):
        member=components==component;limits=potential[member&fixed]
        if screened:
            limits=np.r_[limits,target_potential[member&(fit_weight>0)]]
        if (potential[member].min()<limits.min()-2e-7 or potential[member].max()>limits.max()+2e-7):
            raise ValueError('Positive-energy maximum principle failed')
    potential[domain]=potential[domain]*span[domain]+offset[domain]
    height=np.full(domain.shape,np.nan);height[domain]=material.decode(potential[domain])
    if not np.isfinite(height[domain]).all():raise ValueError('Decoded terrain is nonfinite')
    # The mathematical Dirichlet condition is exact; remove decode roundoff,
    # not a geomorphic residual. No neighboring strip is raised or clipped.
    height[fixed]=controls.height[fixed]
    fitting_report={}
    if screened:
        delta=height[free]-target[free]
        fitting_report=dict(objective='edge energy plus explicit native target fit',
            positive_weight_free_cells=int(np.count_nonzero(fit_weight[free]>0)),
            constructor_raised_cells=int(np.count_nonzero(delta>1e-8)),
            constructor_lowered_cells=int(np.count_nonzero(delta<-1e-8)),
            maximum_raise_m=float(max(0.,delta.max(initial=0.))),
            maximum_lower_m=float(max(0.,-delta.min(initial=0.))),
            target_rms_difference_m=float(np.sqrt(np.mean(delta**2))) if len(delta) else 0.)
    return dict(height_m=height,potential=potential,fixed=fixed.copy(),
        controls_m=controls.height.copy(),iterations=iterations,
        max_unconstrained_equation_residual=residual,
        max_final_stationarity_residual=relationship_report.get('stationarity',residual),
        free_cells=n,physical_boundary='unspecified exterior faces insulated',
        joint_relationships=relationship_report,
        screening_applied=screened,target_fit=fitting_report,post_solve_conditioning_applied=False)
