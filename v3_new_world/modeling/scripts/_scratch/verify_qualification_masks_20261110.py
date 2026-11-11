"""Independent saved-mask accounting and preservation checks, without rendering."""
from pathlib import Path
import hashlib, json, math, os
import numpy as np
from PIL import Image
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from rasterio.transform import Affine
root=Path(__file__).resolve().parents[4];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=b/'qualification_verify_20261110/out';out.mkdir();out.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
report=read(b/'qualification_masks_20261110/out/READBACK.json');inv=read(b/'qualification_screen_20261110/out/READBACK.json')
p=b/'qualification_masks_20261110/out/proposed_masks.npz';assert sha(p)==report['mask_sha256']
totals={};checked=[];prior_total=0
with np.load(p) as f:
 for row in report['references']:
  ident=row['id'];spec=row['source_spec'];meta=next(r for r in inv['references'] if r['id']==ident)
  grid=Path(row['grid']);assert sha(grid)==row['grid_sha256'];m=f[ident+'_proposed'];water=f[ident+'_water']
  with np.load(grid) as d:z=d['height_m'];old=d['previous_approved'] if 'previous_approved' in d.files else np.zeros(z.shape,bool)
  assert m.dtype==bool and m.shape==z.shape and np.array_equal(old,f[ident+'_prior_approved'])
  assert np.isfinite(z[m]).all() and not np.any(m&water)
  # Sum per-row integer cell counts, separately from the producer's aggregate.
  cells=sum(int(np.count_nonzero(line)) for line in m);area=cells/1600
  assert cells==row['selected_cells'] and abs(area-row['proposed_area_km2'])<1e-9
  assert abs(row['before_cuts_km2']-sum(row[k] for k in ['proposed_area_km2','manual_cut_area_km2','mapped_water_cut_area_km2','missing_image_cut_area_km2']))<1e-8
  yy,xx=np.nonzero(m);east=(xx+.5)*.025-z.shape[1]*.0125;north=z.shape[0]*.0125-(yy+.5)*.025
  if spec.get('preserve_previous'):assert np.array_equal(m,old)
  else:
   membership=np.zeros(cells,bool)
   for x0,y0,x1,y1 in spec['include_boxes_km']:membership|=(east>=x0)&(east<x1)&(north>=y0)&(north<y1)
   assert membership.all()
   for x0,y0,x1,y1 in spec['exclude_boxes_km']:assert not np.any((east>=x0)&(east<x1)&(north>=y0)&(north<y1))
  priorwater=np.zeros(m.shape,bool)
  if ident in ('nebraska_loess','kansas_west','georgia_plain'):
   prior=b/'source_water_inventory_20261106/water_overlap.npz';assert sha(prior)=='dfd90804870a74ad42acdf035faabd5d84b88cf0672bed3debbab35225c73137'
   with np.load(prior) as d:priorwater[240:1760,240:1760]=d[ident+'_mapped_water']
   assert not np.any(m&priorwater)
  features=b/'qualification_context_20261110/out'/(ident+'_features.geojson')
  if features.exists():
   shapes=[(transform_geom('EPSG:4326',meta['crs_wkt'],v['geometry']),1) for v in read(features)['features'] if v['geometry']]
   expected=rasterize(shapes,out_shape=m.shape,transform=Affine(*meta['transform'][:6]),all_touched=True).astype(bool)|priorwater
   assert np.array_equal(expected,water)
  prior_total+=np.count_nonzero(old&~priorwater)/1600
  totals[row['provider']]=totals.get(row['provider'],0)+area;checked.append(ident)
assert len(set(checked))==8 and len(report['bank_no_overlap_pairs'])==28
assert math.isclose(sum(totals.values()),report['total_proposed_area_km2'],abs_tol=1e-9)
assert math.isclose(prior_total,report['existing_approved_dry_area_km2'],abs_tol=1e-9)
for provider,area in totals.items():assert math.isclose(area,report['providers_km2'][provider],abs_tol=1e-9)
for r in report['plates']:
 assert sha(r['path'])==r['sha256']
 with Image.open(r['path']) as pic:assert list(pic.size)==r['dimensions'];pic.verify()
result=dict(status='INDEPENDENT_MASK_READBACK_PASS',sources=checked,provider_areas_km2=totals,total_km2=sum(totals.values()),shortfall_km2=7774-sum(totals.values()),prior_approved_dry_area_km2=prior_total,checked=['original elevation hashes','25 m shape and finite height','per-row integer cell area','cut accounting partition','physical include/exclude boxes','preserved anchor bit equality','accepted water-mask identity and exclusion','fresh water rasterization and union','provider sums','four plate hashes and dimensions'],layouts=0,terrain_attempts=0,physical_steps=0,author_confirmation=False)
with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(result['status'],flush=True)
