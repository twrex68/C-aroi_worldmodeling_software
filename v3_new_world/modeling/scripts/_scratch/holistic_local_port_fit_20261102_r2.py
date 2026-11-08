"""Local multiport/source-gradient feasibility, not accepted terrain.
REUSE CHECK: F88 _earth_basin_spill_tree/prescribed_forest_witness and the
installed constrained gradient fitter. Unlike rejected full-frame MST, use
only local same-terminal fixed continuations, retaining all analysis cells.
Accepted lateral section span defines the initial support check; no new
erosion law, parameter sweep, copied cross-section or numeric tolerance.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_local_port_fit_20261102_r2';work=ev/'_w_hlpf_20261102_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_plains_stage_v88 as F
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');br=read(ev/'holistic_local_breach_diagnostic_20261102/READBACK.json')
  assert sha(ev/'holistic_local_breach_diagnostic_20261102/diagnostic_surface.npz')==br['payload_sha256']
  with np.load(ev/'holistic_local_breach_diagnostic_20261102/diagnostic_surface.npz') as d:base=d['height_m']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:desired=d['aligned_m']
  with np.load(ev/'holistic_capture_screen_20261102/support.npz') as d:bad=d['bad'];good=d['good'];receivers=d['receivers']
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['lateral_guidance_review']['status']=='AUTHOR_ACCEPTED'
  sections=ev/'valley_section_review_20261102_r2/sections.npz';assert sha(sections)==ledger['lateral_guidance_review']['sections_sha256']
  with np.load(sections) as d:span=max(float(np.ptp(d[k])) for k in d.files if k.endswith('_offset_m'))
  free=ndimage.distance_transform_edt(~bad)*25<=span;free[[0,-1]]=False;free[:,[0,-1]]=False
  h,w=base.shape;anchor=np.ravel_multi_index(ar['anchor_yx'],base.shape);rf=receivers.ravel();ff=free.ravel()
  ends=np.arange(base.size,dtype=np.int32);linked=np.flatnonzero((rf>=0)&~ff);ends[linked]=rf[linked]
  for _ in range(base.size.bit_length()+1):
   nxt=ends[ends]
   if np.array_equal(nxt,ends):break
   ends=nxt
  else:raise ValueError('Fixed continuation cycle')
  ids=np.flatnonzero(ff);lookup=np.full(base.size,-1,np.int32);lookup[ids]=np.arange(len(ids));yy,xx=np.divmod(ids,w);pairs=[];ports=[]
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   p=ids;q=p+dy*w+dx;move=ff[q]
   if (dy>0 or dy==0 and dx>0) and move.any():pairs.append((p[move],q[move],dy,dx))
   take=~move&(ends[q]==anchor)
   if take.any():ports.append(np.column_stack((p[take],q[take])))
  if not ports:raise ValueError('No local verified fixed continuation')
  ports=np.concatenate(ports);geom=G.sheet_geom('lp',frame=ar['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
  parent,tree=F._earth_basin_spill_tree(desired,free,metric,ids,lookup,0,pairs,ports=ports,fixed_base=base)
  combined=receivers.copy();combined.ravel()[ids]=parent
  witness,edges,drops,proof=F.prescribed_forest_witness(base,desired,np.ones(base.shape,bool),free,combined)
  report=dict(status='LOCAL_FEASIBILITY_ONLY',source_sha256=ar['payload_sha256'],diagnostic_sha256=br['payload_sha256'],section_sha256=sha(sections),search_support_m=span,free_cells=int(free.sum()),ports=len(ports),tree=tree,proof=proof,layouts=0,terrain_attempts=0)
  save('PREFLIGHT.json',report)
  if witness is None:raise ValueError('Local receiving fit requires more open context: '+str(proof))
  y0,y1=int(yy.min()-1),int(yy.max()+2);x0,x1=int(xx.min()-1),int(xx.max()+2);sl=np.s_[y0:y1,x0:x1];bh,bw=base[sl].shape
  ep=np.column_stack(((edges[:,0]//w-y0)*bw+edges[:,0]%w-x0,(edges[:,1]//w-y0)*bw+edges[:,1]%w-x0));assert ep.min()>=0 and ep.max()<bh*bw
  history=[]
  def observe(event):
   history.append(event);arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays}
   if arrays:
    name='solver_%02d.npz'%len(history)
    with (out/name).open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    brief['arrays']=name
   save('solver_%02d.json'%len(history),brief);print(str(brief),flush=True)
  with (out/'fit_inputs.npz').open('xb') as f:np.savez_compressed(f,base_m=base[sl],desired_m=desired[sl],free=free[sl],edges=ep,drops=drops,witness_m=witness[sl],bbox_yxyx=np.array([y0,y1,x0,x1]));f.flush();os.fsync(f.fileno())
  fitted,fit=F.join_earth_gradients(base[sl],np.ones((bh,bw),bool),~free[sl],np.diff(desired[sl],axis=1),np.diff(desired[sl],axis=0),np.ones((bh,bw-1)),np.ones((bh-1,bw)),drainage_edges=ep,minimum_drop_m=drops,drainage_witness_m=witness[sl],constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=120.,constraint_observer=observe)
  result=base.copy();result[sl]=fitted;raw=S.raw_drainage_transfer(result,np.ones(base.shape,bool),metric)
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:analysis=d['analysis']
  with (out/'diagnostic_surface.npz').open('xb') as f:np.savez_compressed(f,height_m=result,changed_support=free);f.flush();os.fsync(f.fileno())
  report.update(status='LOCAL_PORT_FIT_REQUIRES_INDEPENDENT_READBACK',payload_sha256=sha(out/'diagnostic_surface.npz'),fit=fit,analysis_cells=int(analysis.sum()),raw_analysis_at_anchor=int(np.sum(raw['terminals'][analysis]==anchor)),bad_analysis_at_anchor=int(np.sum(raw['terminals'][bad]==anchor)),maximum_correction_m=float(np.max(abs(result-base))),limitations=['Outside local support retains the unqualified narrow-breach diagnostic.','No acceptance from a prescribed downhill graph; full saved-field and lateral checks remain.'])
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
