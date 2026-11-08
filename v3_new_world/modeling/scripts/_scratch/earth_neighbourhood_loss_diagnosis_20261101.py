"""Diagnose the AUTHOR-REJECTED F69 fields and original source-unit censoring.
REUSE CHECK: saved F69 maps, accepted 75-m bank/bindings, F5 band definition.
No changed field, relaxed gate, new source or terrain attempt is produced.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'neighbourhood_loss_diagnosis_20261101';out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
check=read(ev/'neighbourhood_control_check_20261101_r2/READBACK.json');plan=read(ev/'earth_placement_20261101/PLACEMENT.json');geom=G.sheet_geom('lp',frame=plan['frame']);lat,_=geom.latlon(np.arange(plan['frame']['H'],dtype=float),np.zeros(plan['frame']['H']));dx=1000*M.ew_km_per_deg(lat)*plan['frame']['dlon_deg'];dy=plan['north_step_m'];maps=[]
with np.load(ev/'neighbourhood_control_check_20261101_r2/diagnostic_maps.npz') as data:
 for r in check['records']:
  p=r['placement'];y0,y1,x0,x1=p['bbox_yxyx'];tx=np.arange(x1-x0+2)-(x1-x0+1)*.5;ty=-((np.arange(y1-y0+2)-(y1-y0+1)*.5)*dy)
  target=np.stack((np.broadcast_to(tx,(len(ty),len(tx)))*dx[y0-1:y1+1,None],np.broadcast_to(ty[:,None],(len(ty),len(tx)))),axis=-1);mapped=data[str(r['placement_id'])+'_map'];sv=[];det=[]
  for tri in ((0,1,2),(0,2,3)):
   def edges(v):
    c=(v[:-1,:-1],v[:-1,1:],v[1:,1:],v[1:,:-1]);return np.stack((c[tri[1]]-c[tri[0]],c[tri[2]]-c[tri[0]]),axis=-1)
   j=edges(mapped)@np.linalg.inv(edges(target));sv.append(np.linalg.svd(j,compute_uv=False).reshape(-1,2));det.append(np.linalg.det(j).ravel())
  sv=np.concatenate(sv);det=np.concatenate(det)
  maps.append(dict(reference_id=r['reference_id'],placement_id=r['placement_id'],singular_max_p50_p95_max=np.percentile(sv[:,0],[50,95,100]).tolist(),source_footprint_axis_for_75m_cell_p50_p95_max_m=np.percentile(75*sv[:,0],[50,95,100]).tolist(),source_area_ratio_p05_p50_p95_max=np.percentile(det,[5,50,95,100]).tolist(),expanded_source_footprint_share=float(np.mean(sv[:,0]>1)),scope='Compression of source features into output cells; old effective-source-pitch guard only bounded the opposite direction.'))
refs=read(ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json')['references'];source=[]
with np.load(ev/'earth_sampling_20261101/sampled_sources.npz') as data,np.load(ev/'branch_profile_20261101/composition/source_bindings.npz') as bindings:
 for ref in refs:
  ident=ref['id'];z=data[ref['source_key']];receiver=bindings[ident+'_receivers'].ravel();labels=bindings[ident+'_labels'];eligible=np.zeros(z.shape,bool);eligible[5:-5,5:-5]=True;own=eligible.ravel();complete=own.copy();area=np.ones(z.size)
  for i in np.argsort(-z.ravel(),kind='stable'):
   q=receiver[i]
   if q>=0:complete[q]=complete[q] and complete[i];area[q]+=area[i]
  local=np.arange(z.size);inside=(receiver>=0)&own;inside[inside]&=own[receiver[inside]];local[inside]=receiver[inside]
  for _ in range(z.size.bit_length()+1):local=local[local]
  _,counts=np.unique(local[own],return_counts=True);covered=labels.ravel()>0;upper=own&(area>=np.percentile(area[own],90))
  broad=ndimage.gaussian_filter(z.astype(float),2)-ndimage.gaussian_filter(z.astype(float),4)
  source.append(dict(reference_id=ident,eligible_cells=int(own.sum()),complete_tree_covered_cells=int(np.sum(own&covered)),boundary_ancestor_cells=int(np.sum(own&~complete)),top_decile_local_accumulation_cells=int(upper.sum()),top_decile_cells_excluded_from_complete_trees=int(np.sum(upper&~covered)),original_maximum_tree_cells=max(f['cells'] for f in ref['inventory']['features']),local_censored_basin_cell_percentiles=np.percentile(counts,[0,50,90,100]).tolist(),censored_local_basins=len(counts),broad_band_energy_share_on_excluded_cells=float(np.sum(broad.ravel()[own&~covered]**2)/np.sum(broad.ravel()[own]**2)),scope='Source support inventory only. Censored local basins are not complete watersheds and are NOT admitted source units.'))
result=dict(status='AUTHOR_REJECTED_FIELD_DIAGNOSIS_NOT_ADMISSION',maps=maps,sources=source,terrain_attempts=0,layouts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
