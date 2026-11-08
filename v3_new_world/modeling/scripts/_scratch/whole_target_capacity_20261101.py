"""Read-only target/context coverage; no heights, source adoption or new routing.
REUSE CHECK: accepted F70 3.6-km cores, S20 complete frame, saved raw transfer.
Physical inscribed-core placement diagnosis only; not a new terrain planner.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'fine_nested_source_20261101'
out=ev/'whole_target_capacity_20261101';work=ev/'_w_whole_target_capacity_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  q=json.loads((src/'QUALIFICATION.json').read_text());assert sha(src/'fine_source_support.npz')==q['payload_sha256']
  with np.load(src/'fine_source_support.npz') as d:edit=d['editable'];base=d['baseline_m']
  with np.load(ev/'fine_nested_transfer_20261101/raw_transfer.npz') as d:term=d['terminals'];recv=d['receivers']
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(edit.shape[0]),np.zeros(edit.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  # The approved core is 3.6 km; require complete physical footprint plus one
  # sample of derivative support. Never shrink the core to fit a thin appendage.
  half_y=int(np.ceil(1800/25))+1;half_x=int(np.ceil(1800/float(dx.min())))+1
  available=edit.copy();placements=[];core_owner=np.zeros(edit.shape,np.int16);coverage=np.zeros(edit.shape,bool)
  for index in range(32):
   fits=ndimage.minimum_filter(available.astype(np.uint8),size=(2*half_y+1,2*half_x+1),mode='constant')>0
   if not fits.any():break
   distance=ndimage.distance_transform_edt(available,sampling=(25.,float(dx.min())));distance[~fits]=-1
   cy,cx=np.unravel_index(np.argmax(distance),edit.shape);y0,y1=cy-half_y,cy+half_y+1;x0,x1=cx-half_x,cx+half_x+1
   assert available[y0:y1,x0:x1].all();available[y0:y1,x0:x1]=False;core_owner[y0:y1,x0:x1]=index+1
   sy=int(np.floor(3000/25));sx=int(np.floor(3000/float(dx[cy])));a0,a1=cy-sy+1,cy+sy;b0,b1=cx-sx+1,cx+sx
   coverage[a0:a1,b0:b1]|=edit[a0:a1,b0:b1]
   placements.append(dict(centre_yx=[int(cy),int(cx)],core_bbox_yxyx=[int(y0),int(y1),int(x0),int(x1)],source_support_bbox_yxyx=[int(a0),int(a1),int(b0),int(b1)],terminal_ids=np.unique(term[y0:y1,x0:x1]).tolist(),core_relief_m=float(np.ptp(base[y0:y1,x0:x1])),edge_distance_m=float(distance[cy,cx])))
  groups=[]
  for t in np.unique(term[edit]):
   mask=edit&(term==t);inside=ndimage.binary_erosion(mask,np.ones((3,3),bool));groups.append(dict(terminal=int(t),editable_cells=int(mask.sum()),guarded_cells=int(inside.sum()),components=ndimage.label(inside)[1]))
  payload=out/'capacity_masks.npz'
  with payload.open('xb') as f:np.savez_compressed(f,core_owner=core_owner,covered=coverage,editable=edit);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert np.array_equal(d['editable'],edit) and np.array_equal(d['core_owner'],core_owner)
  result=dict(status='ACTUAL_TARGET_CONTEXT_CAPACITY_NOT_PLACEMENT_ADMISSION',placements=placements,complete_core_count=len(placements),editable_cells=int(edit.sum()),core_cells=int((core_owner>0).sum()),source_covered_cells=int(coverage.sum()),uncovered_cells=int((edit&~coverage).sum()),terminal_groups=groups,payload_sha256=sha(payload),source_sha256=q['payload_sha256'],terrain_attempts=0,layouts=0,limitations=['Greedy geometric census is not optimal packing or a source assignment.','No reference repeated, transformed, sampled or shaped.','All target cells and both continuations remain retained.','Boundary/source compatibility and non-repetition must precede a terrain candidate.'])
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
