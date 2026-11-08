"""Diagnostic extension of saved group-fit qualification; never a producer.
REUSE CHECK: F67 join_earth_gradients, qualification v7 saved windows and
cearoi_f5_metrics_v1. Isolate numerical join loss from added routing loss;
no new shaping method, source, terrain acceptance or imagery is created.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
import l3_plains_stage_v67 as F
import cearoi_f5_metrics_v1 as FM
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'reference_context_fit_qualification_20261101_r2';out=ev/'fit_loss_partition_20261101';out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
cfg=read(ev/'all_rows_profile_20261101/profile.json');q=read(Path(cfg['qualification']));geom=G.sheet_geom('lp',frame=q['frame'])
receipt=read(src/'READBACK.json');records=[];arrays={};bands=[(.3,.6),(.6,1.2)]
with np.load(src/'windows.npz') as data:
 for k,row in enumerate(receipt['windows']):
  get=lambda name:data[f'window_{k}_'+name]
  b=get('base');free=get('free');v=get('valid');gx=get('source_gx');gy=get('source_gy');z=get('fitted')
  y0,y1,x0,x1=row['bounds_yxyx'];lat,_=geom.latlon(np.arange(y0,y1,dtype=float),np.zeros(101));dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg']
  wx=np.broadcast_to((dy/dx)[:,None],gx.shape);wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],gy.shape)
  u,fit=F.join_earth_gradients(b,v,~free,gx,gy,wx,wy)
  assert np.array_equal(u[~free],b[~free])
  core=np.zeros(b.shape,bool);core[32:-32,32:-32]=True
  def errors(field):
   ex=np.diff(field,axis=1)-gx;ey=np.diff(field,axis=0)-gy
   return float(np.mean(np.r_[ex[core[:,:-1]&core[:,1:]],ey[core[:-1]&core[1:]]]**2))
  records.append(dict(window=k,unconstrained_bands=FM.band_rms(u,.075,bands,core),constrained_bands=FM.band_rms(z,.075,bands,core),unconstrained_gradient_mse=errors(u),constrained_gradient_mse=errors(z),max_route_change_m=float(abs(u-z)[core].max()),fit=fit))
  arrays[f'window_{k}_unconstrained']=u
with (out/'windows.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
result=dict(status='DIAGNOSTIC_NOT_TERRAIN_OR_ADMISSION',windows=records,input_sha256=hashlib.sha256((src/'windows.npz').read_bytes()).hexdigest())
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(records),flush=True)
