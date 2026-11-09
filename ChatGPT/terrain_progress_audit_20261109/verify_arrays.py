"""Bounded independent saved-array arithmetic, no terrain writes or fitting.
REUSE CHECK: existing attempt-6/7 readback reports and inspect_evidence.py provide
paths and geometry. This verifier independently evaluates their saved constraints,
common physical support and gradients rather than replaying a terrain producer.
"""
from pathlib import Path
import json
import numpy as np
OUT=Path(__file__).parent
ROOT=OUT.parents[1]
B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def arr(p):
    with np.load(p,allow_pickle=False) as f: return {k:f[k] for k in f.files}
a=arr(B/'receiving_join_fit_20261108_r5/fitted.npz')
g=arr(B/'receiving_join_sampling_20261108_r2/target_guidance.npz')
c=arr(B/'receiving_join_constraints_20261108_r2/constraint_proof.npz')
r=arr(B/'receiving_join_fit_20261108_r5/raw_routing.npz')
q=arr(B/'receiving_join_fit_readback_20261108/comparisons.npz')
inp=read(B/'receiving_join_fit_20261108_r5/INPUTS.json')
z=a['height_m'];v=a['valid'];flat=z.ravel();ed=c['edges'];drop=flat[ed[:,0]]-flat[ed[:,1]]
spacing={}
for axis in [0,1]:
    dist=np.linalg.norm(np.diff(g['target_xy_m'],axis=axis),axis=2)
    spacing[str(axis)]=[float(dist.min()),float(np.median(dist)),float(dist.max())]
term=np.flatnonzero(v.ravel()&(r['receivers'].ravel()<0)&~r['edge'].ravel())
res={'shape':list(z.shape),'valid_cells':int(v.sum()),'retained_spacing_range_m_by_axis':spacing,
     'constraint_edges':len(ed),'constraint_violations':int(np.sum(drop<c['minimum_drop_m']-1e-7)),
     'minimum_course_drop_m':float(drop.min()),'anchor_exact':bool(z[tuple(inp['anchor_yx'])]==inp['anchor_height_m']),
     'fixed_cells':int(a['authored_fixed'].sum()),'internal_raw_terminals':len(term),
     'comparison_array_exact':bool(np.array_equal(z,q['fitted'],equal_nan=True)),
     'spill_max_m':float(np.max(q['spill_depth_m'][v])),
     'below_spill_cells':int(np.sum(v&(q['spill_depth_m']>1e-7)))}
res['reference_gradients']=[]
for name in [k[:-7] for k in q if k.endswith('_source')]:
    s=q[name+'_source'];m=q[name+'_owner']&v
    sx=np.diff(s,axis=1);sy=np.diff(s,axis=0)
    fx=np.diff(z,axis=1);fy=np.diff(z,axis=0)
    mx=m[:,:-1]&m[:,1:]&np.isfinite(sx);my=m[:-1]&m[1:]&np.isfinite(sy)
    sd=np.r_[sx[mx],sy[my]];fd=np.r_[fx[mx],fy[my]]
    res['reference_gradients'].append({'id':name,'cells':int(m.sum()),'rms_ratio':float(np.linalg.norm(fd)/np.linalg.norm(sd)),'correlation':float(np.corrcoef(sd,fd)[0,1])})
old=arr(B/'production_connected_fit_20261107/fitted.npz')
oldg=arr(B/'production_connected_sampling_20261107/target_guidance.npz')
oldin=read(B/'production_connected_fit_20261107/INPUTS.json')
nw=inp['window_yxyx'];ow=oldin['window_yxyx'];win=[max(nw[0],ow[0]),min(nw[1],ow[1]),max(nw[2],ow[2]),min(nw[3],ow[3])]
def cut(w): return (slice(win[0]-w[0],win[1]-w[0]),slice(win[2]-w[2],win[3]-w[2]))
nc,oc=cut(nw),cut(ow);common=v[nc]&old['valid'][oc]
res['matched_comparison']={'old_window':ow,'new_window':nw,'common_window':win,'common_cells':int(common.sum()),'coordinates_exact':bool(np.array_equal(g['target_xy_m'][nc],oldg['target_xy_m'][oc])),'height_change_rms_m':float(np.sqrt(np.mean((z[nc][common]-old['height_m'][oc][common])**2)))}
oldcomp=B/'production_connected_fit_readback_20261107/comparisons.npz'
if oldcomp.exists():
    ocmp=arr(oldcomp)
    od=ocmp['spill_depth_m'][oc][common];nd=q['spill_depth_m'][nc][common]
    res['matched_comparison'].update(old_below_spill=int((od>1e-7).sum()),new_below_spill=int((nd>1e-7).sum()),old_max_spill_m=float(od.max()),new_max_spill_m=float(nd.max()),limitation='Same cells, but spill depths use each full window boundary; new arrangement differs, not a single-variable causal experiment.')
(OUT/'independent_array_checks.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res,indent=2))
