"""Read-only receiving path comparison using the existing F81 volume cost.
REUSE CHECK: source_guided_drainage_witness excavation_cost branch (unchanged
physical mean-depth * length * mean-cell-width formula), SciPy Dijkstra,
saved alignment and source basin tree. This scratch screen makes no terrain.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_receiving_cost_trace_20261102_r2';work=ev/'_w_hrc2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_alignment_20261102';r=read(src/'READBACK.json');assert sha(src/'alignment.npz')==r['payload_sha256']
  with np.load(src/'alignment.npz') as d:z=d['aligned_m']
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:analysis=d['analysis']
  h,w=z.shape;n=z.size;root_id=int(np.ravel_multi_index(tuple(r['anchor_yx']),z.shape));height=float(z.ravel()[root_id])
  yy,xx=np.indices(z.shape);ey,ex=divmod(root_id,w)
  # Complete 3.6 km comparison core supplies this DIAGNOSTIC exclusion size,
  # not an asserted universal valley width or sufficient physical halo.
  margin=np.minimum.reduce((yy,h-1-yy,xx,w-1-xx))*25.
  receiver_distance=np.hypot(yy-ey,xx-ex)*25.
  valid=(z>=height)&((margin>=1800.)|(receiver_distance<=3600.))
  valid[[0,-1]]=False;valid[:,[0,-1]]=False;valid.ravel()[root_id]=True
  labels,count=ndimage.label(valid,np.ones((3,3),bool));valid=labels==labels.ravel()[root_id];assert valid[analysis].all()
  ids=np.flatnonzero(valid).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32)
  g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  vectors={k:np.asarray(metric[k],dtype=float).ravel()*1000 for k in ('gyy','gxy','gyx','gxx')};area=abs(vectors['gxx']*vectors['gyy']-vectors['gxy']*vectors['gyx'])
  grid=np.arange(n,dtype=np.int32).reshape(z.shape);cut=np.maximum(z.ravel()-height,0.);rows=[];cols=[];costs=[]
  for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
   p=grid[:h-dy,max(0,-dx):min(w,w-dx)].ravel();q=p+dy*w+dx;keep=valid.ravel()[p]&valid.ravel()[q];p=p[keep];q=q[keep]
   east=dy*(vectors['gyx'][p]+vectors['gyx'][q])*.5+dx*(vectors['gxx'][p]+vectors['gxx'][q])*.5
   north=dy*(vectors['gyy'][p]+vectors['gyy'][q])*.5+dx*(vectors['gxy'][p]+vectors['gxy'][q])*.5
   length=np.hypot(east,north);width=(np.sqrt(area[p])+np.sqrt(area[q]))*.5;cost=(cut[p]+cut[q])*.5*length*width
   rows.extend((lookup[p],lookup[q]));cols.extend((lookup[q],lookup[p]));costs.extend((cost,cost))
  graph=coo_matrix((np.concatenate(costs),(np.concatenate(rows),np.concatenate(cols))),shape=(len(ids),len(ids))).tocsr()
  del rows,cols,costs
  distance,parent=dijkstra(graph,directed=True,indices=int(lookup[root_id]),return_predecessors=True)
  assert np.isfinite(distance).all();del graph
  lowest=int(np.flatnonzero(analysis)[np.argmin(z[analysis])]);node=int(lookup[lowest]);path=[];total=0.;last=None
  while node>=0:
   p=int(ids[node]);y,x=divmod(p,w)
   if last is not None:
    ly,lx=divmod(last,w);dy=y-ly;dx=x-lx;total+=float(np.hypot(dy*vectors['gyy'][last]+dx*vectors['gyx'][last],dy*vectors['gxy'][last]+dx*vectors['gxx'][last]))
   path.append([y,x,float(z[y,x]),total]);last=p;node=int(parent[node])
   if len(path)>n:raise ValueError('Cycle')
  assert last==root_id
  points=np.asarray(path);interior=points[points[:,3]<total-1000];margin=np.minimum.reduce((interior[:,0],h-1-interior[:,0],interior[:,1],w-1-interior[:,1]))
  full=np.full(n,-1,np.int32);moving=parent>=0;full[ids[moving]]=ids[parent[moving]]
  import l3_source_support_v23 as S
  raw=S.raw_drainage_transfer(z,np.ones(z.shape,bool),metric)
  roots,weights=np.unique(raw['terminals'][analysis],return_counts=True)
  unavailable=~valid.ravel()[roots]
  roots_report=dict(actual_analysis_pit_roots=len(roots),unavailable_in_cost_domain=int(unavailable.sum()),
   analysis_cells_in_unavailable_basins=int(weights[unavailable].sum()),
   minimum_actual_root_height_m=float(z.ravel()[roots].min()),
   below_receiver_roots=int(np.sum(z.ravel()[roots]<height)),
   unavailable_yxz=[[int(v//w),int(v%w),float(z.ravel()[v])] for v in roots[unavailable]])
  payload=out/'connections.npz'
  with payload.open('xb') as f:np.savez_compressed(f,parent=full,_meta=json.dumps(dict(producer='F81 existing excavation_cost formula',alignment_sha256=r['payload_sha256'],status='DIAGNOSTIC_ONLY')));f.flush();os.fsync(f.fileno())
  report=dict(status='EXCAVATION_COST_GRAPH_NOT_TERRAIN',alignment_sha256=r['payload_sha256'],payload_sha256=sha(payload),
   source_pit_coverage=roots_report,diagnostic_boundary_exclusion_m=1800.,receiving_approach_radius_m=3600.,lowest_analysis_yx=list(map(int,divmod(lowest,w))),lowest_analysis_height_m=float(z.ravel()[lowest]),root_height_m=height,
   lowest_valley_path_km=total/1000,path_max_height_m=float(points[:,2].max()),path_max_cut_lower_bound_m=float(points[:,2].max()-z.ravel()[lowest]),
   minimum_frame_margin_cells_excluding_last_km=float(margin.min()),cost_units='m3 single-cell-width excavation proxy to receiving datum',
   lowest_valley_path_yxz_distance_m=path,terrain_changed=False,terrain_attempts=0,layouts=0,
   limitations=['This diagnostic minimizes the inherited volume proxy, not geomorphological naturalness or full drainage feasibility.',
    'One-cell width is a cost convention only, not a qualified final valley. Full lateral context and all source comparisons remain required.',
    'The 1 km omission is a reported receiving-end diagnostic, not an approved halo or acceptance threshold.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='lowest_valley_path_yxz_distance_m'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
