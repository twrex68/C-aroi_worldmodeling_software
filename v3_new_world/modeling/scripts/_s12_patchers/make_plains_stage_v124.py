"""Opt-in profile qualification in the existing F producer.
REUSE CHECK: F123 soft height/grade fitter stays unchanged; its forest witness
is feasibility only. Integrity14 needs an already qualified reference.
Author approved the 7 November bounded comparison of Schwanghart & Scherler
(2017), Appendix A1/A3/A4. Equations independently expressed in the installed
Clarabel solver; no TopoToolbox implementation copied or installed.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'l3_plains_stage_v123.py').read_text(encoding='utf-8')
helper='''
def qualify_earth_longitudinal_profile(observed_m, receivers, edge_length_m,
                                      fixed, reference_ids, *, quantile,
                                      smoothing_k, grid_spacing_m,
                                      release_curvature=None, monotone=True,
                                      seconds_limit=30.):
    """Experimental CRS-inspired guide, NOT terrain or hydraulic admission.

    ALL terrain subclasses require6-12 varied fine GIS/image references at
    input AND output, connected landforms, authored controls and no-copy gates.
    Original bed bumps are observations, not proven errors. Monotone guidance
    is an explicit experiment, never a physical law for actual river beds.
    Known significant breaks can release curvature; no automated break erasure.
    See derivations/river_profile_qualification_20261107.md for equations/units.
    """
    import clarabel
    import importlib.metadata
    from collections import deque
    from scipy.sparse import coo_matrix,eye,hstack,vstack,block_diag,triu
    z=np.asarray(observed_m,float);r=np.asarray(receivers);length=np.asarray(edge_length_m,float)
    if z.ndim!=1 or len(z)<3 or r.shape!=z.shape or r.dtype.kind not in 'iu' or length.shape!=z.shape:raise ValueError('Profile registration')
    n=len(z);edges=np.flatnonzero(r>=0);roots=np.flatnonzero(r<0)
    if len(roots)!=1 or np.any(r[edges]>=n) or np.any(r[edges]==edges) or not np.isfinite(z).all():raise ValueError('One finite connected tree required')
    if not np.isfinite(length[edges]).all() or np.any(length[edges]<=0):raise ValueError('Positive metric edge lengths required')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Qualified varied reference bank required')
    if type(monotone) is not bool or not (0<quantile<1) or not np.isfinite(smoothing_k) or smoothing_k<0 or not np.isfinite(grid_spacing_m) or grid_spacing_m<=0:raise ValueError('Explicit finite profile policy required')
    if not np.isfinite(seconds_limit) or seconds_limit<=0:raise ValueError('Finite execution limit required')
    degree=np.bincount(r[edges],minlength=n);remaining=degree.copy();queue=deque(np.flatnonzero(degree==0).tolist());visited=0
    while queue:
        i=queue.popleft();visited+=1
        if r[i]>=0:
            remaining[r[i]]-=1
            if remaining[r[i]]==0:queue.append(int(r[i]))
    if visited!=n:raise ValueError('Profile cycle or disconnected component')
    held=np.array(sorted(fixed),dtype=np.int64)
    if not len(held) or np.any((held<0)|(held>=n)):raise ValueError('At least one explicit control required')
    values=np.array([fixed[int(i)] for i in held],float)
    if not np.isfinite(values).all():raise ValueError('Finite fixed controls required')
    release=np.zeros(n,bool) if release_curvature is None else np.asarray(release_curvature)
    if release.shape!=z.shape or release.dtype.kind!='b':raise ValueError('Explicit curvature-release mask required')
    # A1: unequal-step central second difference. Do not join derivatives
    # across confluences or an explicitly identified profile break.
    triplets=[(int(i),int(r[i]),int(r[r[i]])) for i in edges if r[r[i]]>=0 and degree[r[i]]==1 and not release[r[i]]]
    rows=[];cols=[];data=[]
    for k,(i,j,l) in enumerate(triplets):
        a,b=length[i],length[j]
        rows.extend([k]*3);cols.extend([i,j,l]);data.extend([2/(a*(a+b)),-2/(a*b),2/(b*(a+b))])
    C=coo_matrix((data,(rows,cols)),shape=(len(triplets),n)).tocsc()
    scale=grid_spacing_m**2*smoothing_k*np.sqrt(n/max(1,len(triplets)))
    D=C*scale;H=(2*(D.T@D)).tocsc();I=eye(n,format='csc');Z=I*0
    # x=(height offset, positive residual, negative residual).
    # z = height + u - v; quantile loss tau*u+(1-tau)*v.
    origin=float(np.median(z));target=z-origin
    P=block_diag((H,Z,Z),format='csc');cost=np.r_[np.zeros(n),np.full(n,quantile),np.full(n,1-quantile)]
    F=coo_matrix((np.ones(len(held)),(np.arange(len(held)),held)),shape=(len(held),n)).tocsc()
    Aeq=vstack((hstack((I,I,-I)),hstack((F,F*0,F*0))),format='csc');beq=np.r_[target,values-origin]
    inequalities=[hstack((Z,-I,Z)),hstack((Z,Z,-I))]
    if monotone:
        G=coo_matrix((np.r_[-np.ones(len(edges)),np.ones(len(edges))],(np.r_[np.arange(len(edges)),np.arange(len(edges))],np.r_[edges,r[edges]])),shape=(len(edges),n)).tocsc()
        inequalities.append(hstack((G,G*0,G*0)))
    Aineq=vstack(inequalities,format='csc');A=vstack((Aeq,Aineq),format='csc');b=np.r_[beq,np.zeros(Aineq.shape[0])]
    if importlib.metadata.version('clarabel')!='0.11.1':raise ValueError('Unqualified solver version')
    settings=clarabel.DefaultSettings();settings.verbose=False;settings.max_threads=1;settings.time_limit=float(seconds_limit)
    settings.tol_gap_abs=1e-8;settings.tol_gap_rel=1e-9;settings.tol_feas=1e-9
    qp=clarabel.DefaultSolver(triu(P,format='csc'),cost,A,b,[clarabel.ZeroConeT(len(beq)),clarabel.NonnegativeConeT(Aineq.shape[0])],settings)
    solution=qp.solve()
    if solution.status!=clarabel.SolverStatus.Solved:raise RuntimeError('Unqualified profile solve: '+str(solution.status))
    x=np.asarray(solution.x);dual=np.asarray(solution.z);slack=np.asarray(solution.s);result=x[:n]+origin
    equality_error=float(np.max(np.abs(Aeq@x-beq)));violation=float(max(0.,np.max(Aineq@x)))
    stationarity=float(np.max(np.abs(P@x+cost+A.T@dual)));complementarity=float(np.max(np.abs(dual[len(beq):]*slack[len(beq):])))
    if max(equality_error,violation,stationarity,complementarity)>1e-5:raise RuntimeError('Independent KKT check failed')
    result[held]=values  # exact authored representation, after solver check
    residual=z-result;loss=float(np.sum(np.where(residual>=0,quantile*residual,(quantile-1)*residual)));roughness=float(np.sum((D@result)**2))
    return result,dict(status='EXPERIMENTAL_LONGITUDINAL_GUIDE_NOT_TERRAIN',quantile=float(quantile),smoothing_k=float(smoothing_k),monotone=monotone,
        curvature_rows=len(triplets),curvature_scale=scale,confluences=int((degree>1).sum()),released_nodes=int(release.sum()),
        objective=loss+roughness,quantile_loss=loss,roughness_cost=roughness,solver_objective=float(solution.obj_val),
        equality_error_m=equality_error,inequality_violation_m=violation,stationarity_residual=stationarity,complementarity_residual=complementarity,
        fixed_controls_exact=bool(np.array_equal(result[held],values)),iterations=int(solution.iterations),
        limitations=['A monotone guide is not proof that observed bed bumps are errors or that actual water drains.',
        'Curvature strength and quantile require source sensitivity and significant-break review.',
        'Surrounding banks, valleys, ridges, onward receiving context and novelty remain separate gates.'])

'''
pos=old.index('def fit_earth_receiving_profile(')
text=old[:pos]+helper+old[pos:]
ast.parse(text)
funcs=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=funcs(old),funcs(text);assert all(b[k]==v for k,v in a.items())
dest=p/'l3_plains_stage_v124.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
