"""Diagnose Uruguay image response, preserving prior blank image/failures.
Existing durable downloader; same physical bounds in two standard advertised
WMS conventions. No source-region search or replacement imagery semantics.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,zipfile,io
from urllib.parse import urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_image_protocol_20261106';work=ev/'_w_sgip_20261106';out.mkdir();work.mkdir();scripts=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,j):
 with (out/n).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets):
 save(name+'.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=24*2**20,max_asset_bytes=16*2**20,assets=assets))
 with (work/(name+'.log')).open('x') as f:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(out/name),'--budget-seconds','60'],check=True,stdout=f,stderr=f)
 m=read(out/name/'manifest.json');assert m['download_complete'] and sha(out/name/'raw_gis_assets.zip')==m['archive_sha256'];result={}
 with zipfile.ZipFile(out/name/'raw_gis_assets.zip') as z:
  for a in m['assets']:
   b=z.read(a['member']);assert hashlib.sha256(b).hexdigest()==a['sha256'];result[a['id']]=b
 return result
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from PIL import Image
 prior=read(ev/'source_gap_imagery_20261106_r3/READBACK.json');row=next(r for r in prior['references'] if r['id']=='uruguay_lomadas');bbox=row['source']['bounds'];base='https://mapas.ide.uy/geoserver-raster/ortofotos/wms';specs={};assets=[]
 for name,version,crs,bb in [('v111','1.1.1','SRS',bbox),('v130','1.3.0','CRS',[bbox[1],bbox[0],bbox[3],bbox[2]])]:
  q=dict(SERVICE='WMS',VERSION=version,REQUEST='GetMap',BBOX=','.join(map(str,bb)),WIDTH=512,HEIGHT=512,LAYERS='ortofoto_nacional',STYLES='',FORMAT='image/png',TRANSPARENT='TRUE');q[crs]='EPSG:4326';specs[name]=q;assets.append(dict(id=name,url=base+'?'+urlencode(q)))
 data=fetch('protocol',assets);reports=[];usable=[]
 for name,b in data.items():
  image=np.array(Image.open(io.BytesIO(b)).convert('RGBA'));std=image[:,:,:3].std(axis=(0,1));good=bool(std.max()>2 and (image[:,:,3]>0).mean()>.99);reports.append(dict(id=name,spatial_channel_std=std.tolist(),usable=good))
  if good:usable.append(name)
 result=dict(status='NO_VALID_SOURCE_IMAGE' if not usable else 'PROTOCOL_RECOVERED_PENDING_VISUAL_CHECK',protocols=reports,physical_steps=0,layouts=0,terrain_attempts=0,previous_blank_image_preserved=True)
 if usable:
  selected=usable[0];q=specs[selected].copy();q['WIDTH']=q['HEIGHT']=2048;data=fetch('full',[dict(id='uruguay_lomadas',url=base+'?'+urlencode(q))]);b=data['uruguay_lomadas'];image=np.array(Image.open(io.BytesIO(b)).convert('RGBA'));std=image[:,:,:3].std(axis=(0,1));assert std.max()>2 and (image[:,:,3]>0).mean()>.99
  dest=out/'uruguay_lomadas.png'
  with dest.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  result.update(selected_protocol=selected,path=str(dest),sha256=sha(dest),bounds=bbox,crs='EPSG:4326',spatial_channel_std=std.tolist());row['path']=str(dest);row['sha256']=sha(dest);row['source']['service']=base;row['source']['request_version']=q['VERSION'];row['visual_inspection_pending']=True;prior['status']='DETAILED_CASE_IMAGERY_PROTOCOL_FIXED_PENDING_INSPECTION';save('IMAGERY.json',prior)
 save('READBACK.json',result);print(json.dumps(result),flush=True)
