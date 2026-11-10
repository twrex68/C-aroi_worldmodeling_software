"""Attempt 7 (r5): the diagnosed retry on the receiving-aware window (unit 1).
r5: r3 (weight 10) and r4 (weight 1) both stalled at clarabel AlmostSolved on
the full-window all-rows QP (38,075 rows at once; primal ~2e-17, dual ~2e-9).
The four-case crop diagnostic solves cleanly with and without the profile in
both modes, locating the stall in the full-window all-rows formulation, so r5
uses the qualified constraint-generation mode (violated rows per round), the
same solver, tolerances, constraints, profile and weight as r4 otherwise.
If r5 also stalls, this line stops and the causal findings are the product.
r4: r3 reached the clarabel backend and stalled at AlmostSolved (primal 2e-17,
dual 5e-10, 35 iterations, 21 s) with the probe-preferred weight 10: the heavy
profile block conditions the QP poorly against unit gradient terms. With the
course inequalities carrying the descent, the weight only sets guide adherence,
so r4 selects the commensurate 1.0 (probe: course RMS 1.23 m, one node above
the start before constraints). r3 is the retained solver-stall failure; no
fitted surface was produced by it and no candidate output was consumed.
r3: r2 was refused prelaunch because the r1 constraint witness carried the seed
height at the authored anchor; r3 binds the corrected constraints r2. r1/r2 are
retained prelaunch failures; no solve ran and no terrain attempt was consumed.
r2: r1 was refused prelaunch by v126 (AMG is an unconstrained-only option;
the constrained path owns its linear solver). The preconditioner argument is
removed; nothing else changes. r1 is the retained prelaunch failure.
REUSE CHECK: the attempt-6 fit pattern with v126's qualified join equations;
the r2 receiving-aware sampling; the prefit course constraints; the accepted
soft profile carried at the probe-selected weight. Closes attempt 6's diagnosed
causes (unit weights, no course constraints, no receiving carry). Saved output
is unreleased evidence pending independent checks and the author's field review.
Spec: ChatGPT/world_model/LP_RECEIVING_JOIN_SPEC_2026-11-08.md step 4.
"""
from pathlib import Path
import os,json,hashlib,time,sys,traceback,contextlib
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'receiving_join_sampling_20261108_r2';out=ev/'receiving_join_fit_20261108_r5';work=ev/'_w_rjf_20261108_r5';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(out/name) as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in data.items())
 return sha(out/name)
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v126 as F
 import l3_source_support_v26 as S
 import cearoi_s12_sheet_geom_v3 as G
 assert sha(F.__file__)=='60d8afd696b50c960a3643e1af8c35ae5d25a03893545ba41742278307ea5851','v126 identity differs from the qualified join equations'
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106']
 assert ledger['candidate_attempts_used']==6 and plan['connected_adaptation']['author_review']['approved']
 rc=plan['connected_adaptation']['receiving_correction'];assert rc['review']['approved'] and rc['review_reconfirmed_20261108']['author_reply']=='Yes, continue'
 allow=plan['allowance_replacement_20261108'];assert allow['status']=='APPROVED_REPLACEMENT_ACTIVE' and allow['terrain_attempts_remaining']>=1
 r=read(src/'READBACK.json');inp=read(src/'INPUTS.json');assert sha(src/'target_guidance.npz')==r['payload_sha256'] and r['all_required_source_nodes_supported'] and r['receiving_anchor_supported']
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 valid=d['valid'];held=d['authored_fixed']|~valid;anchor=tuple(inp['anchor_yx']);assert valid[anchor] and d['authored_fixed'].sum()==1
 base=d['baseline_m'].astype(float);base[valid]=d['seed'][valid];base[anchor]=inp['anchor_height_m'];gx=d['east_difference_m'];gy=d['south_difference_m']
 cq=ev/'receiving_join_constraints_20261108_r2';cr=read(cq/'READBACK.json');assert sha(cq/'constraint_proof.npz')==cr['payload_sha256']
 with np.load(cq/'constraint_proof.npz') as f:edges=f['edges'];drops=f['minimum_drop_m'];witness=f['witness_m'];selected=f['selected']
 probe=ev/'receiving_join_weight_probe_20261108_r2';pr=read(probe/'READBACK.json')
 # With the course inequalities enforcing descent, the probe's reversal counts
 # no longer discriminate; the weight sets guide adherence and QP conditioning.
 # r3's stall at weight 10 selects the commensurate candidate instead.
 chosen=next(c for c in pr['candidates'] if c['profile_weight']==1.0)
 assert chosen['course_rms_to_guide_m']<2.0 and chosen['course_nodes_above_start']<=1,'probe record changed'
 profile_weight_value=float(chosen['profile_weight'])
 pp=ev/'connected_soft_profile_20261107_r2/profile_guidance.npz';assert sha(pp)==rc['bank_water_qualification']['profile_payload_sha256']
 with np.load(pp) as f:soft=f['receiving_soft_m'];pwin=f['window_yxyx']
 assert list(map(int,pwin))==list(inp['window_yxyx'])
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:course_yx=np.rint(f['target_local_yx']).astype(int)
 assert (course_yx[0]==list(anchor)).all() and valid[course_yx[:,0],course_yx[:,1]].all()
 PG=np.zeros_like(base);PW=np.zeros_like(base);PG[course_yx[:,0],course_yx[:,1]]=soft;PW[course_yx[:,0],course_yx[:,1]]=profile_weight_value
 tol=min(1e-7,float(drops[drops>0].min())/4 if (drops>0).any() else 1e-7)
 save('INPUTS.json',dict(sampling_sha256=sha(src/'READBACK.json'),guidance_sha256=r['payload_sha256'],constraints_sha256=cr['payload_sha256'],probe_sha256=sha(probe/'READBACK.json'),profile_sha256=sha(pp),producer_sha256=sha(F.__file__),window_yxyx=inp['window_yxyx'],anchor_yx=list(anchor),anchor_height_m=inp['anchor_height_m'],valid_cells=int(valid.sum()),fixed_geographic_cells=1,profile_weight=profile_weight_value,profile_cells=int((PW>0).sum()),constraint_edges=int(len(edges)),constraint_tol_m=tol,terrain_attempt=7,physical_steps=0,outer_boundary='open observation extent, not fixed authored terrain or a qualified receiving bank'))
 events=[]
 def observe(e):
  arrays={k:v for k,v in e.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in e.items() if k not in arrays};events.append(brief)
  if arrays:brief['payload_sha256']=pack('iterate_%02d.npz'%len(events),arrays)
  save('event_%02d.json'%len(events),brief);print(json.dumps(brief),flush=True)
 states=[]
 def checkpoint(state):
  states.append(state);np.savez(work/('constraint_state_%02d.npz'%len(states)),**{k:v for k,v in state.items() if isinstance(v,np.ndarray)});print('constraint checkpoint',len(states),flush=True)
 start=time.perf_counter()
 z,report=F.join_earth_gradients(base,valid,held,gx,gy,np.ones_like(gx),np.ones_like(gy),
  drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
  constraint_tol_m=tol,constraint_quadratic_solver='clarabel',constraint_generation=True,
  constraint_checkpoint=checkpoint,constraint_solver_time_limit_s=1800.,
  profile_guide_m=PG,profile_weight=PW,gradient_observer=observe)
 fit_seconds=time.perf_counter()-start
 assert np.array_equal(z[held],base[held]) and z[anchor]==inp['anchor_height_m']
 flat=z.ravel();assert np.all(flat[edges[:,0]]>flat[edges[:,1]]),'course constraint violated in saved result'
 payload=pack('fitted.npz',dict(height_m=z,valid=valid,authored_fixed=d['authored_fixed'],source_owner=d['owner']))
 save('FIT.json',dict(**report,payload_sha256=payload,fit_seconds=fit_seconds))
 # Independent raw-routing diagnostics, exactly the attempt-6 pattern.
 y0,y1,x0,x1=inp['window_yxyx'];sr=read(ev/'production_single_support_20261103/READBACK.json');metric=G.sheet_geom('lp',frame=sr['frame']).geom_grid(np.arange(y0,y1),np.arange(x0,x1))
 raw=S.raw_drainage_transfer(z,valid,metric);receivers=raw['receivers'];terminals=np.flatnonzero(valid.ravel()&(receivers.ravel()<0));edge=raw['edge'].ravel();internal=terminals[~edge[terminals]];dest=raw['terminals'];pitmask=valid&np.isin(dest,internal)
 route_sha=pack('raw_routing.npz',raw)
 # Course fidelity and texture against the accepted-detail baseline metric.
 zc=z[course_yx[:,0],course_yx[:,1]];gdrop=np.diff(soft);fdrop=np.diff(zc)
 course_reversed=int(np.sum((gdrop<0)&(fdrop>=0)));course_above_anchor=int(np.sum(zc>z[anchor]));course_rms=float(np.sqrt(np.mean((zc-soft)**2)))
 texture=valid&~selected&~d['authored_fixed'];texture[course_yx[:,0],course_yx[:,1]]=False
 sgx=np.diff(base,axis=1);fgx=np.diff(z,axis=1);mx=texture[:,:-1]&texture[:,1:]&np.isfinite(sgx)
 sgy=np.diff(base,axis=0);fgy=np.diff(z,axis=0);my=texture[:-1]&texture[1:]&np.isfinite(sgy)
 srel=np.r_[sgx[mx],sgy[my]];frel=np.r_[fgx[mx],fgy[my]]
 relief_ratio=float(np.sqrt(np.mean(frel**2))/np.sqrt(np.mean(srel**2)));grad_corr=float(np.corrcoef(srel,frel)[0,1])
 save('READBACK.json',dict(status='FITTED_RETRY_REQUIRES_INDEPENDENT_CHECKS',payload_sha256=payload,routing_sha256=route_sha,fit_seconds=fit_seconds,valid_cells=int(valid.sum()),raw_internal_terminals=len(internal),cells_draining_to_internal_terminals=int(pitmask.sum()),raw_boundary_terminals=int(edge[terminals].sum()),course_guide_descents_reversed=course_reversed,course_nodes_above_anchor=course_above_anchor,course_rms_to_guide_m=course_rms,off_course_relief_ratio=relief_ratio,off_course_gradient_correlation=grad_corr,accepted_detail_baseline=dict(off_course_relief_ratio=0.4211358834397468,off_course_gradient_correlation=0.4344875231726606,source='attempt 6 fitted detail, author-accepted 7 Nov, same metric'),anchor_height_preserved=True,anchor_raw_receiver=int(receivers[anchor]),terrain_attempt=7,layouts=0,physical_steps=0,limitations=['Open source context is not a complete production receiving extent.','Constrained course descent is numerical feasibility, not accepted hydrology or named water bodies.','Natural joins, connected detail and recognizable repetition still require independent saved-output checks and the author field review.','No pit fill, physical erosion, final terrain release or regional rollout.']))
 print('fit seconds',fit_seconds,'internal terminals',len(internal),'course reversed',course_reversed,'relief ratio',relief_ratio,flush=True)
