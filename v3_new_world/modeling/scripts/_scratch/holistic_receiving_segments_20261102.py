"""Screen existing verified receiving segments, not invented low edge outlets.
REUSE CHECK: receiving qualification's exact same-terminal ports, E7 fill,
S23 raw graph and F87 path union. No height is published as candidate terrain.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_receiving_segments_20261102';work=ev/'_w_hrs';out.mkdir();work.mkdir()
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import l3_source_support_v23 as S
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def paths(parent,roots):
 selected=np.zeros(len(parent),np.bool_)
 for p in roots:
  while p>=0 and not selected[p]:selected[p]=True;p=parent[p]
 return selected
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  portsdir=ev/'holistic_receiving_qualification_20261102';pr=read(portsdir/'READBACK.json');assert sha(portsdir/'ports.npz')==pr['ports_sha256']
  with np.load(portsdir/'ports.npz') as d:ends=np.unique(d['eligible_fixed_ring_ends'])
  ar=read(ev/'holistic_alignment_20261102/READBACK.json')
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:z=d['aligned_m']
  seed=Path(ar['source_directory'])
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'support.npz') as d:base=d['baseline_m']
  with np.load(ev/'holistic_local_barrier_audit_20261102/routing_only.npz') as d:roots=np.unique(d['raw_terminals'][analysis])
  h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  gyy,gxy,gyx,gxx=[float(metric[k].mean()) for k in ('gyy','gxy','gyx','gxx')]
  factors=np.array([np.hypot(dy*gyy+dx*gyx,dy*gxy+dx*gxx)/np.hypot(gyy,gxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  seeds=np.zeros(z.size,bool);seeds[ends]=True;seedmask=seeds.reshape(z.shape)
  assert np.all((ends//w==0)|(ends//w==h-1)|(ends%w==0)|(ends%w==w-1))
  filled=E.fill_epsilon(z,seedmask,1e-4,factors,False).reshape(z.shape)
  args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  recv,steps=njit(cache=False)(E.steepest_receivers.py_func)(filled.ravel(),seeds,*args,h,w,False)
  order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  term=njit(cache=False)(R.destinations.py_func)(order,recv,seeds);assert seeds[term].all()
  selected=paths(recv,roots);context=selected&~analysis.ravel();depth=(filled-z).ravel()
  distance=np.zeros(z.size)
  for p in order[::-1]:
   if recv[p]>=0:distance[p]=distance[recv[p]]+steps[p]
  edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
  report=dict(status='EXISTING_RECEIVING_SEGMENT_SCREEN_NOT_TERRAIN',verified_terminal=pr['expected_terminal_yx'],source_sha256=ar['payload_sha256'],ports_sha256=pr['ports_sha256'],eligible_end_cells=len(ends),used_analysis_end_cells=len(np.unique(term[analysis.ravel()])),
   root_path_km_percentiles=(np.percentile(distance[roots],[0,50,95,100])/1000).tolist(),analysis_raise_m_percentiles=np.percentile(depth[analysis.ravel()],[0,50,90,99,100]).tolist(),
   context_connection_raise_m_percentiles=np.percentile(depth[context],[0,50,90,99,100]).tolist(),unqualified_boundary_route_cells=int(np.sum(selected&edge.ravel()&~seeds)),
   retained_alignment_to_original_port_height_m_percentiles=np.percentile((z-base).ravel()[ends],[0,50,100]).tolist(),layouts=0,terrain_attempts=0,terrain_changed=False,
   limitations=['All segments map to the same previously verified native receiving terminal; no new authored outlet is introduced.','Current aligned endpoint heights differ from original external receiving heights; continuous joining remains unqualified.','No permission to use an unqualified edge or apply flooded elevations as terrain.'])
  with (out/'routing.npz').open('xb') as f:np.savez_compressed(f,receivers=recv,selected=selected.reshape(z.shape),eligible_ends=ends,_meta=json.dumps(report));f.flush();os.fsync(f.fileno())
  report['payload_sha256']=sha(out/'routing.npz')
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
