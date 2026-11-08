"""Diagnose raw-graph fragmentation on approved original source terrain.
REUSE CHECK: holistic_profile_scale_check_20261102 E7 routing-only epsilon
fill and S27 complete feature inventory. Original heights remain immutable;
conditioned routes are candidate organization, never physical Earth heights.
All six GIS sources remain required. No new erosion/terrain/adaptation field.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_route_inventory_20261106';work=ev/'_w_sri_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import cearoi_erosion_v7 as E
 import l3_source_support_v27 as S
 start=time.monotonic();raw=read(ev/'source_adaptation_inventory_20261106/READBACK.json');rows=[]
 for ref in raw['references']:
  inv=read(ref['inventory']);assert sha(inv['grid'])==inv['grid_sha256'] and sha(inv['binding'])==inv['binding_sha256']
  with np.load(inv['grid']) as f:z=f['height_m'].astype('float64')
  with np.load(inv['binding']) as f:eligible=f['eligible'];raw_receivers=f['receivers']
  boundary=np.zeros(z.shape,bool);boundary[[0,-1]]=True;boundary[:,[0,-1]]=True;valid=np.ones(z.shape,bool)
  filled=E.fill_epsilon(z,boundary,1e-4,np.hypot(E.D8_DY,E.D8_DX),False).reshape(z.shape)
  metric={k:np.full(z.shape,value,np.float32) for k,value in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()}
  labels,graph,features=S.complete_source_features(filled,valid,eligible,metric,np.full(z.shape,.025**2),.09);receivers=graph['receivers'];depth=filled-z;contexts=[]
  for feature in features['features']:
   y0,y1,x0,x1=feature['bbox_yxyx'];ry,rx=feature['receiver_yx'];a,b,c,d=min(y0,ry)-48,max(y1,ry+1)+48,min(x0,rx)-48,max(x1,rx+1)+48
   if min(a,c)<0 or b>z.shape[0] or d>z.shape[1] or not eligible[a:b,c:d].all():continue
   select=labels==feature['label'];ids=np.flatnonzero(select);q=receivers.ravel()[ids];difference=z.ravel()[ids]-z.ravel()[q];rdepth=depth[select]
   contexts.append(dict(label=feature['label'],bbox_yxyx=[a,b,c,d],branch_area_km2=feature['area_km2'],context_area_km2=(b-a)*(d-c)*.025**2,raw_nondescending_edges=int(np.sum(difference<=0)),raw_rising_edges=int(np.sum(difference<0)),maximum_raw_step_rise_m=float(max(0,-difference.min())),routing_only_raise_max_m=float(rdepth.max()),routing_only_raise_percentiles_m=np.percentile(rdepth,[50,90,99]).tolist(),source_drop_m=float(z[tuple(feature['outlet_yx'])]-z[tuple(feature['receiver_yx'])])))
  contexts.sort(key=lambda r:(-r['branch_area_km2'],r['label']));p=out/(ref['id']+'_routing.npz')
  with p.open('xb') as f:np.savez_compressed(f,labels=labels,receivers=receivers,routing_height_m=filled);f.flush();os.fsync(f.fileno())
  with np.load(p) as f:assert np.array_equal(f['labels'],labels) and np.array_equal(f['receivers'],receivers)
  record=dict(id=ref['id'],original_inventory=ref['inventory'],original_inventory_sha256=sha(ref['inventory']),routing_payload=str(p),routing_payload_sha256=sha(p),features=features,whole_contexts=contexts,raw_whole_context_count=ref['whole_context_count'],raw_largest=ref['largest_whole_contexts'][0],original_eligible_raw_pits=ref['raw_eligible_pits'],routing_only_raise_max_m=float(depth[eligible].max()),routing_only_raise_percentiles_m=np.percentile(depth[eligible],[50,90,99]).tolist(),routing_only_raised_cells=int(np.sum(depth[eligible]>0)),raw_receivers_changed=int(np.sum(eligible&(raw_receivers!=receivers))),original_source_unchanged=sha(inv['grid'])==inv['grid_sha256'])
  save(ref['id']+'_READBACK.json',record);rows.append(dict(id=ref['id'],report=str(out/(ref['id']+'_READBACK.json')),report_sha256=sha(out/(ref['id']+'_READBACK.json')),raw_largest=record['raw_largest'],conditioned_largest=contexts[:3],routing_only_raise_percentiles_m=record['routing_only_raise_percentiles_m'],routing_only_raise_max_m=record['routing_only_raise_max_m']))
  print(ref['id'],'largest area',contexts[0]['branch_area_km2'] if contexts else None,'depth',record['routing_only_raise_percentiles_m'],time.monotonic()-start,flush=True)
 save('READBACK.json',dict(status='ROUTING_FRAGMENTATION_DIAGNOSIS_NOT_TERRAIN_OR_FEATURE_ADMISSION',references=rows,physical_steps=0,layouts=0,terrain_attempts=0,limitations=['All original GIS heights retained; filled routing surface is not sampled as terrain.','No claim all depressions are errors or approved lakes.','Complete discrete contributing support is not full physical valley-bank coverage.','Conditioned route feasibility/original longitudinal profiles and source imagery require qualification before adaptation.']))
