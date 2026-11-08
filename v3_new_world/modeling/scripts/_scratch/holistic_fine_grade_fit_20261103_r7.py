"""Couple local channel grades and retained GIS gradients in existing fitter.
Only algorithmic flat edges inside the approved fine catchment receive the
already-reviewed per-source course-mean guidance. Not a universal slope law.
No receiving-only edges outside this pilot are silently certified or edited.
ALL families require 6-12 fine GIS/imagery inputs and final morphology review.
"""
import os,json,hashlib,contextlib,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']); ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_fine_grade_fit_20261103_r7';work=ev/'_w_hfgf_20261103_r7';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,a):
 with (out/name).open('x') as f:json.dump(a,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,a):
 with (out/name).open('xb') as f:np.savez_compressed(f,**a);f.flush();os.fsync(f.fileno())
 return sha(out/name)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  # F92 already installed; r1 preserved. No outside wrong-destination banks in this complete catchment.
  import l3_plains_stage_v91 as parent
  import l3_plains_stage_v92 as F
  yy,xx=np.indices((7,9));b=30.-xx-yy*.01;free=np.zeros(b.shape,bool);free[2:5,2:7]=True;recv=np.arange(b.size).reshape(b.shape)+1;recv[:,-1]=-1;guards=np.array([[9+3,18+3]],int);valid=np.ones(b.shape,bool)
  a=parent.guarded_earth_forest_witness(b,b,valid,free,recv,guards);c=F.guarded_earth_forest_witness(b,b,valid,free,recv,guards)
  assert all(np.array_equal(a[i],c[i]) for i in range(3)) and a[3]==c[3]
  req=np.zeros(b.shape);req[3,3:6]=.2;wc,ec,dc,pc=F.guarded_earth_forest_witness(b,b,valid,free,recv,guards,req);assert wc is not None and pc['required_edge_drops_preserved']
  for p in np.flatnonzero(req):assert wc.ravel()[p]-wc.ravel()[recv.ravel()[p]]>=req.ravel()[p]
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['fine_catchment_scope_review']['status']=='AUTHOR_APPROVED'
  src=ev/'holistic_fine_grade_recover_20261103';assert sha(src/'diagnostic_surface.npz')==read(src/'READBACK.json')['payload_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:analysis=d['candidate_2']
  with np.load(ev/'holistic_sparse_capture_readback_20261102/routing.npz') as d:recv=d['raw_receivers'];good=d['dinf_good']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');ctx=read(Path(ar['source_directory'])/'CONTEXT.json')
  with np.load(Path(ar['source_directory'])/'source_context.npz') as d:owner=d['context_owner']
  with np.load(ev/'valley_section_review_20261102_r2/sections.npz') as d:span=max(float(np.ptp(d[k])) for k in d.files if k.endswith('_offset_m'))
  h,w=z.shape;metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));p=np.arange(z.size);q=np.maximum(recv.ravel(),0);dy=q//w-p//w;dx=q%w-p%w
  step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[recv.ravel()<0]=1.
  drops=z.ravel()-z.ravel()[q];flat=analysis.ravel()&(recv.ravel()>=0)&(drops>0)&(drops/step<=2e-6)
  # Active-profile closure: retain the original forest/objective and all earlier
  # physical requirements. Add newly artificial flat source nodes only.
  with np.load(ev/'holistic_fine_grade_recover_20261103/diagnostic_surface.npz') as d:current=d['height_m']
  with np.load(ev/'holistic_fine_grade_readback_20261103_r5/routing.npz') as d:actual=d['raw_receivers'].ravel()
  aq=np.maximum(actual,0);ady=aq//w-p//w;adx=aq%w-p%w
  astep=1000*np.hypot(ady*metric['gyy'].ravel()+adx*metric['gxy'].ravel(),ady*metric['gyx'].ravel()+adx*metric['gxx'].ravel());astep[actual<0]=1.
  adrop=current.ravel()-current.ravel()[aq]
  newly_flat=analysis.ravel()&(actual>=0)&(adrop>0)&(adrop/astep<=2e-6)
  flat[:]=False
  previous=read(ev/'holistic_fine_grade_fit_20261103_r4/PREFLIGHT.json');by0,by1,bx0,bx1=previous['bbox_yxyx']
  with np.load(ev/'holistic_fine_grade_fit_20261103_r4/fit_inputs.npz') as d:flat.reshape(z.shape)[by0:by1,bx0:bx1]|=d['required_m']>0
  previous_local=read(ev/'holistic_fine_grade_fit_20261103_r5/PREFLIGHT.json');ly0,ly1,lx0,lx1=previous_local['bbox_yxyx']
  with np.load(ev/'holistic_fine_grade_fit_20261103_r5/fit_inputs.npz') as d:flat.reshape(z.shape)[ly0:ly1,lx0:lx1]|=d['required_m']>0
  anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  connected=F._earth_receiver_path_union(recv.ravel(),np.flatnonzero(newly_flat),anchor)&analysis.ravel()
  flat|=connected
  guide=read(ev/'holistic_profile_scale_check_20261102/READBACK.json');byref={row['id']:row['mean_grade_m_per_km']/1000 for row in guide['references']};lookup=np.zeros(int(owner.max())+1)
  for row in ctx['placements']:lookup[row['unit_id']]=byref[row['reference_id']]
  assert (owner.ravel()[flat]>0).all();required=np.zeros(z.size);required[flat]=lookup[owner.ravel()[flat]]*step[flat]
  sy=float(np.mean(np.hypot(metric['gyy'],metric['gyx']))*1000);sx=float(np.mean(np.hypot(metric['gxy'],metric['gxx']))*1000)
  failed=read(ev/'holistic_fine_grade_fit_20261103_r6/PREFLIGHT.json');fy0,fy1,fx0,fx1=failed['bbox_yxyx'];fy,fx=divmod(failed['proof']['worst_fixed_node'],fx1-fx0)
  released_yx=[fy0+fy,fx0+fx];support_seed=connected.reshape(z.shape).copy();support_seed[tuple(released_yx)]=True
  free=ndimage.distance_transform_edt(~support_seed,sampling=(sy,sx))<=span;assert not free[[0,-1]].any() and not free[:,[0,-1]].any()
  ys,xs=np.nonzero(free);y0,y1,x0,x1=int(ys.min()-1),int(ys.max()+2),int(xs.min()-1),int(xs.max()+2);sl=np.s_[y0:y1,x0:x1];base=z[sl];fc=free[sl];bh,bw=base.shape
  rr=recv[sl];ry,rx=np.divmod(np.maximum(rr,0),w);inside=(rr>=0)&(ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1);rc=np.where(inside,(ry-y0)*bw+rx-x0,-1)
  ids=np.flatnonzero(fc);guards=[];outside_bad=~good[sl]&~fc
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   q=ids+dy*bw+dx;take=outside_bad.ravel()[q]
   if take.any():guards.append(np.column_stack((q[take],ids[take])))
  guards=np.unique(np.concatenate(guards),axis=0) if guards else np.empty((0,2),np.int64);req=required.reshape(z.shape)[sl];valid=np.ones(base.shape,bool)
  # Prior requirements remain satisfied outside the local free support. Clear
  # only held-held entries from the local witness interface, not their audit.
  prior_required=req.copy();li=np.flatnonzero(rc.ravel()>=0);inactive=~(fc.ravel()[li]|fc.ravel()[rc.ravel()[li]])
  req=req.copy();req.ravel()[li[inactive]]=0.;req[rc<0]=0.
  witness,edges,drops,proof=F.guarded_earth_forest_witness(base,base,valid,fc,rc,guards,req) if len(guards) else F.prescribed_forest_witness(base,base,valid,fc,rc,req)
  report=dict(released_numerical_receiver_yx=released_yx,status='PHYSICAL_GRADE_COUPLED_PREFLIGHT',default_fixture_bit_exact=True,required_drop_fixture_pass=True,source_surface_sha256=sha(src/'diagnostic_surface.npz'),bbox_yxyx=[y0,y1,x0,x1],free_cells=int(fc.sum()),guided_flat_edges=int(flat.sum()),guard_edges=len(guards),proof=proof,guide_m_per_m=byref,layouts=0,terrain_attempts=0)
  save('PREFLIGHT.json',report)
  if witness is None:raise ValueError('Required physical grade needs receiving support: '+str(proof))
  report['inputs_sha256']=pack('fit_inputs.npz',dict(base_m=base,free=fc,edges=edges,drops=drops,witness_m=witness,required_m=req));events=[]
  def observe(event):
   events.append(event);arr={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arr}
   if arr:brief['arrays_sha256']=pack('solver_%02d.npz'%len(events),arr)
   save('solver_%02d.json'%len(events),brief);print(str(brief),flush=True)
  fitted,fit=F.join_earth_gradients(base,valid,~fc,np.diff(base,axis=1),np.diff(base,axis=0),np.ones((bh,bw-1)),np.ones((bh-1,bw)),drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=180.,constraint_observer=observe,fixed_bank_guards=True)
  result=z.copy();result[sl]=fitted;assert np.array_equal(result[~free],z[~free]);assert np.all((result.ravel()-result.ravel()[np.maximum(recv.ravel(),0)])[required>0]>=required[required>0]-1e-8);report.update(status='COUPLED_GRADE_REQUIRES_ACTUAL_READBACK',payload_sha256=pack('diagnostic_surface.npz',dict(height_m=result)),fit=fit,maximum_change_m=float(abs(fitted-base).max()),limitations=['Means guide diagnosed artificial initial reaches only; physical bank/profile/source comparisons remain required.','Receiving-only downstream reaches outside local support are not certified.','Drainage and complete upstream context must be rechecked on the changed surface.'])
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
