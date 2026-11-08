"""Measure actual longitudinal profiles in the six accepted GIS footprints.
REUSE CHECK: source23 complete-source features/raw D8, route3 order, approved
source_extent r2 data and its existing 0.09 km2 inventory screen. No filled
heights, new source extent, new route engine or proposed Cëaroi terrain.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_reference_profiles_20261102';work=ev/'_w_hrp';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import l3_source_support_v23 as S
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def dominant_donor(order,receiver,area):
 total=area.copy();donor=np.full(len(receiver),-1,np.int64)
 for p in order:
  q=receiver[p]
  if q>=0:
   total[q]+=total[p]
   if donor[q]<0 or total[p]>total[donor[q]]:donor[q]=p
 return donor,total
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'source_extent_proposal_20261101_r2';r=read(src/'READBACK.json');assert sha(src/'source_context.npz')==r['payload_sha256']
  refs=read(ev/'distinct_context_20261101/READBACK.json')['qualification'];rows=[];samples={}
  with np.load(src/'source_context.npz') as d:
   for ref in refs:
    ident=ref['id'];z=d[ident+'_height_m'];eligible=d[ident+'_proposed'];valid=np.isfinite(z)
    step=.025;metric={k:np.full(z.shape,value) for k,value in (('gyy',step),('gxx',step),('gxy',0.),('gyx',0.))};area=np.full(z.shape,step**2)
    labels,graph,inventory=S.complete_source_features(z,valid,eligible,metric,area,.09)
    recv=graph['receivers'].ravel();order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,valid.ravel());assert ok
    donor,total=dominant_donor(order,recv,area.ravel());chosen=sorted(inventory['features'],key=lambda x:(-x['area_km2'],x['label']))[:3]
    assert len(chosen)==3;profiles=[]
    for index,f in enumerate(chosen):
     node=int(np.ravel_multi_index(tuple(f['outlet_yx']),z.shape));points=[]
     while node>=0:
      points.append(node);node=int(donor[node])
      if len(points)>z.size:raise ValueError('Cycle')
     points=np.array(points[::-1]);yy,xx=np.divmod(points,z.shape[1]);height=z.ravel()[points]
     length=np.r_[0.,np.cumsum(np.hypot(np.diff(yy),np.diff(xx))*25.)];assert np.all(np.diff(height)<0)
     mid=int(np.searchsorted(length,length[-1]*.5));tail_length=float(length[-1]-length[mid])
     profiles.append(dict(index=index,source_label=f['label'],area_km2=f['area_km2'],length_m=float(length[-1]),drop_m=float(height[0]-height[-1]),
      mean_grade_m_per_km=float((height[0]-height[-1])/length[-1]*1000),lower_half_grade_m_per_km=float((height[mid]-height[-1])/tail_length*1000),
      raw_strictly_descending=True,complete_upstream_eligible=True,frame_inflow_ancestors=0,cut_is_not_water_body=True))
     samples[ident+f'_path_{index}']=np.column_stack((yy,xx,length,height))
    samples[ident+'_height_m']=z;samples[ident+'_eligible']=eligible
    source_record=next(x for x in r['references'] if x['id']==ident)
    rows.append(dict(id=ident,source=source_record['source'],geometry=source_record['geometry'],profiles=profiles,inventory_features=len(inventory['features']),raw_eligible_pits=inventory['raw_eligible_pits']))
  path=out/'profiles.npz'
  samples['_meta']=json.dumps(dict(producer='S23 complete features / greatest-upstream-area donor path',source_sha256=r['payload_sha256'],status='RAW_SOURCE_PROFILE_MEASUREMENTS_NOT_NEW_TERRAIN'))
  with path.open('xb') as f:np.savez_compressed(f,**samples);f.flush();os.fsync(f.fileno())
  report=dict(status='SIX_SOURCE_RAW_LONGITUDINAL_PROFILE_MEASUREMENTS',payload_sha256=sha(path),source_bank_sha256=r['payload_sha256'],references=rows,
   inventory_area_screen_km2=.09,selection='Three largest disjoint complete eligible raw-D8 tributaries per accepted footprint; each path follows the greatest upstream-area donor, stable index ties.',
   numerical_grade_m_per_km=.001,layouts=0,terrain_attempts=0,
   limitations=['Complete upstream in the sampled raw graph, not surveyed perennial rivers or full regional watersheds.',
    'No filling applied; paths stop at descending tributary cut sections, not invented lakes or mouths.',
    'Do not extrapolate a short headwater grade unchanged over a 40-100 km trunk or adopt a single aggregate statistic as fidelity.',
    'Source DSM/DTM/cover/datum limitations remain in the accepted source records.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({x['id']:[p['lower_half_grade_m_per_km'] for p in x['profiles']] for x in rows}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
