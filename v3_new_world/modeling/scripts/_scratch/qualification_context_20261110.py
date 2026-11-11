"""Complete screening context for existing areas; acquire no new terrain sources.
REUSE CHECK: source_water_inventory_20261106 and c1_etopo_windows_v6 provide
the durable catalogue acquisition and complete-ID water geometry protocol.
"""
from pathlib import Path
import contextlib, hashlib, json, math, os, subprocess, sys, time, zipfile
from urllib.parse import urlencode
root=Path(__file__).resolve().parents[4];scripts=root/'v3_new_world/modeling/scripts'
b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=b/'qualification_context_20261110/out';work=out.with_name('work');out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
start=time.monotonic()
def save(p,obj):
 with p.open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets):
 cat=out/(name+'.catalog.json');save(cat,dict(purpose='raw-gis-discovery',max_download_bytes=128*2**20,max_asset_bytes=32*2**20,assets=assets))
 dest=out/name;budget=min(180,int(550-(time.monotonic()-start)));assert budget>15
 with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(cat),'--out',str(dest),'--budget-seconds',str(budget)],check=True,stdout=log,stderr=log)
 m=read(dest/'manifest.json');assert m['download_complete'];res={}
 with zipfile.ZipFile(dest/'raw_gis_assets.zip') as z:
  for a in m['assets']:
   raw=z.read(a['member']);assert hashlib.sha256(raw).hexdigest()==a['sha256'];res[a['id']]=raw
 return res
def bbox(lat,lon):
 dy=30/111.195;dx=dy/math.cos(math.radians(lat));return [lon-dx,lat-dy,lon+dx,lat+dy]
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 images=[]
 for ident,lat,lon in [('iowa_till',41,-94.2),('nz_southland_downs',-46.1,168.6)]:
  bb=bbox(lat,lon);q=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:4326',BBOX=','.join(map(str,bb)),WIDTH=2048,HEIGHT=2048,LAYERS='Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual',FORMAT='image/png',TRANSPARENT='TRUE',TIME='2000-12-01')
  images.append(dict(id=ident+'_imagery',bbox_wgs84=bb,url='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?'+urlencode(q),role='Historical 30 m land-cover context for the existing 50 km grid, not terrain acquisition or current-cover certification'))
 fetch('imagery',images)
 us=[('nebraska_loess',40.5,-96.5),('kansas_west',39.5,-100.5),('georgia_plain',32.5,-82.5),('iowa_till',41,-94.2)]
 layer='https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60'
 assets=[dict(id='layer',url=layer+'?f=pjson')]
 for ident,lat,lon in us:
  bb=bbox(lat,lon);q=dict(f='json',where='1=1',geometry=','.join(map(str,bb)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')
  assets.append(dict(id=ident,bbox_wgs84=bb,url=layer+'/query?'+urlencode(q)))
 metadata={k:json.loads(v) for k,v in fetch('water_metadata',assets).items()};pages=[];expected={}
 for ident,lat,lon in us:
  ids=sorted(metadata[ident].get('objectIds') or []);assert not metadata[ident].get('error') and len(ids)<10000;expected[ident]=ids
  for k in range(0,len(ids),500):pages.append(dict(id=ident+f'_page_{k//500:03d}',reference_id=ident,url=layer+'/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,ids[k:k+500])),outFields='*',returnGeometry='true',outSR=4326,returnZ='false'))))
 results={k:json.loads(v) for k,v in fetch('waterbodies',pages).items()};counts={}
 for ident,lat,lon in us:
  features=[f for a in pages if a['reference_id']==ident for f in results[a['id']]['features']]
  assert sorted(int(f['properties']['OBJECTID']) for f in features)==expected[ident]
  counts[ident]=len(features);save(out/(ident+'_features.geojson'),dict(type='FeatureCollection',features=features))
 save(out/'READBACK.json',dict(status='SCREENING_CONTEXT_ONLY',water_feature_counts=counts,terrain_attempts=0,layouts=0,physical_steps=0,limitations=['Historical imagery is not current-cover certification.','Water geometry is not a complete current 25 m shoreline survey.','No new terrain source or provider round.']))
