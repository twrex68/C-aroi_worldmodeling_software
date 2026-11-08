"""Inspect a measured source reach with official detailed orthoimagery.
REUSE CHECK: acquisition-v6 durable raw-GIS path, saved GIS transforms and
source-variety metadata acquisition. No new downloader, terrain or layout.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,subprocess,zipfile,time,io
from urllib.parse import urlencode,urlsplit
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_reach_imagery_20261106';work=ev/'_w_sri_image_20261106';out.mkdir();work.mkdir();scripts=root/'v3_new_world/modeling/scripts';started=time.monotonic()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets):
 cfg=dict(purpose='raw-gis-discovery',max_download_bytes=32*2**20,max_asset_bytes=16*2**20,assets=assets);save(name+'.catalog.json',cfg);dest=out/name
 with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(dest),'--budget-seconds',str(min(60,int(160-(time.monotonic()-started))))],check=True,stdout=log,stderr=log)
 m=read(dest/'manifest.json');assert m['download_complete'] and sha(dest/'raw_gis_assets.zip')==m['archive_sha256'];result={}
 with zipfile.ZipFile(dest/'raw_gis_assets.zip') as z:
  for r in m['assets']:
   raw=z.read(r['member']);assert hashlib.sha256(raw).hexdigest()==r['sha256'];result[r['id']]=raw
 return result
with (work/'check.log').open('x') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from rasterio.warp import transform
 from rasterio.transform import Affine
 from PIL import Image
 src=ev/'source_context_repair_20261106';comp=read(src/'COMPOSITION.json');r=read(ev/'source_recomposition_fit_readback_20261106/READBACK.json');path=np.array(r['longest_near_flat_course_yx'])
 with np.load(src/'source_field.npz') as f:owners=f['owner'][path[:,0],path[:,1]];sy=f['source_y'][path[:,0],path[:,1]];sx=f['source_x'][path[:,0],path[:,1]]
 assert len(np.unique(owners))==1;u=next(u for u in comp['units'] if u['unit_id']==int(owners[0]));ref=next(r for r in read(ev/'source_variety_readback_20261105_r2/READBACK.json')['references'] if r['id']==u['reference_id']);geo=ref['geometry'];t=Affine(*geo['target_transform'][:6]);x,y=t*(sx+.5,sy+.5);mx,my=transform(geo['target_crs_wkt'],'EPSG:3857',x,y);lon,lat=transform(geo['target_crs_wkt'],'EPSG:4326',x,y)
 cx,cy=float(np.mean(mx)),float(np.mean(my));radius=max(max(abs(np.array(mx)-cx)),max(abs(np.array(my)-cy)))+400.;bbox=[cx-radius,cy-radius,cx+radius,cy+radius];service='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
 query=dict(f='json',where='Category=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=3857,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='false')
 raw=fetch('metadata',[dict(id='service',url=service+'?f=pjson'),dict(id='catalogue',url=service+'/query?'+urlencode(query))]);catalog=json.loads(raw['catalogue']);assert catalog.get('features') and not catalog.get('exceededTransferLimit');features=[f['attributes'] for f in catalog['features']];year=max(int(f['Year']) for f in features);chosen=[f for f in features if int(f['Year'])==year];ids=[int(f['OBJECTID']) for f in chosen]
 params=dict(f='json',bbox=','.join(map(str,bbox)),bboxSR=3857,imageSR=3857,size='2048,2048',format='png32',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')),renderingRule=json.dumps(dict(rasterFunction='NaturalColor')))
 export=json.loads(fetch('export',[dict(id='export',url=service+'/exportImage?'+urlencode(params))])['export']);assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(service).netloc
 image=fetch('native',[dict(id='orthoimage',url=export['href'],source_catalogue_ids=ids,year=year)])['orthoimage'];dest=out/'orthoimage.png'
 with dest.open('xb') as f:f.write(image);f.flush();os.fsync(f.fileno())
 with Image.open(io.BytesIO(image)) as pic:assert pic.size==(2048,2048);pic.verify()
 save('READBACK.json',dict(status='SOURCE_REACH_IMAGERY_RETRIEVED_PENDING_INSPECTION',reference_id=u['reference_id'],source_course_lonlat=list(map(list,zip(lon,lat))),source_course_yx=np.column_stack((sy,sx)).tolist(),bbox_epsg3857=bbox,image_export_metadata=export,source_features=chosen,service=service,image=str(dest),image_sha256=sha(dest),image_output_spacing_webmercator_m=2*radius/2048,layouts=0,terrain_attempts=0,limitations=['Official source imagery, not a terrain comparison layout or terrain modification.','Output sampling does not establish native accuracy; acquisition metadata retained.','Different imagery and DEM acquisition dates must not be treated as simultaneous observations.']))
