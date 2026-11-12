"""Independent saved-crop and observation checks, without remote reads.
REUSE: verify_gedi_expansion_20261111 identity checks; manual four-corner
bilinear evaluation is independent of the producer's scipy interpolation.
"""
from pathlib import Path
import sys,json,hashlib,math
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_calibration_verify_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
import rasterio
from pyproj import Transformer
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(B/'feedback_calibration_plan_r3_20261111/out/PLAN.json');report=read(B/'feedback_calibration_crops_r2_20261111/out/REPORT.json');assert not report['unattempted']
assert sha(Path(plan['source']))==plan['source_sha256']
with np.load(plan['source']) as f:raw={k:f[k] for k in f.files}
lookup={int(s):i for i,s in enumerate(raw['shot_number'])};checks=[];ids=[];physical=[]
for selected,row in zip(plan['windows'],report['results'],strict=True):
 assert row['id']==selected['id'] and row['status']=='HELDOUT_DIAGNOSTIC_NOT_QUALIFIED' and not row['qualified']
 arrays=[]
 for key in ('native_source','landcover_source'):
  meta=row[key];p=Path(meta['path']);assert sha(p)==meta['sha256']
  with rasterio.open(p) as ds:
   assert ds.crs.to_epsg()==4326 and list(ds.shape)==meta['shape'] and list(ds.transform)==meta['transform']
   for part in meta.get('parts',[meta]):
    assert ds.transform.a==part['original_transform'][0] and ds.transform.e==part['original_transform'][4]
    assert max(part['native_spacing_m'])<=50 and sha(Path(part['path']))==part['sha256']
    if 'parts' in meta:
     with rasterio.open(part['path']) as src:
      a=src.read(1);offset=(~ds.transform)*(src.transform.c,src.transform.f);x,y=map(lambda n:int(round(n)),offset)
      np.testing.assert_array_equal(ds.read(1)[y:y+a.shape[0],x:x+a.shape[1]],a)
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
  grid=ds.read(1);assert ds.shape==(200,200) and ds.res==(50,50) and ds.crs.to_epsg()==selected['epsg']
  assert list(ds.bounds)==selected['bounds_utm'] and (grid!=ds.nodata).all() and np.isfinite(grid).all()
  assert grid.min()>=z[zv].min()-1e-3 and grid.max()<=z[zv].max()+1e-3
 fit=read(Path(row['frozen_fit']));assert sha(Path(row['frozen_fit']))==row['frozen_fit_sha256']
 dev=d['kept']&~d['holdout'];val=d['kept']&d['holdout']
 assert set(fit['development_shots'])==set(map(int,d['shot_number'][dev]))
 def quantile(values,p):
  a=sorted(float(v) for v in values);pos=(len(a)-1)*p;lo=int(math.floor(pos));hi=int(math.ceil(pos));return a[lo]+(a[hi]-a[lo])*(pos-lo)
 bias=quantile(d['residual'][dev],.5);radius=quantile(abs(d['residual'][dev]-bias),.95)
 assert abs(fit['bias_m']-bias)<1e-10 and abs(fit['development_95_abs_radius_m']-radius)<1e-10
 for group,mask in [(row['validation'],val)]+[(row['by_orbit'][str(int(o))],d['kept']&(d['orbit']==o)) for o in np.unique(d['orbit'][d['kept']])]+[(row['validation_by_cover'][str(int(c))],val&(d['landcover']==c)) for c in np.unique(d['landcover'][val])]:
  a=d['residual'][mask]-bias;med=quantile(a,.5)
  assert abs(group['corrected_median_m']-med)<1e-9 and abs(group['corrected_p95_abs_m']-quantile(abs(a),.95))<1e-9
  assert abs(group['corrected_nmad_m']-1.4826*quantile(abs(a-med),.5))<1e-9
  coverage=sum(abs(float(v))<=radius for v in a)/len(a)
  assert abs(group['empirical_95_interval_coverage']-coverage)<1e-12
 assert row['support_screen_pass']==(len(set(d['orbit'][dev]))>=3 and len(set(d['orbit'][val]))>=2)
 checks.append(dict(id=row['id'],checked_shots=len(d['shot_number']),kept=int(d['kept'].sum()),holdout=int((d['kept']&d['holdout']).sum()),maximum_interpolation_difference_m=max(errors),retained_spacing_m=50))
assert len(checks)==5 and len(ids)==len(set(ids))
from world_model.gedi_calibration import shot_membership
oracle=np.fromiter((int(s) in set(ids) for s in raw['shot_number']),dtype=bool,count=len(raw['shot_number']))
assert np.array_equal(shot_membership(raw['shot_number'],ids),oracle)
out=dict(passed=True,windows=checks,unique_selected_shots=len(ids),kept_shots=sum(x['kept'] for x in checks),holdout_shots=sum(x['holdout'] for x in checks),physical_crop_files=physical,qualified=False,limitations='Checks identity, saved geometry, observation custody and independent interpolation. Also independently checks development-only fits, held-out/orbit/cover statistics and empirical coverage. Does not qualify datum, imagery, infill or transferable canopy corrections. No remote crop reread.')
(O/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k not in ('physical_crop_files','windows')}))
