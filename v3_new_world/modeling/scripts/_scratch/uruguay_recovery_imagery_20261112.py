"""Preserve old heights, add native-read missing cells, screen with aerial context.
REUSE CHECK: existing r7 retained grid and verified WMS response recipe.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json,sys,time
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir()
sys.stdout=(a.out/'stdout.txt').open('x',buffering=1);sys.stderr=(a.out/'stderr.txt').open('x',buffering=1)
oldp=B/'district_qualification_capacity_r2_20261111/out/uruguay_combined_source_25m.tif'
newrecord=read(B/'uruguay_missing_support_20261112/out/REPORT.json')['results'][0];newp=R/newrecord['grid']
assert sha(newp)==newrecord['grid_sha256']
with rasterio.open(oldp) as old,rasterio.open(newp) as new:
    assert old.transform==new.transform and old.crs==new.crs and old.shape==new.shape
    z=old.read(1);v=old.read_masks(1)>0;n=new.read(1);nv=new.read_masks(1)>0;t=old.transform;crs=old.crs;profile=old.profile
view=np.zeros(v.shape,bool);view[300:2300,300:2300]=True
add=nv&~v&view;overlap=nv&v
delta=(n[overlap]-z[overlap]).astype('float64')
z[add]=n[add];valid=v|add
dest=a.out/'uruguay_reference_source_25m.tif'
with rasterio.open(dest,'w',**profile) as ds:ds.write(z,1)
with rasterio.open(dest) as ds:assert np.array_equal(ds.read(1),z,equal_nan=True)
priorpath=B/'uruguay_final_imagery_r2_20261111/out/MANIFEST.json';assets=[r for r in read(priorpath)['assets'] if 'path' in r];done={r['id'] for r in assets}
todo=[]
for y in range(0,z.shape[0],320):
    for x in range(0,z.shape[1],320):
        y1=min(y+320,z.shape[0]);x1=min(x+320,z.shape[1]);ident=f'r{y}_c{x}'
        count=int(add[y:y1,x:x1].sum())
        if count and ident not in done:
            left,top=t*(x,y);right,bottom=t*(x1,y1)
            todo.append(dict(id=ident,bbox_yxyx=[y,y1,x,x1],bounds_utm=[left,bottom,right,top],new_numeric_km2=count/1600))
todo.sort(key=lambda r:-r['new_numeric_km2']);deadline=time.monotonic()+325
for row in todo:
    if time.monotonic()+25>deadline:break
    wgs=transform_bounds(crs,4326,*row['bounds_utm'],densify_pts=21)
    url='https://mapas.ide.uy/geoserver-raster/ortofotos/ows?'+urlencode(dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',LAYERS='ortofoto_nacional',STYLES='',FORMAT='image/png',TRANSPARENT='TRUE',WIDTH=1600,HEIGHT=1600,SRS='EPSG:4326',BBOX=','.join(map(str,wgs))))
    row=dict(row,url=url,bbox_wgs84=wgs,requested_size=[1600,1600],nominal_requested_sampling_m=5,imagery_epoch='2017-2018 national orthophotos')
    try:
        with verified_windows_response(url,12000000,a.out/row['id'],request_seconds=20):pass
        p=a.out/row['id']/'response.bin'
        with Image.open(p) as im:assert im.size==(1600,1600) and im.format=='PNG';im.verify()
        row.update(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as exc:row['failure']=repr(exc)
    assets.append(row);(a.out/(row['id']+'.json')).write_text(json.dumps(row,indent=2));print(row['id'],row.get('bytes'),row.get('failure'),flush=True)
report=dict(source=dict(path=str(dest.relative_to(R)),sha256=sha(dest),transform=list(t),crs=crs.to_string()),old_source=dict(path=str(oldp.relative_to(R)),sha256=sha(oldp)),new_source=dict(path=str(newp.relative_to(R)),sha256=sha(newp)),old_numeric_km2=int(v.sum())/1600,new_numeric_km2=int(add.sum())/1600,total_numeric_km2=int(valid.sum())/1600,old_heights_preserved=True,overlap_cells=int(overlap.sum()),overlap_delta_quantiles_m=np.quantile(delta,[0,.05,.5,.95,1]).tolist() if delta.size else [],overlap_rms_m=float(np.sqrt(np.mean(delta*delta))) if delta.size else None,requested_tiles=len(todo),assets=assets,unattempted=[r['id'] for r in todo if r['id'] not in {x['id'] for x in assets}],prior_manifest_sha256=sha(priorpath),layouts=0)
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:report[k] for k in ('new_numeric_km2','total_numeric_km2','requested_tiles','unattempted','overlap_cells','overlap_rms_m')}),flush=True)
