"""Recover five completed images; correct Uruguay's query-dropping gateway.
REUSE CHECK: existing durable downloader and retained WMS GetMap endpoint.
The two failed owners remain failures; all verified payloads are reused.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,zipfile,io,xml.etree.ElementTree as ET
from urllib.parse import urlencode,urlsplit,parse_qs
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_imagery_20261106_r3';work=ev/'_w_sgi_20261106_r3';out.mkdir();work.mkdir();scripts=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,j):
 with (out/n).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def archived(folder):
 m=read(folder/'manifest.json');assert m['download_complete'] and sha(folder/'raw_gis_assets.zip')==m['archive_sha256'];result={}
 with zipfile.ZipFile(folder/'raw_gis_assets.zip') as z:
  for a in m['assets']:
   b=z.read(a['member']);assert hashlib.sha256(b).hexdigest()==a['sha256'];result[a['id']]=b
 return result
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from PIL import Image
 prior=ev/'source_gap_imagery_20261106_r2';metadata=archived(prior/'metadata');exports=archived(prior/'exports');data=archived(prior/'images');cat=read(prior/'images.catalog.json');assets={r['id']:r for r in cat['assets']};cap=ET.fromstring(metadata['uy_capabilities']);getmap=next(e for e in cap.iter() if e.tag.split('}')[-1]=='GetMap');endpoint=next(e.attrib['{http://www.w3.org/1999/xlink}href'] for e in getmap.iter() if e.tag.split('}')[-1]=='OnlineResource');base=endpoint.split('?')[0];assert base=='https://mapas.ide.uy/geoserver-raster/ortofotos/ows'
 oldquery=parse_qs(urlsplit(assets['uruguay_lomadas']['url']).query);params={k:v[0] for k,v in oldquery.items()};params.pop('SRS');params['CRS']='CRS:84';params['VERSION']='1.3.0';url=base+'?'+urlencode(params);save('uruguay.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=16*2**20,max_asset_bytes=16*2**20,assets=[dict(id='uruguay_lomadas',url=url)]))
 with (work/'download.log').open('x') as f:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/'uruguay.catalog.json'),'--out',str(out/'uruguay'),'--budget-seconds','100'],check=True,stdout=f,stderr=f)
 data['uruguay_lomadas']=archived(out/'uruguay')['uruguay_lomadas'];cases=read(ev/'source_gap_cases_20261106/READBACK.json')['references'];rows=[]
 for c in cases:
  ident=c['id'];bytes_=data[ident]
  with Image.open(io.BytesIO(bytes_)) as image:
   assert image.size==(2048,2048);rgba=np.array(image.convert('RGBA'));assert (rgba[:,:,3]>0).mean()>.99 and rgba[:,:,:3].std()>2
  path=prior/(ident+'.png')
  if not path.is_file() or sha(path)!=hashlib.sha256(bytes_).hexdigest():
   path=out/(ident+'.png')
   with path.open('xb') as f:f.write(bytes_);f.flush();os.fsync(f.fileno())
  if ident in exports:
   x=json.loads(exports[ident]);ext=x['extent'];features=[r['attributes'] for r in json.loads(metadata[ident])['features']];year=max(int(f['Year']) for f in features);chosen=[f for f in features if int(f['Year'])==year];source=dict(provider='USGS NAIP',service='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer',local_features=chosen,export=x,bounds=[ext[k] for k in ('xmin','ymin','xmax','ymax')],crs='EPSG:3857')
  else:
   q=parse_qs(urlsplit(assets[ident]['url']).query);source=dict(provider='IDE Uruguay' if ident=='uruguay_lomadas' else 'IGN/CNIG PNOA',service=base if ident=='uruguay_lomadas' else 'https://www.ign.es/wms/pnoa-historico',layer=q['LAYERS'][0],bounds=list(map(float,q['BBOX'][0].split(','))),crs='EPSG:4326',epoch='2017–2018 programme; local day unverified' if ident=='uruguay_lomadas' else q['LAYERS'][0])
  rows.append(dict(id=ident,path=str(path),sha256=sha(path),source=source,alpha_nonzero_share=float((rgba[:,:,3]>0).mean()),case_truth_sha256=c['truth_sha256'],visual_inspection_pending=True,reused_previous_download=ident!='uruguay_lomadas'));print(ident,'verified',flush=True)
 save('READBACK.json',dict(status='DETAILED_CASE_IMAGERY_RECOVERED_PENDING_VISUAL_INSPECTION',references=rows,reused_five_images=True,prior_failed_output_preserved=str(prior),fixed_endpoint_from_retained_capabilities=endpoint,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Five successful image payloads are reused; the wrong Uruguay XML payload and failed owners are preserved.','Image/DEM epochs differ. Export spacing does not certify native accuracy.','Dry-ground suitability and bank geometry require visual review.']))
