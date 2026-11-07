"""REUSE CHECK: extend F75's F74 distinct geographic neighborhood placement.
Retained source IDs/transforms continue across an approved neighboring domain;
the existing sampler, source-reuse search and gradient join stay in one line.
Default behavior is unchanged and checked against the saved F74 full fixture.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v75.py').read_text(encoding='utf-8')
start=s.index('def prepare_distinct_earth_target_neighbourhoods(');prefix=s[:start];body=s[start:]
def change(a,b):
 global body
 assert body.count(a)==1,a[:70]
 body=body.replace(a,b)
change('north_step_m, primary_centres_yx, feature_key):','north_step_m, primary_centres_yx, feature_key, retained=None, regional_bed_m=None):')
change("    from scipy.signal import fftconvolve", """    # ALL terrain subclasses start/finish with 6-12 qualified fine GIS and
    # imagery comparisons. Retained placement is not novelty/transition approval.
    # Preserve accepted cores and original transforms; no fade to coarse terrain.
    prior_owner=None;domain=free
    if retained is not None:
        prior_owner=np.asarray(retained['context_owner'])
        prior_core=np.asarray(retained['core_owner'])
        bed=np.asarray(regional_bed_m)
        if prior_owner.shape!=base.shape or prior_core.shape!=base.shape or bed.shape!=base.shape:raise ValueError('Retained context registration')
        if np.any(free&(prior_core>0)):raise ValueError('Accepted cores must remain fixed')
        if not np.isfinite(bed).all():raise ValueError('Qualified regional bed required')
        domain=free|(prior_owner>0)
    from scipy.signal import fftconvolve""")
change('    for cy,cx in centres:add(cy,cx,True)',"""    retained_count=0
    if retained is None:
        for cy,cx in centres:add(cy,cx,True)
    else:
        import copy
        records=copy.deepcopy(retained['placements']);retained_count=len(records)
        if [r['unit_id'] for r in records]!=list(range(1,retained_count+1)):raise ValueError('Retained source identities')
        core_owner=prior_core.copy();coverage=prior_owner>0
        for record in records:
            y0,y1,x0,x1=record['bbox_yxyx'];coverage[y0:y1,x0:x1]|=free[y0:y1,x0:x1]
        if not np.array_equal(prior_owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Accepted core ownership')""")
change('    owner=np.zeros(base.shape,np.int16);best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)', '    owner=np.zeros(base.shape,np.int16) if retained is None else prior_owner.copy();best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)')
change('        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))', '        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))\n        if retained is not None:take&=prior_owner[sl]==0')
change('        overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)',"""        if retained is not None and uid<=retained_count:
            bi=int(record['bank_index']);quarter=int(record['quarter_turn']);oy,ox=record['source_window_yx']
            footprint=footprints[quarter]
            overlap_cells=int(np.sum((spatial[bi][oy:oy+sh,ox:ox+sw]>0)&footprint))
            cost=float(record['physical_slope_mismatch'])
        else:
            overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)""")
change("    if np.any(free&(owner==0)) or np.any(owner[~free]):raise ValueError('Missing or excessive source ownership')", "    if np.any(domain&(owner==0)) or np.any(owner[~domain]):raise ValueError('Missing or excessive source ownership')\n    if retained is not None and not np.array_equal(owner[prior_owner>0],prior_owner[prior_owner>0]):raise ValueError('Retained ownership changed')")
change("    gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]", """    gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    if retained is not None:
        # Accepted old gradients are already detailed: never add source relief
        # twice. Continue native-derived gradients on NEW/SHARED edges only.
        gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0)
        ex=domain[:,:-1]&domain[:,1:]&((prior_owner[:,:-1]==0)|(prior_owner[:,1:]==0))
        ey=domain[:-1]&domain[1:]&((prior_owner[:-1]==0)|(prior_owner[1:]==0))
        gx[ex]=(np.diff(bed.astype(float),axis=1)+.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]
        gy[ey]=(np.diff(bed.astype(float),axis=0)+.5*(differences[2,:-1]+differences[3,1:]))[ey]""")
change("        core_cells=int((core_owner>0).sum()),primary_cores=len(banks),unsupported_cells=0,", "        core_cells=int((core_owner>0).sum()),primary_cores=len(banks),unsupported_cells=0,\n        retained_placement_count=retained_count,context_domain_cells=int(domain.sum()),")
t=prefix+body
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={'prepare_distinct_earth_target_neighbourhoods'}
(p/'l3_plains_stage_v76.py').write_text(t,encoding='utf-8',newline='\n')
print('F76 opt-in retained source continuation installed; all other functions AST-exact')
