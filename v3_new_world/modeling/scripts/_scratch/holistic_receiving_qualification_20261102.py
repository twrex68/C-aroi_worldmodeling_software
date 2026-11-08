"""Trace genuine receiving context before designing a carve.
REUSE CHECK: raw_drainage_context/tributary E4+route3, S23 fine-transfer
graph and geometry3. No new router, shape field or altered receiving datum.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_receiving_qualification_20261102';work=ev/'_w_hrq'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json')
  assert ledger['holistic_seed_review']['author_reply']=='Accept seed detail; continue drainage preparation'
  sr=read(ev/'holistic_seed_20261102/READBACK.json');parent=read(ev/'tributary_inventory_20261031_v3/TRIBUTARY.json')
  height_path=next(Path(p) for p in parent['source_hashes'] if p.endswith('lp_glacial.npy'))
  field_path=next(Path(p) for p in parent['source_hashes'] if p.endswith('lp_uplift_field.npz'))
  assert sha(height_path)==parent['source_hashes'][str(height_path)] and sha(field_path)==parent['source_hashes'][str(field_path)]
  z=np.load(height_path,mmap_mode='r');H,W=z.shape;native=G.sheet_geom('lp')
  with np.load(field_path) as d:seeds=d['outlets']
  geom=native.geom_grid(np.arange(H),np.arange(W))
  receivers,_=njit(cache=False)(E.steepest_receivers.py_func)(np.asarray(z,float).ravel(),seeds.ravel(),
      *[geom[k].ravel() for k in ('gyy','gxy','gyx','gxx')],H,W,False)
  del geom
  order,acyclic=njit(cache=False)(R.kahn_order.py_func)(receivers,np.ones(z.size,bool));assert acyclic
  terminal=njit(cache=False)(R.destinations.py_func)(order,receivers,seeds.ravel());del order
  expected=3870*W+5508;assert terminal[3407*W+5406]==expected and seeds.ravel()[expected]
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:proposal=d['seed_m'];mutable=d['mutable'];analysis=d['analysis']
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:base=d['baseline_m'];valid=d['valid']
  h,w=base.shape;fine=G.sheet_geom('lp',frame=sr['frame']);metric=fine.geom_grid(np.arange(h),np.arange(w))
  graph=S.raw_drainage_transfer(base,valid,metric);rf=graph['receivers'].ravel();ff=mutable.ravel()
  ends=np.arange(base.size,dtype=np.int32);linked=np.flatnonzero((rf>=0)&~ff);ends[linked]=rf[linked]
  for _ in range(base.size.bit_length()+1):
   nxt=ends[ends]
   if np.array_equal(nxt,ends):break
   ends=nxt
  else:raise ValueError('Fixed-ring cycle')
  ids=np.flatnonzero(ff);yy,xx=np.divmod(ids,w);pairs=[]
  for dy,dx in zip(E.D8_DY,E.D8_DX):
   ok=(yy+dy>=0)&(yy+dy<h)&(xx+dx>=0)&(xx+dx<w)
   p=ids[ok];q=p+int(dy)*w+int(dx);keep=~ff[q]
   if keep.any():pairs.append(np.column_stack((p[keep],q[keep])))
  ports=np.concatenate(pairs);end=ends[ports[:,1]];ey,ex=np.divmod(end,w)
  on_edge=(ey==0)|(ey==h-1)|(ex==0)|(ex==w-1)
  la,lo=fine.latlon(ey,ex);ny,nx=native.inverse(la,lo);iy=np.floor(ny).astype(int);ix=np.floor(nx).astype(int)
  source_dest=np.column_stack([terminal[(iy+dy)*W+ix+dx] for dy in (0,1) for dx in (0,1)])
  same=np.all(source_dest==expected,axis=1);eligible=on_edge&same
  # Check broad context controls including the interpolation stencil omitted
  # by a native-centre-only census, and exact receiving endpoint types.
  bounds=sr['frame']['source_bounds_yxyx'];sw=np.s_[bounds[0]-1:bounds[1]+1,bounds[2]-1:bounds[3]+1]
  controls={};terminal_ids=np.unique(source_dest)
  with np.load(field_path) as data:
   for key in ('source_cls','source_selected_water','source_water_feature_id','source_water_body_code','protect','source_design_fixed','source_fixed_bank','source_valley_active','pass_col','canyon_trunk','lone_target'):
    a=data[key];v,c=np.unique(a[sw],return_counts=True)
    controls[key]={str(x.item()):int(n) for x,n in zip(v,c)}
   terminal_features=[]
   cls=data['source_cls'];features=data['source_water_feature_id'];body=data['source_water_body_code']
   for p in terminal_ids:
    ty,tx=divmod(int(p),W);terminal_features.append(dict(native_yx=[ty,tx],height_m=float(z[ty,tx]),source_class=int(cls[ty,tx]),water_feature_id=int(features[ty,tx]),water_body_code=int(body[ty,tx]),declared_outlet=bool(seeds[ty,tx])))
  eligible_ports=ports[eligible];assert len(eligible_ports)
  levels=base.ravel()[eligible_ports[:,1]];which=int(np.argmin(levels));lowest=eligible_ports[which]
  # Representative regional path is evidence only; neither carve nor fine
  # interpolation is asserted simply because the coarse chain descends.
  indices=np.flatnonzero(eligible);i=int(indices[which]);start=(iy[i]*W+ix[i]);path=[];node=int(start)
  while node!=expected:
   if node<0 or len(path)>z.size:raise ValueError('Receiving continuation failed')
   y,x=divmod(node,W);path.append([y,x,float(z[y,x])]);node=int(receivers[node])
  path.append([3870,5508,float(z[3870,5508])])
  payload=out/'ports.npz'
  with payload.open('xb') as f:np.savez_compressed(f,eligible_ports=eligible_ports,eligible_fixed_ring_ends=ends[eligible_ports[:,1]]);f.flush();os.fsync(f.fileno())
  report=dict(status='RECEIVING_DIRECTION_SCREEN_NOT_FINE_CARVE_ADMISSION',expected_terminal_yx=[3870,5508],
    fixed_contact_pairs=len(ports),fixed_reentry_pairs=int(np.sum(ff[end])),fixed_edge_continuations=int(on_edge.sum()),
    same_terminal_pairs=int(eligible.sum()),excluded_different_or_ambiguous_terminal_pairs=int(np.sum(on_edge&~same)),
    minimum_same_terminal_fixed_height_m=float(levels.min()),analysis_minimum_m=float(proposal[analysis].min()),
    fixed_exit_height_lower_bound_m=max(0.,float(levels.min()-proposal[analysis].min())),
    lowest_pair_fine_yx=[list(map(int,divmod(int(v),w))) for v in lowest],
    representative_native_path_yxz=path,terminal_features=terminal_features,interpolation_stencil_controls=controls,
    ports_sha256=sha(payload),seed_sha256=sr['seed_sha256'],source_height_sha256=parent['source_hashes'][str(height_path)],
    terrain_attempts=0,layouts=0,
    limitations=['All four native interpolation-support nodes agree on the saved receiving terminal; continuous fine external routing still requires qualification.',
      'The lowest qualified boundary datum is only a feasibility bound, not a designed channel.',
      'Current native pixel courses are evidence, not authored fine courses; source features/directions remain governing.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k not in ('representative_native_path_yxz','interpolation_stencil_controls')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
