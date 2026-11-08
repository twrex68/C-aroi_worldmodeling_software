"""Guard actual side captures using the retained local source-gradient problem.
REUSE CHECK: F89 extends F88 only for fixed-bank inequalities; r2 saved local
fit inputs avoid repeating topology work. Original alignment supplies all
desired gradients. Source sections are accepted support/shape guidance.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_guarded_port_fit_20261102';work=ev/'_w_hgpf_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import l3_plains_stage_v88 as old
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 return sha(out/name)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v89.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v89 as F
  yy,xx=np.indices((9,11));test=(20.-xx-yy*.1).astype(float);free0=np.zeros(test.shape,bool);free0[1:-1,1:-1]=True;valid0=np.ones(test.shape,bool)
  r0=np.arange(test.size).reshape(test.shape)+1;r0[:,-1]=-1
  witness0,edge0,drop0,_=old.prescribed_forest_witness(test,test,valid0,free0,r0)
  args=(test,valid0,~free0,np.diff(test,axis=1),np.diff(test,axis=0),np.ones((9,10)),np.ones((8,11)))
  kw=dict(drainage_edges=edge0,minimum_drop_m=drop0,drainage_witness_m=witness0,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True)
  za,ra=old.join_earth_gradients(*args,**kw);zb,rb=F.join_earth_gradients(*args,**kw);assert np.array_equal(za,zb)
  src=ev/'holistic_local_port_fit_20261102_r2';sr=read(src/'READBACK.json');ar=read(ev/'holistic_alignment_20261102/READBACK.json')
  with np.load(src/'fit_inputs.npz') as d:base=d['base_m'];desired=d['desired_m'];free=d['free'];oldedges=d['edges'];bbox=d['bbox_yxyx']
  y0,y1,x0,x1=map(int,bbox);h,w=base.shape
  with np.load(ev/'holistic_capture_screen_20261102/support.npz') as d:good=d['good'];receiver=d['receivers']
  W=receiver.shape[1];sl=np.s_[y0:y1,x0:x1];r=receiver[sl].copy();ry,rx=np.divmod(np.maximum(r,0),W);inside=(r>=0)&(ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1);r=np.where(inside,(ry-y0)*w+rx-x0,-1)
  r.ravel()[oldedges[:,0]]=oldedges[:,1];ids=np.flatnonzero(free.ravel());guards=[];outside_bad=~good[sl]&~free
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   q=ids+dy*w+dx;take=outside_bad.ravel()[q]
   if take.any():guards.append(np.column_stack((q[take],ids[take])))
  guards=np.unique(np.concatenate(guards),axis=0);valid=np.ones(base.shape,bool)
  witness,edges,drops,proof=F.guarded_earth_forest_witness(base,desired,valid,free,r,guards)
  report=dict(status='GUARDED_LOCAL_PREFLIGHT',source_inputs_sha256=sha(src/'fit_inputs.npz'),default_fixture_bit_exact=True,guard_edges=len(guards),free_cells=int(free.sum()),proof=proof,layouts=0,terrain_attempts=0)
  save('PREFLIGHT.json',report)
  if witness is None:raise ValueError('Complete side-bank support infeasible: '+str(proof))
  inputs=pack('fit_inputs.npz',dict(base_m=base,desired_m=desired,free=free,edges=edges,drops=drops,witness_m=witness,bbox_yxyx=bbox,guards=guards));history=[]
  def observe(event):
   history.append(event);arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays}
   if arrays:brief['arrays_sha256']=pack('solver_%02d.npz'%len(history),arrays)
   save('solver_%02d.json'%len(history),brief);print(str(brief),flush=True)
  fitted,fit=F.join_earth_gradients(base,valid,~free,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((h,w-1)),np.ones((h-1,w)),drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=120.,constraint_observer=observe,fixed_bank_guards=True)
  with np.load(ev/'holistic_local_breach_diagnostic_20261102/diagnostic_surface.npz') as d:result=d['height_m']
  result[sl]=fitted;geom=G.sheet_geom('lp',frame=ar['frame']);metric=geom.geom_grid(np.arange(result.shape[0]),np.arange(result.shape[1]));raw=S.raw_drainage_transfer(result,np.ones(result.shape,bool),metric)
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:analysis=d['analysis']
  anchor=np.ravel_multi_index(ar['anchor_yx'],result.shape);report.update(status='GUARDED_LOCAL_RESULT_NOT_TERRAIN',payload_sha256=pack('diagnostic_surface.npz',dict(height_m=result)),fit=fit,analysis_cells=int(analysis.sum()),analysis_at_anchor=int(np.sum(raw['terminals'][analysis]==anchor)),remaining_terminals=len(np.unique(raw['terminals'][analysis])),maximum_local_change_m=float(np.max(abs(fitted-base))),fit_inputs_sha256=inputs,limitations=['Full context and source-guided bank-shape checks remain; other diagnostic narrow cuts are unchanged.'])
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
