"""Measure source capacity and survey-boundary evidence, preserving held masks.
REUSE: saved numeric grids, qualification masks and registered_image. This is
an Earth-source mosaic and diagnostic, not composition of Cëaroi terrain.
"""
import sys
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt
from qualification_bank_20261110 import root,b,read,sha,save,arrays,registered_image
O=b/'district_qualification_capacity_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
inventory=read(b/'district_priority_screen_20261111/out/READBACK.json');land=read(b/'district_priority_landcover_r3_20261111/out/REPORT.json');imagefolder=b/'district_qualification_context_r4_20261111/out';images=read(imagefolder/'manifest.json');rows=[]
prior_path=b/'district_priority_masks_20261111/out/review_masks.npz';prior_sha=sha(prior_path)
with np.load(prior_path) as f:kept=f['uruguay_lomadas_expanded_candidate'].copy()
for r in inventory['references']:
 sid=r['id'];assert sha(root/r['grid'])==r['grid_sha256'];lc=next(x for x in land['results'] if x['id']==sid);assert sha(root/lc['path'])==lc['sha256']
 with rasterio.open(root/r['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)!=0;t=ds.transform;crs=ds.crs;profile=ds.profile
 with np.load(root/r['cache']) as f:old=f['prior_anchor'];photo=f['photo']
 with np.load(root/lc['path']) as f:cover=f['cover'];water=f['water'];wet=f['wetland'];built=f['built']
 ir=next((a for a in images['assets'] if a['id']==sid+'_imagery'),None)
 if ir:photo=registered_image(imagefolder,'raw_gis_assets.zip',ir,t,crs,z.shape)
 row=dict(id=sid,original_grid=r['grid'],original_sha256=r['grid_sha256'],grid=r['grid'],grid_sha256=r['grid_sha256'],transform=list(t),crs_wkt=crs.to_wkt(),centre_latlon=r['centre_latlon'],imagery=ir if ir else r['imagery'],modern_imagery_available=bool(ir),landcover=lc['path'],landcover_sha256=lc['sha256'],newly_admitted_km2=0)
 payload=dict(photo=photo,valid=valid,prior_anchor=old,cover=cover,water=water)
 if sid.startswith('uruguay'):
  original_z=z.copy();original_valid=valid.copy();supp=b/'district_qualification_supplement_20261111/out/uruguay_lomadas_expanded.tif'
  with rasterio.open(supp) as ds:
   assert ds.transform==t and ds.crs==crs and ds.shape==z.shape
   zs=ds.read(1);vs=ds.read_masks(1)!=0
  add=vs&~valid;z[add]=zs[add];valid|=vs;assert np.array_equal(z[original_valid],original_z[original_valid])
  p=O/'uruguay_combined_source_25m.tif';profile.update(driver='GTiff',compress='deflate',tiled=True,nodata=-9999.)
  with rasterio.open(p,'w',**profile) as dst:dst.write(np.where(valid,z,-9999).astype('float32'),1)
  with rasterio.open(p) as ds:assert np.array_equal(ds.read(1)[original_valid],original_z[original_valid]);assert np.array_equal(ds.read_masks(1)!=0,valid)
  border=distance_transform_edt(np.pad(valid,1,constant_values=False))[1:-1,1:-1]*25<=1500
  oldcut=distance_transform_edt(~old)*25<=75;watercut=distance_transform_edt(~(water|wet))*25<=100;builtcut=distance_transform_edt(~built)*25<=250
  dark=(photo[:3].max(axis=0)<55)|(photo[3]<255);imagecut=distance_transform_edt(~dark)*25<=100
  eligible=valid&~border&~oldcut&~watercut&~builtcut&np.isin(cover,[30,40])&~imagecut
  # Kept candidate is immutable. Extra capacity is a separate diagnostic only.
  payload.update(valid=valid,original_valid=original_valid,new_numeric=add,kept_candidate=kept,diagnostic_eligible=eligible,kept_image_concern=kept&imagecut)
  row.update(grid=str(p.relative_to(root)),grid_sha256=sha(p),supplement=str(supp.relative_to(root)),supplement_sha256=sha(supp),new_numeric_km2=int(add.sum())/1600,kept_candidate_km2=int(kept.sum())/1600,kept_image_concern_km2=int((kept&imagecut).sum())/1600,diagnostic_capacity_km2=int(eligible.sum())/1600,diagnostic_additional_outside_kept_km2=int((eligible&~kept).sum())/1600,diagnostic_kept_not_selected_km2=int((kept&~eligible).sum())/1600,diagnostic_shortfall_km2=max(0,7774-6920.196875-int(eligible.sum())/1600),diagnostic_USGS_share=6416.196875/(6920.196875+int(eligible.sum())/1600),accepted_heights_preserved=True)
 elif sid.startswith('haiti'):
  boundary=next(a for a in images['assets'] if a['id']=='haiti_official_boundary');p=root/boundary['path'];assert sha(p)==boundary['sha256'];geo=read(p)
  shapes=[(transform_geom('EPSG:4326',crs,f['geometry']),1) for f in (geo['features'] if geo['type']=='FeatureCollection' else [geo]) if f.get('geometry')]
  inside=rasterize(shapes,out_shape=z.shape,transform=t,fill=0,dtype='uint8',all_touched=False).astype(bool)
  zeros=valid&(z==0)&~water
  payload.update(survey_footprint=inside,zero_nonwater=zeros,zero_inside=zeros&inside,zero_outside=zeros&~inside)
  row.update(boundary=boundary,zero_nonwater_km2=int(zeros.sum())/1600,zero_nonwater_inside_survey_km2=int((zeros&inside).sum())/1600,zero_nonwater_outside_survey_km2=int((zeros&~inside).sum())/1600,survey_inside_frame_km2=int(inside.sum())/1600,boundary_note='Provider catalogue footprint, cell-centre rasterization; not an exact survey edge or shoreline.')
 else:
  row.update(missing_cells=int((~valid).sum()),missing_forest_cells=int((~valid&(cover==10)).sum()),numeric_fraction=float(valid.mean()))
 row['raw_numeric_km2']=int(valid.sum())/1600;cache=O/(sid+'.npz');arrays(cache,**payload);row.update(cache=str(cache.relative_to(root)),cache_sha256=sha(cache));rows.append(row)
assert sha(prior_path)==prior_sha
save(O/'REPORT.json',dict(references=rows,kept_mask_path=str(prior_path.relative_to(root)),kept_mask_sha256=prior_sha,accepted_area_km2=6920.196875,accepted_shortfall_km2=853.803125,qualified_new_sources=0,layouts=0,terrain_attempts=0,calibrated_DSM_weights=False))
print([{k:v for k,v in r.items() if k.endswith('_km2') or k in ['id','modern_imagery_available']} for r in rows])
