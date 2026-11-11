"""Repair context request parsing while preserving r2 failure evidence.
REUSE: r2 verified TLS reader, per-request manifests, archive and time limits.
Keep blank STYLES through query parsing: TiTiler requires it. Smaller overview
and two fine aerial insets separate regional context from detail inspection.
"""
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode
import json,sys,time,hashlib,zipfile
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from PIL import Image
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_context_r3_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));cfg=read(B/'priority_qualification_imagery_plan_r2_20261111/context.catalog.json');prior=read(B/'district_qualification_context_r2_20261111/out/manifest.json');assets=cfg['assets'][:3];results=prior['assets'].copy();failed=[];deadline=time.monotonic()+180;total=0
with np.load(B/'district_priority_masks_20261111/out/review_masks.npz') as f:yy,xx=np.where(f['uruguay_lomadas_expanded_candidate'])
with rasterio.open(B/'district_uruguay_lomadas_expanded_20261110/out/uruguay_lomadas_expanded.tif') as ds:
 for fraction,name in [(.25,'north'),(.75,'south')]:
  k=int(len(yy)*fraction);x,y=ds.xy(int(yy[k]),int(xx[k]));bb=transform_bounds(ds.crs,4326,x-1500,y-1500,x+1500,y+1500,densify_pts=21);row=dict(assets[0]);parts=urlsplit(row['url']);q=dict(parse_qsl(parts.query,keep_blank_values=True));q['BBOX']=','.join(map(str,bb));row.update(id='uruguay_detail_'+name+'_imagery',url=urlunsplit((*parts[:3],urlencode(q),'')),bbox_wgs84=list(bb),span_m=3000,centre_utm=[x,y]);assets.append(row)
for asset in assets:
 if time.monotonic()+35>deadline:failed.append(dict(id=asset['id'],failure='Unattempted within deadline'));continue
 row=dict(asset);parts=urlsplit(row['url']);q=dict(parse_qsl(parts.query,keep_blank_values=True));side=1024 if row['id'].startswith('uruguay') else 2048;q.update(WIDTH=str(side),HEIGHT=str(side),STYLES='');url=urlunsplit((*parts[:3],urlencode(q),''));row.update(url=url,request_side=side);dest=O/row['id']
 try:
  with verified_windows_response(url,25_000_000,dest):pass
  p=dest/'response.bin';raw=p.read_bytes();total+=len(raw);assert total<=90_000_000
  row.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),path=str(p.relative_to(R)),member=row['id']+'.raw')
  with Image.open(p) as im:assert im.size==(side,side);im.verify();row['dimensions']=[side,side]
  results.append(row)
 except Exception as e:row['failure']=repr(e);failed.append(row)
 (O/(row['id']+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
archive=O/'raw_gis_assets.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:
 for row in results:
  assert hashlib.sha256((R/row['path']).read_bytes()).hexdigest()==row['sha256'];z.write(R/row['path'],row['member'])
report=dict(schema='scoped-context-recovery-v1',assets=results,failed=failed,download_complete=not failed,download_bytes=total,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),layouts=0,terrain_attempts=0)
(O/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print([{k:r.get(k) for k in ['id','bytes','failure']} for r in results+failed])
