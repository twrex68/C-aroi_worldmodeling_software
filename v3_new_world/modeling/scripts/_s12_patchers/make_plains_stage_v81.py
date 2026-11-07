"""Receiving-profile preparation in the existing Stage-F producer.
REUSE CHECK: searched datum/alignment/fit in installed F versions and the LP
repair plan. F80 already samples and integrates connected GIS landforms; keep
that saved result. SS v1 supplies stable feature randomness. S23 supplies the
registered metric. Extend F80, not the erosion engine or runner. This is a
placement proposal, not a drainage solver or final terrain qualification.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v80.py').read_text(encoding='utf-8')
addition='''


def order_earth_fit_options(options, feature_key, *, explicit_method=None):
    """Stable varied ordering of prequalified fit proposals, never approval.

    Production must offer varied short and extensive connections where feasible.
    Randomness cannot waive authored features, hydrology, GIS fidelity or budgets.
    A single eligible option does not demonstrate a varied production landscape.
    Callers still qualify each resulting field and audit the regional length mix.
    """
    rows=[dict(x) for x in options]
    ids=[x['id'] for x in rows]
    if not rows or len(set(ids))!=len(ids):raise ValueError('Unique fit options required')
    required=('authored_controls_clear','extent_within_approval','reference_coverage')
    eligible=sorted([x for x in rows if all(x.get(k) is True for k in required)],key=lambda x:x['id'])
    if not eligible:raise ValueError('No eligible preparation option')
    if any(not np.isfinite(x['connection_extent_m']) or x['connection_extent_m']<0 for x in eligible):
        raise ValueError('Measured physical connection extent required')
    key=('terrain-fit-variety-v1',feature_key)
    random=SS.rng(SEED,*key)
    order=random.permutation(len(eligible)).tolist()
    if explicit_method is not None:
        chosen=[i for i in order if eligible[i]['method']==explicit_method]
        if not chosen:raise ValueError('Explicit method not eligible')
        order=chosen+[i for i in order if i not in chosen]
    return [eligible[i] for i in order],dict(seed_schema=SS.SEED_SCHEMA,
        project_seed=SEED,feature_key=feature_key,realized_seed=SS.feature_seed(SEED,*key),
        explicit_method=explicit_method,production_mixture_verified=False,
        qualification='Preparation eligibility only; actual drainage/detail/novelty still required')


def prepare_earth_receiving_alignment(seed_m, analysis, authored_fixed, anchor_yx,
                                     receiving_height_m, east_step_m, north_step_m,
                                     reference_ids, *, clearance_m=0.):
    """Broad affine bed placement, preserving local second differences.

    ALL terrain types and subclasses start/finish against 6-12 varied qualified
    high-fidelity GIS examples and scientific imagery. No exact copying. Here
    six-source morphology must be checked before further shaping. This is not
    drainage admission: a feasible vertical bound does not prove a channel.
    Numerical frame edges may change; authored features may not be silently moved.
    See derivations/earth_receiving_alignment_v1.md for the derived inequality.
    """
    z=np.asarray(seed_m,dtype=float);a=np.asarray(analysis);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or a.shape!=z.shape or fixed.shape!=z.shape or a.dtype.kind!='b' or fixed.dtype.kind!='b':
        raise ValueError('Registered boolean support/control arrays required')
    if not a.any() or fixed.any() or not np.isfinite(z).all():
        raise ValueError('Finite complete field without unresolved authored-feature overlap required')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Per-subclass reference coverage missing')
    if not all(np.isfinite(x) for x in (receiving_height_m,east_step_m,north_step_m,clearance_m)) or min(east_step_m,north_step_m)<=0 or clearance_m<0:
        raise ValueError('Finite positive metric and nonnegative clearance required')
    h,w=z.shape;ay,ax=map(int,anchor_yx)
    if not (0<=ay<h and 0<=ax<w) or a[ay,ax]:raise ValueError('Receiving anchor outside analysis required')
    yy,xx=np.nonzero(a)
    vx=(xx.mean()-ax)*east_step_m;vy=(yy.mean()-ay)*north_step_m
    length=float(np.hypot(vx,vy))
    if length<=0:raise ValueError('Receiving direction undefined')
    ux,uy=vx/length,vy/length
    distance=(np.arange(w)[None,:]-ax)*east_step_m*ux+(np.arange(h)[:,None]-ay)*north_step_m*uy
    if np.min(distance[a])<=0:raise ValueError('Analysis straddles receiving plane; different fit needed')
    offset=float(receiving_height_m-z[ay,ax])
    required=(receiving_height_m+clearance_m-z[a]-offset)/distance[a]
    slope=max(0.,float(required.max()))
    correction=offset+slope*distance
    result=z+correction
    if np.min(result[a])<receiving_height_m+clearance_m-1e-10:raise ValueError('Receiving bound not met')
    return result,dict(status='ALIGNED_PLACEMENT_REQUIRES_DRAINAGE_AND_VISUAL_REVIEW',
        method='whole_bed_affine_profile',anchor_yx=[ay,ax],anchor_height_m=float(receiving_height_m),
        offset_m=offset,added_grade_m_per_m=slope,grade_direction_xy=[ux,uy],
        projected_analysis_distance_m=[float(distance[a].min()),float(distance[a].max())],
        connection_extent_m=float(np.max(np.hypot((xx-ax)*east_step_m,(yy-ay)*north_step_m))),
        correction_analysis_m_percentiles=np.percentile(correction[a],[0,50,100]).tolist(),
        correction_context_m_range=[float(correction.min()),float(correction.max())],
        minimum_analysis_height_m=float(result[a].min()),reference_ids=list(reference_ids),
        clearance_m=float(clearance_m),numerical_boundary_requalification_required=True,
        actual_drainage_qualified=False,relative_elevations_exact=False,
        explanation='Adds one broad plane; retains second differences, not absolute relief between distant points. No clipping or frame-shaped taper.')
'''
t=s+addition
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t)
assert all(after[k]==v for k,v in before.items())
ast.parse(t)
(p/'l3_plains_stage_v81.py').write_text(t,encoding='utf-8',newline='\n')
print('F81 installed; every inherited function unchanged; new receiving preparation opt-in')
