"""Continue independent context requests through the verified response reader.
REUSE: priority_qualification_probe_20261111_r3.py per-response custody and
c1_etopo_windows_v10 verified TLS/size/time bounds. The timed-out 4096 image is
preserved; the overview request is reduced to 2048, with source support explicit.
"""
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode
import json,sys,time,hashlib,zipfile
from PIL import Image
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_context_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
cfg=json.loads((B/'priority_qualification_imagery_plan_r2_20261111/context.catalog.json').read_text(encoding='utf-8-sig'));assets=cfg['assets'];results=[];failed=[];deadline=time.monotonic()+180;total=0
for asset in assets:
 if time.monotonic()+35>deadline:failed.append(dict(id=asset['id'],failure='Unattempted within deadline'));continue
 row=dict(asset);url=row['url']
 if row['id'].endswith('_imagery'):
  parts=urlsplit(url);query=dict(parse_qsl(parts.query));query.update(WIDTH='2048',HEIGHT='2048');url=urlunsplit((*parts[:3],urlencode(query),''));row.update(url=url,request_side=2048)
 dest=O/row['id']
 try:
  with verified_windows_response(url,25_000_000,dest):pass
  p=dest/'response.bin';raw=p.read_bytes();total+=len(raw);assert total<=90_000_000
  row.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),path=str(p.relative_to(R)),member=row['id']+'.raw')
  if row['id'].endswith('_imagery'):
   with Image.open(p) as im:assert im.size==(2048,2048);im.verify();row['dimensions']=[2048,2048]
  results.append(row)
 except Exception as e:row['failure']=repr(e);failed.append(row)
 (O/(row['id']+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
archive=O/'raw_gis_assets.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:
 for row in results:z.write(R/row['path'],row['member'])
report=dict(schema='scoped-context-recovery-v1',assets=results,failed=failed,download_complete=not failed,download_bytes=total,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),layouts=0,terrain_attempts=0)
(O/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print([{k:r.get(k) for k in ['id','bytes','failure']} for r in results+failed])
