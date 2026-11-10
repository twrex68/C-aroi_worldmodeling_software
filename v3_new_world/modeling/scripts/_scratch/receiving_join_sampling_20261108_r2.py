"""Register the ACCEPTED receiving-aware arrangement as actual Cëaroi guidance (r2).
r2: the receiving window exposes a censored support fringe that the attempt-6
window never had. 21 required-domain cells (two owner-0 clusters at the window
edges, off-course, non-authored, 230 cells from the anchor) receive no source
observation. Recorded policy: absent support is UNKNOWN, never extrapolated and
never silently passed. r2 demotes exactly those cells from the required domain,
records them in the payload, and keeps the full-support gate on what remains.
r1 is the retained failed attempt.
REUSE CHECK: byte-faithful derivation of production_connected_sampling_20261107
re-pointed at production_receiving_arrangement_20261107 (author-accepted 7 Nov,
reconfirmed 8 Nov); same v120 sampler pinned to attempt 6's recorded identity.
No scalar fit, no Earth-gap reconstruction, no erosion, no terrain attempt.
Spec: ChatGPT/world_model/LP_RECEIVING_JOIN_SPEC_2026-11-08.md step 1.
"""
from pathlib import Path
import os,json,hashlib,time,sys,traceback,contextlib
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
src=ev/'production_receiving_arrangement_20261107';out=ev/'receiving_join_sampling_20261108_r2';work=ev/'_w_rjs_20261108_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
 start=time.perf_counter();ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106'];assert plan['connected_adaptation']['author_review']['approved'] and not plan['earth_gap_resumption_allowed']
 rc=plan['connected_adaptation']['receiving_correction'];assert rc['review']['approved'] and rc['review_reconfirmed_20261108']['author_reply']=='Yes, continue'
 assert plan['allowance_replacement_20261108']['status']=='APPROVED_REPLACEMENT_ACTIVE'
 import l3_plains_stage_v120 as F
 import cearoi_s12_sheet_geom_v3 as G
 assert sha(F.__file__)==read(ev/'production_connected_fit_20261107/INPUTS.json')['producer_sha256'],'sampler identity differs from attempt 6'
 r=read(src/'READBACK.json');inp=read(src/'INPUTS.json');comp=read(src/'COMPOSITION.json')
 for name,key in (('observed_guidance.npz','field_sha256'),('branch_graph.npz','graph_sha256'),('target_registration.npz','target_registration_sha256')):assert sha(src/name)==r[key]
 assert r['field_sha256']=='7b63eb0ec7cb655b07abdf2867437425a3a4e0abcdef398112c00451e956c9a2','accepted arrangement field identity changed'
 with np.load(src/'observed_guidance.npz') as f:field={k:f[k] for k in f.files}
 with np.load(src/'target_registration.npz') as f:graph_yx=f['graph_yx'];y0,y1,x0,x1=map(int,f['target_bbox_yxyx'])
 support=ev/'production_single_support_20261103';sr=read(support/'READBACK.json');assert sha(support/'read_support.npz')==inp['control_sha256']
 with np.load(support/'read_support.npz') as f:base=f['baseline_m'][y0:y1,x0:x1].copy()
 with np.load(plan['fitting_support_review']['surface']) as f:allowed=f['adaptation_allowed'][y0:y1,x0:x1].copy();fixed=f['authored_fixed'][y0:y1,x0:x1].copy()
 assert sha(plan['fitting_support_review']['surface'])==inp['support_sha256'] and fixed.sum()==1 and (allowed|fixed).all()
 geom=G.sheet_geom('lp',frame=sr['frame']);H=sr['frame']['H'];lat,_=geom.latlon(np.arange(H),np.zeros(H));dy,dx=geom.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000;dx=np.broadcast_to(dx,lat.shape)*1000
 ay,ax=inp['anchor_yx'];yy,xx=np.meshgrid(np.arange(y0-2,y1+2),np.arange(x0-2,x1+2),indexing='ij');local=np.stack(((yy-ay)*dy/25.,(xx-ax)*dx[yy]/25.),-1);xy=local[...,::-1]*np.array([25.,-25.])
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 banks=[]
 for e in inp['references']:
  for k in ('grid','binding'):assert sha(e[k])==e[k+'_sha256']
  with np.load(e['grid']) as f:z=f['height_m']
  with np.load(e['binding']) as f:eligible=f['eligible']
  banks.append(dict(id=e['id'],height_m=z,eligible=eligible,nonterrain_surface_mask=water.get(e['id']+'_mapped_water',np.zeros(z.shape,bool)),step_m=25.))
 save('INPUTS.json',dict(source_readback_sha256=sha(src/'READBACK.json'),accepted_plate_sha256=rc['review']['plate_sha256'],reconfirmed_utc=rc['review_reconfirmed_20261108']['approved_utc'],window_yxyx=[y0,y1,x0,x1],control_sha256=inp['control_sha256'],support_sha256=inp['support_sha256'],producer_sha256=sha(F.__file__),anchor_yx=[ay-y0,ax-x0],anchor_height_m=inp['anchor_height_m'],terrain_attempts=0,source_geometry='the accepted receiving-aware arrangement; actual source26 grid cell means'))
 def observe(record,values):
  record['payload_sha256']=pack('source_%02d.npz'%record['unit_id'],dict(sampled_m=values));save('source_%02d.json'%record['unit_id'],record);print('source',record['reference_id'],'seconds',time.perf_counter()-start,flush=True)
 arrays,report=F.sample_connected_earth_guidance(banks,comp,field,xy,local,observer=observe)
 assert arrays['valid'].shape==base.shape
 unsupported=arrays['required']&~arrays['valid'];demoted=int(unsupported.sum())
 assert demoted<=32,'unsupported fringe exceeds the recorded bound'
 assert not (unsupported&fixed).any() and not unsupported[ay-y0,ax-x0],'support hole touches an obligation'
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:course_yx=np.rint(f['target_local_yx']).astype(int)
 assert not unsupported[course_yx[:,0],course_yx[:,1]].any(),'receiving course cell lost support'
 assert (arrays['owner'][unsupported]==0).all(),'owned cell without observation'
 arrays['required']=arrays['required']&~unsupported
 payload=pack('target_guidance.npz',dict(**arrays,demoted_unsupported=unsupported,baseline_m=base,authored_fixed=fixed,adaptation_allowed=allowed,target_xy_m=xy[2:-2,2:-2],graph_yx=graph_yx-[y0,x0]))
 valid=arrays['valid'];owner=arrays['owner'];seed=arrays['seed'];gx=arrays['east_difference_m'];gy=arrays['south_difference_m'];contacts=[]
 for a,b,oa,ob,g in ((seed[:,:-1],seed[:,1:],owner[:,:-1],owner[:,1:],gx),(seed[:-1],seed[1:],owner[:-1],owner[1:],gy)):
  mask=(oa>0)&(ob>0)&(oa!=ob);contacts.extend((b-a-g)[mask].tolist())
 curl=gx[:-1]+gy[:,1:]-gx[1:]-gy[:,:-1];finite=np.isfinite(curl)
 nodes=np.rint(graph_yx-[y0,x0]).astype(int);nodeok=valid[nodes[:,0],nodes[:,1]];receiving=valid[ay-y0,ax-x0]
 rows=[]
 for u in comp['units']:
  uid=u['unit_id'];mask=owner==uid;mx=mask[:,:-1]&mask[:,1:];my=mask[:-1]&mask[1:];diff=np.r_[gx[mx],gy[my]]
  rows.append(dict(id=u['reference_id'],owned_cells=int(mask.sum()),connected_owned_components=int(ndimage.label(mask,np.ones((3,3),bool))[1]),within_source_difference_rms_m=float(np.sqrt(np.mean(diff**2)))))
 accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 report.update(status='RECEIVING_AWARE_GUIDANCE_REGISTERED_PREFIT_CHECKS',payload_sha256=payload,demoted_required_cells=demoted,demotion_policy='absent support is unknown at zero weight, never extrapolated; demoted cells are recorded in the payload',all_required_source_nodes_supported=bool(nodeok.all()),unsupported_source_nodes=int((~nodeok).sum()),receiving_anchor_supported=bool(receiving),connected_context_components=int(ndimage.label(valid,np.ones((3,3),bool))[1]),contact_edges=len(contacts),raw_contact_height_residual_quantiles_m=np.quantile(contacts,[0,.05,.5,.95,1]).tolist(),guidance_curl_rms_m=float(np.sqrt(np.mean(curl[finite]**2))),references_detail=rows,accepted_pilot_and_anchor_unchanged=True,elapsed_seconds=time.perf_counter()-start,terrain_attempts=0,layouts=0)
 save('READBACK.json',report);print(json.dumps({k:v for k,v in report.items() if k!='references'}),flush=True)
 assert int((arrays['required']&~arrays['valid']).sum())==0 and report['unsupported_cells']==demoted and nodeok.all() and receiving,'Source/support admission failed before terrain'
