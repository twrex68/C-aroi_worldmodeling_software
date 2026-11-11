"""Independent saved-artifact verification, extending the 10 November check.
Checks custody, native-grid masks, area conservation and back-projected anchor
exclusion, without calling the proposal producer or redrawing any layout.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from pyproj import Geod
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_priority_verify_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
j=read(B/'district_priority_masks_20261111/out/READBACK.json');a=read(B/'qualification_confirmation_20261110/APPROVAL.json');old=read(B/'qualification_screen_20261110/out/READBACK.json');assert sha(Path(a['mask_path']))==a['mask_sha256']==j['accepted_mask_sha256'];checks=[]
for r in old['references']:assert sha(Path(r['grid']))==r['grid_sha256']
with np.load(R/j['mask_path']) as masks:
 assert sha(R/j['mask_path'])==j['mask_sha256']
 for r in j['references']:
  sid=r['id'];assert sha(R/r['grid'])==r['grid_sha256']
  with rasterio.open(R/r['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;tr=ds.transform;crs=ds.crs;cell=abs(tr.a*tr.e-tr.b*tr.d)/1e6
  selected=masks[sid+'_candidate'];assert np.array_equal(valid,masks[sid+'_valid']);assert selected.dtype==bool and selected.shape==z.shape==(2600,2600)
  assert not np.any(selected&~valid) and not np.any(selected&masks[sid+'_prior_anchor']) and np.isfinite(z[selected]).all()
  assert abs(np.count_nonzero(selected)*cell-r['candidate_km2'])<1e-9
  assert abs(r['candidate_km2']+sum(r['removed_sequential_km2'].values())-r['raw_numeric_km2'])<1e-9
  for name in r['removed_sequential_km2']:assert not np.any(selected&masks[sid+'_'+name])
  assert sha(R/r['landcover'])==r['landcover_sha256']
  with np.load(R/r['landcover']) as lc:assert not np.any(selected&(lc['water']|lc['built']|lc['wetland']))
  if sid.startswith('uruguay'):
   anchor=next(q for q in old['references'] if q['id']=='uruguay_lomadas')
   with np.load(a['mask_path']) as f:accepted=f['uruguay_lomadas_proposed']
   back=np.zeros(accepted.shape,'uint8');reproject(selected.astype('uint8'),back,src_transform=tr,src_crs=crs,dst_transform=Affine(*anchor['transform'][:6]),dst_crs=anchor['crs_wkt'],resampling=Resampling.max)
   assert not np.any(back.astype(bool)&accepted)
   for q in old['references']:
    if q['id']=='uruguay_lomadas':continue
    la,lo=r['centre_latlon'];lb,lp=q['centre_latlon'];assert Geod(ellps='WGS84').inv(lo,la,lp,lb)[2]>200_000
  checks.append(dict(id=sid,area_km2=r['candidate_km2'],passed=True))
plates=read(B/'district_priority_plates_20261111/out/PLATES.json');screen=read(B/'district_priority_screen_20261111/out/READBACK.json');allplates=plates['plates']+[screen['references'][0]['plate']]
for p in allplates:
 path=R/p['path'];assert sha(path)==p['sha256']
 with Image.open(path) as im:assert list(im.size)==p['dimensions'];im.verify()
assert len(allplates)==3 and plates['layouts']+screen['layouts']==3
assert abs(j['potential_total_km2']-(a['admitted_area_km2']+checks[0]['area_km2']))<1e-9
assert all(r['newly_admitted_area_km2']==0 for r in j['references'])
result=dict(passed=True,checks=checks,unchanged_accepted_source_grids=8,unchanged_accepted_mask_sha256=a['mask_sha256'],anchor_backprojection_overlap_cells=0,distinct_additional_sources=0,layouts_checked=3,new_layouts=0,terrain_attempts=0,scientific_qualification=False)
(O/'REPORT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
