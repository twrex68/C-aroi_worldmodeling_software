"""Independent saved-crop and observation checks, without remote reads.
REUSE: verify_gedi_expansion_20261111 identity checks; manual four-corner
bilinear evaluation is independent of the producer's scipy interpolation.
"""
from pathlib import Path
import sys,json,hashlib,math
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'gedi_pairing_verify_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
import rasterio
from pyproj import Transformer
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(B/'gedi_pairing_plan_20261111/out/PLAN.json');report=read(B/'gedi_pairing_crops_r2_20261111/out/REPORT.json');assert not report['unattempted']
assert sha(Path(plan['source']))==plan['source_sha256']
with np.load(plan['source']) as f:raw={k:f[k] for k in f.files}
lookup={int(s):i for i,s in enumerate(raw['shot_number'])};checks=[];ids=[];physical=[]
for selected,row in zip(plan['windows'],report['results'],strict=True):
 assert row['id']==selected['id'] and row['status']=='PAIRED_DIAGNOSTIC_NOT_CALIBRATED' and not row['qualified']
 arrays=[]
 for key in ('native_source','landcover_source'):
  meta=row[key];p=Path(meta['path']);assert sha(p)==meta['sha256']
  with rasterio.open(p) as ds:
   assert ds.crs.to_epsg()==4326 and list(ds.shape)==meta['shape'] and list(ds.transform)==meta['transform']
   assert ds.transform.a==meta['original_transform'][0] and ds.transform.e==meta['original_transform'][4]
   assert max(meta['native_spacing_m'])<=50
   arrays.append((ds.read(1),ds.read_masks(1)!=0,ds.transform))
   for name in ds.files:
    q=Path(name);physical.append(dict(path=str(q.relative_to(R)),sha256=sha(q),bytes=q.stat().st_size))
 z,zv,zt=arrays[0];lc,lv,lt=arrays[1];p=Path(row['pairs']);assert sha(p)==row['pairs_sha256']
 with np.load(p) as f:d={k:f[k] for k in f.files}
 assert set(map(int,d['shot_number']))==set(selected['shot_numbers']);ids.extend(map(int,d['shot_number']))
 ix=np.array([lookup[int(s)] for s in d['shot_number']]);assert np.array_equal(d['ground'],raw['ground_egm2008_tidefree'][ix])
 assert np.array_equal(d['lat'],raw['lat_lowestmode'][ix]) and np.array_equal(d['lon'],raw['lon_lowestmode'][ix])
 assert np.array_equal(d['orbit'],raw['orbit'][ix]) and np.array_equal(d['holdout'],d['orbit']%5==0)
 errors=[]
 for i,(lon,lat) in enumerate(zip(d['lon'],d['lat'])):
  cx=(lon-zt.c)/zt.a;ry=(lat-zt.f)/zt.e;x=cx-.5;y=ry-.5;x0=math.floor(x);y0=math.floor(y);fx=x-x0;fy=y-y0
  expected=(1-fy)*((1-fx)*float(z[y0,x0])+fx*float(z[y0,x0+1]))+fy*((1-fx)*float(z[y0+1,x0])+fx*float(z[y0+1,x0+1]))
  errors.append(abs(expected-d['native_surface'][i]));assert errors[-1]<1e-6
  nr=math.floor(ry);nc=math.floor(cx);cr=math.floor((lat-lt.f)/lt.e);cc=math.floor((lon-lt.c)/lt.a)
  full=bool(zv[nr-1:nr+2,nc-1:nc+2].all());patch=lc[cr-1:cr+2,cc-1:cc+2]
  assert patch.shape==(3,3) and d['landcover'][i]==lc[cr,cc]
  assert d['kept'][i]==(full and not any(int(v) in (0,50,80) for v in patch.ravel()))
 assert np.array_equal(d['residual'],d['native_surface']-d['ground'])
 for label,mask in [('kept',d['kept']),('development',d['kept']&~d['holdout']),('holdout',d['kept']&d['holdout'])]:
  s=row[label];a=d['residual'][mask];assert len(a)==s['shots'] and len(np.unique(d['orbit'][mask]))==s['orbits']
  if len(a):assert abs(float(np.median(a))-s['median_m'])<1e-10
 gp=Path(row['grid_50m']);assert sha(gp)==row['grid_50m_sha256']
 with rasterio.open(gp) as ds:
  grid=ds.read(1);assert ds.shape==(100,100) and ds.res==(50,50) and ds.crs.to_epsg()==selected['epsg']
  assert list(ds.bounds)==selected['bounds_utm'] and (grid!=ds.nodata).all() and np.isfinite(grid).all()
  assert grid.min()>=z[zv].min()-1e-3 and grid.max()<=z[zv].max()+1e-3
 checks.append(dict(id=row['id'],checked_shots=len(d['shot_number']),kept=int(d['kept'].sum()),holdout=int((d['kept']&d['holdout']).sum()),maximum_interpolation_difference_m=max(errors),retained_spacing_m=50))
assert len(checks)==5 and len(ids)==len(set(ids))
out=dict(passed=True,windows=checks,unique_selected_shots=len(ids),kept_shots=sum(x['kept'] for x in checks),holdout_shots=sum(x['holdout'] for x in checks),physical_crop_files=physical,qualified=False,limitations='Checks identity, saved geometry, observation custody and independent interpolation. Does not qualify datum, imagery, infill, canopy corrections or held-out calibration. No remote crop reread.')
(O/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k not in ('physical_crop_files','windows')}))
