"""Independent saved-source verification, no call into the proposal producer."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
import rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_verify_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
j=read(B/'district_qualification_capacity_r2_20261111/out/REPORT.json');a=read(B/'qualification_confirmation_20261110/APPROVAL.json');old=read(B/'qualification_screen_20261110/out/READBACK.json');assert sha(Path(a['mask_path']))==a['mask_sha256'];assert sha(R/j['kept_mask_path'])==j['kept_mask_sha256'];checks=[]
for r in old['references']:assert sha(Path(r['grid']))==r['grid_sha256']
for r in j['references']:
 for path,key in [('grid','grid_sha256'),('original_grid','original_sha256'),('cache','cache_sha256'),('landcover','landcover_sha256')]:assert sha(R/r[path])==r[key]
 with rasterio.open(R/r['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;tr=ds.transform;crs=ds.crs;cell=abs(tr.a*tr.e-tr.b*tr.d)/1e6;assert ds.res==(25,25)
 with np.load(R/r['cache']) as f:c={k:f[k] for k in f.files}
 assert np.array_equal(valid,c['valid']);assert abs(valid.sum()*cell-r['raw_numeric_km2'])<1e-8;assert r['newly_admitted_km2']==0
 if r['id'].startswith('uruguay'):
  with rasterio.open(R/r['original_grid']) as ds:oz=ds.read(1);ov=ds.read_masks(1)>0;assert ds.transform==tr and ds.crs==crs
  with rasterio.open(R/r['supplement']) as ds:sz=ds.read(1);sv=ds.read_masks(1)>0;assert ds.transform==tr and ds.crs==crs
  assert np.array_equal(z[ov],oz[ov]);assert np.array_equal(z[sv&~ov],sz[sv&~ov]);assert np.array_equal(valid,ov|sv);assert abs((sv&~ov).sum()*cell-r['new_numeric_km2'])<1e-8
  with np.load(R/j['kept_mask_path']) as f:assert np.array_equal(c['kept_candidate'],f['uruguay_lomadas_expanded_candidate'])
  assert c['kept_candidate'].sum()==926089;assert not (c['kept_candidate']&~ov).any()
  anchor=next(x for x in old['references'] if x['id']=='uruguay_lomadas')
  with np.load(a['mask_path']) as f:accepted=f['uruguay_lomadas_proposed']
  for name in ['kept_candidate','diagnostic_eligible']:
   back=np.zeros(accepted.shape,'uint8');reproject(c[name].astype('uint8'),back,src_transform=tr,src_crs=crs,dst_transform=Affine(*anchor['transform'][:6]),dst_crs=anchor['crs_wkt'],resampling=Resampling.max);assert not (back.astype(bool)&accepted).any()
  assert abs(c['diagnostic_eligible'].sum()*cell-r['diagnostic_capacity_km2'])<1e-8
  with np.load(R/r['landcover']) as f:assert not (c['diagnostic_eligible']&(f['water']|f['built']|f['wetland'])).any()
 elif r['id'].startswith('haiti'):
  assert sha(R/r['boundary']['path'])==r['boundary']['sha256'];assert not (c['zero_inside']&c['zero_outside']).any();assert np.array_equal(c['zero_inside']|c['zero_outside'],c['zero_nonwater']);assert np.array_equal(c['zero_nonwater'],valid&(z==0)&~c['water'])
  assert abs(c['zero_inside'].sum()*cell-r['zero_nonwater_inside_survey_km2'])<1e-8;assert abs(c['zero_outside'].sum()*cell-r['zero_nonwater_outside_survey_km2'])<1e-8
 else:assert np.count_nonzero(~valid)==r['missing_cells'];assert np.count_nonzero(~valid&(c['cover']==10))==r['missing_forest_cells']
 checks.append(dict(id=r['id'],passed=True))
plates=read(B/'district_qualification_plates_r2_20261111/out/PLATES.json')
for p in plates['plates']:
 assert sha(R/p['path'])==p['sha256']
 with Image.open(R/p['path']) as im:assert list(im.size)==p['dimensions'];im.verify()
result=dict(passed=True,checks=checks,unchanged_accepted_source_grids=8,unchanged_accepted_mask_sha256=a['mask_sha256'],unchanged_candidate_sha256=j['kept_mask_sha256'],new_heights_only_previously_missing_cells=True,anchor_backprojection_overlap_cells=0,layouts_checked=3,new_layouts=0,terrain_attempts=0,scientific_qualification=False)
(O/'REPORT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
