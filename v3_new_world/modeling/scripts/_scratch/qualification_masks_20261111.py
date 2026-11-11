"""Extend the saved qualification masks for three partial-source reviews.
REUSE CHECK: qualification_masks_20261110.py supplies exclusion and area methods;
qualification_bank_20261111_r2.py supplies hash-bound registered context. This
scratch adaptation handles missing UTM tiles and same-source anchor overlap.
No heights, accepted masks, calibration or production settings are changed.
"""
import sys
import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt, label
from qualification_bank_20261110 import root,b,read,sha,save,arrays
O=b/'district_priority_masks_20261111/out'
def main():
 O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
 inventory=read(b/'district_priority_screen_20261111/out/READBACK.json');land=read(b/'district_priority_landcover_r3_20261111/out/REPORT.json');rows=[];payload={}
 for r in inventory['references']:
  sid=r['id'];lc=next(v for v in land['results'] if v['id']==sid);assert sha(root/r['grid'])==r['grid_sha256'] and sha(root/r['cache'])==r['cache_sha256'] and sha(root/lc['path'])==lc['sha256']
  with rasterio.open(root/r['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)!=0;assert ds.res==(25,25)
  with np.load(root/r['cache']) as f:photo=f['photo'];old=f['prior_anchor'];assert np.array_equal(f['valid'],valid)
  with np.load(root/lc['path']) as f:cover=f['cover'];water=f['water'];built=f['built'];wet=f['wetland']
  dark=(photo[:3].max(axis=0)<55)|(photo[3]<255)
  border=distance_transform_edt(np.pad(valid,1,constant_values=False))[1:-1,1:-1]*25<=1500
  watercut=distance_transform_edt(~(water|wet))*25<=100
  builtcut=distance_transform_edt(~built)*25<=250
  imagecut=distance_transform_edt(~dark)*25<=100
  oldcut=distance_transform_edt(~old)*25<=75 if old.any() else old.copy()
  cuts=[('missing_or_1500m_collar',border),('accepted_anchor_75m_guard',oldcut),('water_wetland_100m_guard',watercut),('built_250m_guard',builtcut)]
  if sid.startswith('uruguay'):
   # Entire visible eastern scanline band is withheld, not just black pixels.
   xx=(np.arange(z.shape[1])+.5)*25-32500;manual=np.broadcast_to(xx[None,:]>=27000,z.shape).copy()
   cuts += [('eastern_scanline_band',manual),('dark_or_missing_imagery_100m_guard',imagecut),('non_grass_crop_cover',~np.isin(cover,[30,40]))]
  else:cuts += [('dark_or_missing_imagery_100m_guard',imagecut),('zero_height_unresolved',z==0),('unclassified_cover',cover==0)]
  candidate=valid.copy();removed={}
  for key,mask in cuts:removed[key]=int((candidate&mask).sum())/1600;candidate&=~mask;payload[sid+'_'+key]=mask
  groups,n=label(candidate,np.ones((3,3),bool));sizes=np.bincount(groups.ravel())[1:];area=int(candidate.sum())/1600
  payload[sid+'_candidate']=candidate;payload[sid+'_valid']=valid;payload[sid+'_prior_anchor']=old;payload[sid+'_water']=water;payload[sid+'_cover']=cover
  counts=lambda m:{str(int(k)):int((m&(cover==k)).sum()) for k in np.unique(cover)}
  row=dict(id=sid,grid=r['grid'],grid_sha256=r['grid_sha256'],cache=r['cache'],cache_sha256=r['cache_sha256'],landcover=lc['path'],landcover_sha256=lc['sha256'],raw_numeric_km2=int(valid.sum())/1600,candidate_km2=area,removed_sequential_km2=removed,components=int(n),largest_component_km2=int(sizes.max())/1600 if sizes.size else 0,valid_class_cells=counts(valid),missing_class_cells=counts(~valid),candidate_class_cells=counts(candidate),zero_height_km2=int((valid&(z==0)).sum())/1600,zero_height_outside_water_km2=int((valid&(z==0)&~water).sum())/1600,centre_latlon=r['centre_latlon'],height_percentiles_m=np.percentile(z[candidate],[0,5,50,95,100]).tolist(),newly_admitted_area_km2=0,status='PROVISIONAL_EXCLUSION_PROPOSAL' if sid.startswith('uruguay') else 'DIAGNOSTIC_ONLY_NOT_QUALIFIED')
  assert not (candidate&old).any() and np.isfinite(z[candidate]).all();rows.append(row)
 p=O/'review_masks.npz';arrays(p,**payload);extra=rows[0]['candidate_km2'];total=6920.196875+extra
 report=dict(status='AWAITING_REVIEW_NOT_ADMITTED',references=rows,mask_path=str(p.relative_to(root)),mask_sha256=sha(p),accepted_mask_sha256=inventory['accepted_mask_sha256'],accepted_area_km2=6920.196875,proposed_A1_extra_km2=extra,potential_total_km2=total,potential_shortfall_km2=max(0,7774-total),potential_USGS_share=6416.196875/total,source_count_unchanged=8,guard_note='Conservative review choices, not universal scientific thresholds; pixel-area accounting, not independent parcel survey.',layouts=0,terrain_attempts=0,physical_steps=0)
 save(O/'READBACK.json',report);print(report)
if __name__=='__main__':main()
