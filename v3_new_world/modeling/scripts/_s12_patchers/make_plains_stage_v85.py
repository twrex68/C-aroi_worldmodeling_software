"""Soft reference-profile guidance through the existing constrained fitter.
REUSE CHECK: F84 Clarabel/KKT adapter and saved-profile qualification. The
two-sided height-only optimum still has 25.663 km at epsilon. Add a supplied
source slope objective, not a slope floor; full terrain/physics remain gated.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v84.py').read_text(encoding='utf-8')
addition='''


def fit_earth_receiving_profile(witness_m, desired_m, profile_mask, parents,
                                metric, guide_grade_m_per_m, guide_length_m,
                                reference_ids, *, seconds_limit=90., observer=None):
    """Fit a numerical receiving profile to heights AND soft GIS slope guidance.

    ALL terrain families require 6-12 qualified varied GIS/image examples.
    Supplied course grades/lengths are source-supported numerical guidance,
    not minimum river slopes or geology. This returns profile samples only;
    full terrain morphology, actual drainage, no-copy and review gates remain.
    """
    from scipy.sparse import coo_matrix,diags
    z=np.asarray(witness_m,float);target=np.asarray(desired_m,float);mask=np.asarray(profile_mask)
    parent=np.asarray(parents).ravel();grade=np.asarray(guide_grade_m_per_m,float).ravel();support=np.asarray(guide_length_m,float).ravel()
    if z.ndim!=2 or target.shape!=z.shape or mask.shape!=z.shape or mask.dtype.kind!='b':raise ValueError('Profile registration')
    if parent.size!=z.size or parent.dtype.kind not in 'iu' or grade.size!=z.size or support.size!=z.size:raise ValueError('Profile graph/guidance registration')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Qualified reference IDs required')
    selected=np.flatnonzero(mask);roots=selected[parent[selected]<0]
    if len(roots)!=1 or not np.isfinite(z).all() or not np.isfinite(target[mask]).all():raise ValueError('One finite receiving profile required')
    ids=selected[parent[selected]>=0];q=parent[ids]
    if not len(ids) or np.any(q>=z.size) or not mask.ravel()[q].all():raise ValueError('Profile receiver outside support')
    if not np.isfinite(grade[selected]).all() or not np.isfinite(support[selected]).all() or np.any(grade[selected]<=0) or np.any(support[selected]<=0):raise ValueError('Positive finite measured guidance required')
    h,w=z.shape;dy=q//w-ids//w;dx=q%w-ids%w
    if np.any(np.maximum(abs(dy),abs(dx))!=1):raise ValueError('Profile receiver not adjacent')
    length=1000*np.hypot(dy*metric['gyy'].ravel()[ids]+dx*metric['gyx'].ravel()[ids],dy*metric['gxy'].ravel()[ids]+dx*metric['gxx'].ravel()[ids])
    area=abs(metric['gxx']*metric['gyy']-metric['gxy']*metric['gyx']).ravel();mass=area[ids]/np.mean(area[ids])
    lookup=np.full(z.size,-1,np.int64);lookup[ids]=np.arange(len(ids));qi=lookup[q];both=qi>=0;ii=np.arange(len(ids))
    # Same height objective as the diagnosed two-sided fit plus an edge-slope
    # prior. Measured course length defines its support, not an erosion age.
    edge_length=.5*(support[ids]+support[q]);guide_drop=.5*(grade[ids]+grade[q])*length
    weight=.5*(area[ids]+area[q])/np.mean(area[ids])*(edge_length/length)**2
    delta=guide_drop-(z.ravel()[ids]-z.ravel()[q]);rhs=mass*(target.ravel()[ids]-z.ravel()[ids])+weight*delta
    np.add.at(rhs,qi[both],-weight[both]*delta[both]);diagonal=mass+weight
    np.add.at(diagonal,qi[both],weight[both])
    matrix=coo_matrix((np.r_[diagonal,-weight[both],-weight[both]],(np.r_[ii,ii[both],qi[both]],np.r_[ii,qi[both],ii[both]])),shape=(len(ids),len(ids))).tocsr()
    objective_scale=float(diagonal.max());matrix=matrix/objective_scale;rhs=rhs/objective_scale
    held=~mask.copy();held.ravel()[roots]=True;valid=np.ones(z.shape,bool);edges=np.column_stack((ids,q))
    actual=z.ravel()[ids]-z.ravel()[q];drops=np.minimum(actual,length*1e-6)*np.nextafter(1.,0.)
    if np.any(drops<=2e-7):raise ValueError('Witness below numerical constraint uncertainty')
    correction,fit=_downhill_gradient_fit(matrix,rhs,np.zeros(len(ids)),z,valid,held,lookup,edges,drops,z,1e-7,2000,4000,
        quadratic_solver='clarabel',solver_time_limit_s=seconds_limit,observer=observer)
    result=z.ravel()[selected].copy();moving=lookup[selected]>=0;result[moving]+=correction[lookup[selected[moving]]]
    return dict(indices=selected,height_m=result),dict(status='SOFT_REFERENCE_PROFILE_NOT_TERRAIN',fit=fit,
        objective='Area-weighted height change plus measured-course-support-weighted slope residual; only numerical descent is a hard lower bound',
        uniform_objective_scale=objective_scale,reference_ids=list(reference_ids),guide_grade_m_per_km_range=(1000*np.array([grade[selected].min(),grade[selected].max()])).tolist(),
        guide_support_length_m_range=[float(support[selected].min()),float(support[selected].max())],
        limitations=['Length weighting is a numerical support choice, not a geological law or a calibrated basin-area scaling.',
        'No source mean is a hard slope floor; real profile forms and full 25-m landform fidelity require independent comparison.'])
'''
t=s+addition
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v85.py').write_text(t,encoding='utf-8',newline='\n')
print('F85: opt-in soft profile objective; all inherited function ASTs exact')
