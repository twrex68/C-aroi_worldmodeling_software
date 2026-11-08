"""Read-only long-profile scale check; no terrain or new source footprint.
REUSE CHECK: prior reference_profiles measurement, S23 raw drainage, E7
routing-only fill and route3 topology. Sample UNCHANGED GIS heights along
conditioned routes; disclose reversals, conditioning and crop truncation.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_profile_scale_check_20261102';work=ev/'_w_hpsc';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import l3_source_support_v23 as S
import cearoi_erosion_v7 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def accumulate(order,receiver,area):
 total=area.copy();donor=np.full(len(receiver),-1,np.int64)
 for p in order:
  q=receiver[p]
  if q>=0:
   total[q]+=total[p]
   if donor[q]<0 or total[p]>total[donor[q]]:donor[q]=p
 return donor,total
@njit(cache=False)
def runs(order,parent,near,steps):
 length=np.zeros(len(parent))
 for i in range(len(order)-1,-1,-1):
  p=order[i];q=parent[p]
  if q>=0 and near[p]:length[p]=length[q]+steps[p]
 return length
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 src=ev/'source_extent_proposal_20261101_r2';receipt=read(src/'READBACK.json');assert sha(src/'source_context.npz')==receipt['payload_sha256']
 refs=read(ev/'distinct_context_20261101/READBACK.json')['qualification'];rows=[];payload={}
 with np.load(src/'source_context.npz') as d:
  for ref in refs:
   key=ref['id'];z=d[key+'_height_m'];eligible=d[key+'_proposed'];valid=np.isfinite(z);h,w=z.shape
   boundary=~valid;boundary[[0,-1]]=True;boundary[:,[0,-1]]=True
   factors=np.hypot(E.D8_DY,E.D8_DX);filled=E.fill_epsilon(z,boundary,1e-4,factors,False).reshape(z.shape)
   metric={k:np.full(z.shape,v) for k,v in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
   graph=S.raw_drainage_transfer(filled,valid,metric);receiver=graph['receivers'].ravel()
   order,ok=njit(cache=False)(R.kahn_order.py_func)(receiver,valid.ravel());assert ok
   donor,total=accumulate(order,receiver,np.full(z.size,.025**2))
   cuts=np.flatnonzero(eligible.ravel()&(receiver>=0)&~eligible.ravel()[np.maximum(receiver,0)])
   node=int(cuts[np.argmax(total[cuts])]);path=[]
   while node>=0 and eligible.ravel()[node]:path.append(node);node=int(donor[node])
   path=np.array(path[::-1]);yy,xx=np.divmod(path,w);distance=np.r_[0.,np.cumsum(np.hypot(np.diff(yy),np.diff(xx))*25)]
   heights=z.ravel()[path];conditioning=filled.ravel()[path]-heights
   payload[key+'_path']=np.column_stack((yy,xx,distance,heights,conditioning,total[path]))
   rows.append(dict(id=key,length_km=float(distance[-1]/1000),drop_m=float(heights[0]-heights[-1]),mean_grade_m_per_km=float((heights[0]-heights[-1])/distance[-1]*1000),
    route_area_at_cut_km2=float(total[path[-1]]),upstream_donor_leaves_approved_footprint=bool(node>=0),raw_uphill_edges=int(np.sum(np.diff(heights)>0)),
    routing_only_conditioning_max_m=float(conditioning.max()),routing_only_conditioning_percentiles_m=np.percentile(conditioning,[50,90,99]).tolist(),complete_watershed_claimed=False))
 psrc=ev/'holistic_connected_profile_20261102';pr=read(psrc/'READBACK.json');assert sha(psrc/'profile_inputs.npz')==pr['profile_sha256']
 with np.load(psrc/'profile_inputs.npz') as d:base=d['base_m'];held=d['held'];parent=d['parent'].astype(np.int64)
 h,w=base.shape;g=G.sheet_geom('lp',frame=pr['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
 ids=np.flatnonzero(held.ravel()&(parent>=0));q=parent[ids];dy=q//w-ids//w;dx=q%w-ids%w
 steps=np.zeros(base.size);steps[ids]=1000*np.hypot(dy*metric['gyy'].ravel()[ids]+dx*metric['gyx'].ravel()[ids],dy*metric['gxy'].ravel()[ids]+dx*metric['gxx'].ravel()[ids])
 grade=(base.ravel()[ids]-base.ravel()[q])/steps[ids]*1000;near=np.zeros(base.size,bool);near[ids]=np.isclose(grade,.001,rtol=1e-4,atol=1e-8)
 restricted=np.where(held.ravel(),parent,-1);order,ok=njit(cache=False)(R.kahn_order.py_func)(restricted,held.ravel());assert ok
 lengths=runs(order,restricted,near,steps)
 summary=dict(profile_edges=len(ids),numerical_grade_edges=int(near.sum()),numerical_grade_share=float(near.sum()/len(ids)),longest_numeric_grade_run_km=float(lengths.max()/1000),grade_percentiles_m_per_km=np.percentile(grade,[0,50,90,99,100]).tolist())
 with (out/'profiles.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
 report=dict(status='PROFILE_SCALE_DIAGNOSIS_NO_TERRAIN',references=rows,numerical_profile=summary,payload_sha256=sha(out/'profiles.npz'),source_sha256=receipt['payload_sha256'],profile_sha256=pr['profile_sha256'],layouts=0,terrain_attempts=0,
  limitations=['Routing-only conditioning identifies candidate courses; raw GIS heights are sampled unchanged.','Paths stop at approved-footprint boundary; accumulation may include external context and is not a verified complete catchment.','No source slope extrapolation, universal concavity, or physical threshold adopted.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
