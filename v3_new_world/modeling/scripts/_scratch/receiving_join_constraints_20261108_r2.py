"""Course topology and height feasibility on the receiving-aware window (prefit, r2).
r2: the r1 witness carried the seed height at the authored anchor (308.194 m)
while the fit holds the authored 308.086 m, so v126 refused the registration.
r2 builds the witness input exactly as the fit builds its base: seed-filled
with the authored anchor height. r1 is the retained failed attempt.
REUSE CHECK: the same F121 register/witness pair the 7 Nov r2 diagnosis used,
now PREFIT on the r2 receiving-aware sampling: the witness derives from the
registered seed guidance (numerical feasibility input, never terrain), since
no fitted surface exists for attempt 7 yet. No terrain solve, no adoption.
Spec: ChatGPT/world_model/LP_RECEIVING_JOIN_SPEC_2026-11-08.md step 2.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_join_constraints_20261108_r2';work=ev/'_w_rjc_20261108_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106']
 assert plan['connected_adaptation']['fitted_detail_review']['approved'] and ledger['candidate_attempts_used']==6
 rc=plan['connected_adaptation']['receiving_correction'];assert rc['review']['approved'] and rc['review_reconfirmed_20261108']['author_reply']=='Yes, continue'
 assert plan['allowance_replacement_20261108']['status']=='APPROVED_REPLACEMENT_ACTIVE'
 import l3_plains_stage_v121 as F
 import cearoi_s12_sheet_geom_v3 as G
 src=ev/'receiving_join_sampling_20261108_r2';proposal=ev/'production_receiving_arrangement_20261107'
 sr_read=read(src/'READBACK.json');inp=read(src/'INPUTS.json');comp=read(proposal/'COMPOSITION.json')
 assert sha(src/'target_guidance.npz')==sr_read['payload_sha256']
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 with np.load(proposal/'branch_graph.npz') as f:source_receiver=f['receivers']
 save('INPUTS.json',dict(sampling_sha256=sha(src/'READBACK.json'),source_guidance_sha256=sha(src/'target_guidance.npz'),source_graph_sha256=sha(proposal/'branch_graph.npz'),producer_sha256=sha(F.__file__),scope='Read-only prefit topology/feasibility on the receiving-aware window; witness from registered seed guidance; no terrain solve or fixed source-river adoption',terrain_attempts=0,layouts=0))
 t=time.perf_counter();r,selected,registration=F.register_earth_course_graph(d['graph_yx'],source_receiver,d['valid'],comp['terminal_index']);save('REGISTRATION.json',registration)
 anchor=tuple(inp['anchor_yx']);assert r[anchor]==-1 and selected[anchor]
 zin=np.where(d['valid'],d['seed'],d['baseline_m']).astype(float);zin[anchor]=read(src/'INPUTS.json')['anchor_height_m'];assert np.isfinite(zin).all()
 witness,edges,drops,proof=F.prescribed_forest_witness(zin,zin,d['valid'],selected&~d['authored_fixed'],r)
 assert witness is not None and witness[anchor]==zin[anchor];save('FEASIBILITY.json',proof)
 y0,y1,x0,x1=inp['window_yxyx'];sr=read(ev/'production_single_support_20261103/READBACK.json');metric=G.sheet_geom('lp',frame=sr['frame']).geom_grid(np.arange(y0,y1),np.arange(x0,x1))
 step=float(np.sqrt(np.median(metric['area_km2'][d['valid']])))*1000;distance=ndimage.distance_transform_edt(d['valid'],sampling=step)
 ports=[];ids=np.flatnonzero(selected);h,w=zin.shape
 for i in ids:
  y,x=divmod(int(i),w)
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   a,b=y+dy,x+dx
   if 0<=a<h and 0<=b<w and d['valid'][a,b] and not selected[a,b]:ports.append((int(i),a*w+b))
 ports=np.asarray(ports,np.int64).reshape(-1,2);escape=ports[zin.ravel()[ports[:,1]]<zin.ravel()[ports[:,0]]]
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:course_yx=np.rint(f['target_local_yx']).astype(int)
 on_course=int(selected[course_yx[:,0],course_yx[:,1]].sum())
 delta=witness-zin;payload=pack('constraint_proof.npz',dict(receiver=r,selected=selected,witness_m=witness,edges=edges,minimum_drop_m=drops,bank_contacts=ports))
 report=dict(status='PREFIT_COURSE_FEASIBILITY_RECEIVING_WINDOW_BANKS_UNQUALIFIED',payload_sha256=payload,registration=registration,proof=proof,source_guidance_cells=int(selected.sum()),receiving_course_nodes_selected=on_course,receiving_course_nodes_total=int(len(course_yx)),all_observed_cells=int(d['valid'].sum()),minimum_observed_context_clearance_m=float(distance[selected].min()),bank_contact_edges=len(ports),currently_lower_noncourse_contacts=len(escape),witness_change_range_m=[float(delta[d['valid']].min()),float(delta[d['valid']].max())],witness_changed_cells=int(np.count_nonzero(delta)),near_epsilon_edges=int(np.sum((witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]])<.001)),elapsed_seconds=time.perf_counter()-t,terrain_attempts=0,layouts=0,limitations=['Feasible source-course inequalities do not certify natural longitudinal shapes or actual D8/Dinf destinations.','Selected tree is a source proposal, not authored fixed river geography.','Seed-based witness is a numerical feasibility certificate, never a bed or terrain.','Unselected context is not assigned to the local anchor; its complete receiving terrain remains unqualified.'])
 save('READBACK.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ('registration','proof')}),flush=True)
