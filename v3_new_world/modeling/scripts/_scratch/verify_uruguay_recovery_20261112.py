"""Independent readback: exact source cells, monotonic exclusions, native lineage.
Uses a simultaneous union of saved cuts, separate from sequential production.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine,from_bounds
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);O=ap.parse_args().out;O.mkdir()
rp=B/'urq12/out/REPORT.json';r=read(rp);ir=read(B/'uri12/out/REPORT.json');nr=read(B/'uruguay_missing_support_20261112/out/REPORT.json')['results'][0]
assert sha(R/r['package']['path'])==r['package']['sha256']
with np.load(R/r['package']['path']) as f:a={k:f[k] for k in f.files}
with rasterio.open(R/ir['old_source']['path']) as ds:old=ds.read(1);ov=ds.read_masks(1)>0;t=ds.transform;crs=ds.crs
with rasterio.open(R/ir['new_source']['path']) as ds:new=ds.read(1);nv=ds.read_masks(1)>0;assert ds.transform==t and ds.crs==crs
take=nv&~ov;take[:300]=False;take[2300:]=False;take[:,:300]=False;take[:,2300:]=False
assert np.array_equal(a['height_m'][ov],old[ov]) and np.array_equal(a['height_m'][take],new[take])
assert np.array_equal(a['valid'],ov|take) and int(take.sum())/1600==ir['new_numeric_km2']
assert all(abs(f['native_step_upper_m']-2.5)<1e-6 and f['used_overview_factor']==1 and not f['overview_factors'] for f in nr['source_files'] if not f.get('failure'))
cuts=np.zeros(ov.shape,bool)
for k in a:
 if k.endswith('_cut'):cuts|=a[k]
expect=a['valid']&a['image_coverage']&~cuts
assert np.array_equal(expect,a['candidate']);assert int(expect.sum())/1600==r['candidate_km2']
assert not (expect&a['previous_observed_holds']).any()
for row in r['feature_receipts']:assert sha(R/row['path'])==row['sha256']
lc=read(B/'url12/out/REPORT.json');ids=set(read(R/lc['prior_ids']['path'])['objectIds']);features=read(R/lc['result']['path'])['features'];assert len(ids)==len(features)==1515 and ids=={f['properties']['OBJECTID'] for f in features}
pixels=0
for row in ir['assets']:
 if 'path' not in row:continue
 p=R/row['path'];assert sha(p)==row['sha256']
 if 'new_numeric_km2' not in row:continue
 with Image.open(p) as im:raw=np.asarray(im.convert('RGBA'))
 y0,y1,x0,x1=row['bbox_yxyx'];dst=np.zeros((4,y1-y0,x1-x0),'uint8')
 # A four-band warp differs from the producer's band-by-band path.
 reproject(raw.transpose(2,0,1),dst,src_transform=from_bounds(*row['bbox_wgs84'],1600,1600),src_crs=4326,dst_transform=t*Affine.translation(x0,y0),dst_crs=crs,resampling=Resampling.average,num_threads=1)
 assert np.array_equal(a['photo'][:,y0:y1,x0:x1],dst)
 pixels+=(y1-y0)*(x1-x0)
blocks=0
for rows in r['neighborhoods'].values():
 for row in rows:
  y,x,n=row['row'],row['col'],row['step'];v=a['height_m'][y:y+n,x:x+n]
  assert a['valid'][y:y+n,x:x+n].all()
  values=np.sort(v.ravel().astype(float));q=[]
  for p in (.05,.95):index=(len(values)-1)*p;i=int(index);q.append(values[i]+(values[min(i+1,len(values)-1)]-values[i])*(index-i))
  assert abs(q[1]-q[0]-row['relief_p95_p05_m'])<.0001;blocks+=1
out=dict(passed=True,producer_report_sha256=sha(rp),package=r['package'],old_height_cells_checked=int(ov.sum()),new_height_cells_checked=int(take.sum()),native_sources_checked=sum(not f.get('failure') for f in nr['source_files']),source_failures=sum(bool(f.get('failure')) for f in nr['source_files']),registered_image_pixels_checked=pixels,feature_ids_checked=len(ids),neighborhoods_checked=blocks,candidate_km2=r['candidate_km2'],historical_inputs_unchanged=True,layouts=0)
(O/'REPORT.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
