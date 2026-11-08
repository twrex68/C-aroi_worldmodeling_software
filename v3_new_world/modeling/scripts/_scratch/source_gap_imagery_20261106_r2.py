"""Detailed official imagery for six known-ground reconstruction test sites.
REUSE CHECK: durable acquisition-v6, registered GIS bounds, locked NAIP and
existing PNOA layers; official IDE Uruguay WMS replaces coarse context only.
No terrain, source footprint or scientific acceptance is changed.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,zipfile,time,io,xml.etree.ElementTree as ET
from urllib.parse import urlencode,urlsplit
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_imagery_20261106_r2';work=ev/'_w_sgi_20261106_r2';out.mkdir();work.mkdir();scripts=root/'v3_new_world/modeling/scripts';start=time.monotonic()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,j):
 with (out/n).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets):
 save(name+'.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=80*2**20,max_asset_bytes=16*2**20,assets=assets));budget=min(120,int(220-(time.monotonic()-start)));assert budget>10
 prior=ev/'source_gap_imagery_20261106'/name
 extra=[]
 if name=='metadata':
  report=read(prior/'manifest.json');assert not report['download_complete'] and sha(prior/'raw_gis_assets.zip')==report['archive_sha256'];assert sha(out/(name+'.catalog.json'))==report['catalog_sha256']
  extra=['--recover-raw-archive',str(prior/'raw_gis_assets.zip'),'--recover-sha256',report['archive_sha256']]
 with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(out/name),'--budget-seconds',str(budget)]+extra,check=True,stdout=log,stderr=log)
 m=read(out/name/'manifest.json');assert m['download_complete'] and sha(out/name/'raw_gis_assets.zip')==m['archive_sha256'];results={}
 with zipfile.ZipFile(out/name/'raw_gis_assets.zip') as z:
  for r in m['assets']:
   data=z.read(r['member']);assert hashlib.sha256(data).hexdigest()==r['sha256'];results[r['id']]=data
 return results
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from rasterio.warp import transform
 from rasterio.transform import Affine
 from PIL import Image
 cases=read(ev/'source_gap_cases_20261106/READBACK.json')['references'];assert len(cases)==6 and all('geometry' in c for c in cases)
 naip='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer';uy='https://mapas.ide.uy/geoservicios/WMS/WMS_Uruguay_IDEuy_Ortofotos';spain='https://www.ign.es/wms/pnoa-historico';meta=[dict(id='uy_capabilities',url=uy+'?'+urlencode(dict(SERVICE='WMS',REQUEST='GetCapabilities',VERSION='1.1.1')))];geometry={}
 for c in cases:
  a,b,x0,x1=c['source_bbox_yxyx'];t=Affine(*c['geometry']['target_transform'][:6]);xy=[t*(x,y) for x,y in ((x0,a),(x1,a),(x1,b),(x0,b))];xs,ys=zip(*xy);lon,lat=transform(c['geometry']['target_crs_wkt'],'EPSG:4326',xs,ys);mx,my=transform(c['geometry']['target_crs_wkt'],'EPSG:3857',xs,ys);g=dict(bounds4326=[min(lon),min(lat),max(lon),max(lat)],bounds3857=[min(mx),min(my),max(mx),max(my)]);geometry[c['id']]=g
  if c['mapped_water_screened']:
   query=dict(f='json',where='Category=1',geometry=','.join(map(str,g['bounds3857'])),geometryType='esriGeometryEnvelope',inSR=3857,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='false');meta.append(dict(id=c['id'],url=naip+'/query?'+urlencode(query)))
 metadata=fetch('metadata',meta);cap=ET.fromstring(metadata['uy_capabilities']);layernames=[e.text for e in cap.iter() if e.tag.split('}')[-1]=='Name'];assert 'ortofoto_nacional' in layernames,layernames
 exports=[];sources={};assets=[]
 for c in cases:
  ident=c['id'];g=geometry[ident]
  if c['mapped_water_screened']:
   cat=json.loads(metadata[ident]);assert cat.get('features') and not cat.get('exceededTransferLimit');features=[f['attributes'] for f in cat['features']];year=max(int(f['Year']) for f in features);chosen=[f for f in features if int(f['Year'])==year];ids=[int(f['OBJECTID']) for f in chosen];sources[ident]=dict(provider='USGS NAIP',service=naip,local_features=chosen,bounds=g['bounds3857'],crs='EPSG:3857')
   params=dict(f='json',bbox=','.join(map(str,g['bounds3857'])),bboxSR=3857,imageSR=3857,size='2048,2048',format='png32',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')),renderingRule=json.dumps(dict(rasterFunction='NaturalColor')));exports.append(dict(id=ident,url=naip+'/exportImage?'+urlencode(params)))
  else:
   service=uy if ident=='uruguay_lomadas' else spain;layer='ortofoto_nacional' if ident=='uruguay_lomadas' else ('PNOA2013' if ident=='campina_cordoba' else 'PNOA2016');params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:4326',BBOX=','.join(map(str,g['bounds4326'])),WIDTH=2048,HEIGHT=2048,LAYERS=layer,STYLES='',FORMAT='image/png',TRANSPARENT='TRUE');sources[ident]=dict(provider='IDE Uruguay' if ident=='uruguay_lomadas' else 'IGN/CNIG PNOA',service=service,layer=layer,bounds=g['bounds4326'],crs='EPSG:4326',epoch='2017–2018 national programme; local acquisition day unverified' if ident=='uruguay_lomadas' else layer);assets.append(dict(id=ident,url=service+'?'+urlencode(params)))
 result=fetch('exports',exports)
 for c in cases:
  ident=c['id']
  if ident not in result:continue
  export=json.loads(result[ident]);assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(naip).netloc;sources[ident]['export']=export;ext=export['extent'];sources[ident]['bounds']=[ext[k] for k in ('xmin','ymin','xmax','ymax')];assets.append(dict(id=ident,url=export['href']))
 data=fetch('images',assets);rows=[]
 for c in cases:
  ident=c['id'];dest=out/(ident+'.png')
  with dest.open('xb') as f:f.write(data[ident]);f.flush();os.fsync(f.fileno())
  with Image.open(io.BytesIO(data[ident])) as pic:
   assert pic.size==(2048,2048);rgba=np.array(pic.convert('RGBA'));assert (rgba[:,:,3]>0).mean()>.99;assert rgba[:,:,:3].std()>2
  rows.append(dict(id=ident,path=str(dest),sha256=sha(dest),source=sources[ident],alpha_nonzero_share=float((rgba[:,:,3]>0).mean()),case_truth_sha256=c['truth_sha256'],visual_inspection_pending=True));print(ident,'imagery saved',flush=True)
 save('READBACK.json',dict(status='DETAILED_CASE_IMAGERY_PENDING_VISUAL_INSPECTION',references=rows,metadata_sha256=sha(out/'metadata/raw_gis_assets.zip'),image_archive_sha256=sha(out/'images/raw_gis_assets.zip'),physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Image and DEM epochs differ; imagery does not certify absent small historic structures.','Rendered2048pixel spacing is not native source accuracy.','Dry-ground suitability and bank geometry still require visual review.']))
