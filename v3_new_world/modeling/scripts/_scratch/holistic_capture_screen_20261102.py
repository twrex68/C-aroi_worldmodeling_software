"""Locate complete bad-analysis exits and nearest already-good receiving land.
REUSE CHECK: retained hybrid diagnostic, S23 graph and geometry3; no carving.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_capture_screen_20261102';work=ev/'_w_hcs';out.mkdir();work.mkdir()
import numpy as np
from scipy import ndimage
from numba import njit
import l3_source_support_v23 as S
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_local_breach_diagnostic_20261102';r=read(src/'READBACK.json');assert sha(src/'diagnostic_surface.npz')==r['payload_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json')
  with np.load(Path(ar['source_directory'])/'seed.npz') as d:analysis=d['analysis']
  h,w=z.shape;anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);g=G.sheet_geom('lp',frame=ar['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  graph=S.raw_drainage_transfer(z,np.ones(z.shape,bool),metric);recv=graph['receivers'].ravel();good=graph['terminals']==anchor;bad=analysis&~good
  inside=bad.ravel();ids=np.flatnonzero(inside);exits=ids[(recv[ids]<0)|~inside[np.maximum(recv[ids],0)]]
  order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  exitlabels=np.full(z.size,-1,np.int32);exitlabels[exits]=np.arange(len(exits),dtype=np.int32)
  for p in order[::-1]:
   if inside[p] and exitlabels[p]<0 and recv[p]>=0:exitlabels[p]=exitlabels[recv[p]]
  assert (exitlabels[inside]>=0).all();counts=np.bincount(exitlabels[inside],minlength=len(exits))
  distance,nearest=ndimage.distance_transform_edt(~good,sampling=25.,return_indices=True);rows=[]
  for p,count in zip(exits,counts):
   y,x=divmod(int(p),w);ny,nx=map(int,nearest[:,y,x]);rows.append(dict(exit_yx=[y,x],height_m=float(z[y,x]),analysis_cells=int(count),nearest_good_yx=[ny,nx],nearest_good_height_m=float(z[ny,nx]),nearest_good_distance_m=float(distance[y,x])))
  report=dict(status='LOCAL_CAPTURE_GEOMETRY_ONLY',source_sha256=r['payload_sha256'],bad_analysis_cells=int(bad.sum()),bad_components=int(ndimage.label(bad,np.ones((3,3)))[1]),exit_count=len(exits),exits=rows,
   bad_analysis_height_m_range=[float(z[bad].min()),float(z[bad].max())],nearest_good_distance_m_percentiles=np.percentile(distance[bad],[0,50,100]).tolist(),layouts=0,terrain_attempts=0,
   limitations=['Nearest good point alone is not a complete channel or permission to raise a valley.','A capture must include the complete branch, lateral geography, correct downstream continuation and all source comparisons.'])
  with (out/'support.npz').open('xb') as f:np.savez_compressed(f,good=good,bad=bad,receivers=recv.reshape(z.shape),exits=exits,exitlabels=exitlabels.reshape(z.shape));f.flush();os.fsync(f.fileno())
  report['payload_sha256']=sha(out/'support.npz')
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
