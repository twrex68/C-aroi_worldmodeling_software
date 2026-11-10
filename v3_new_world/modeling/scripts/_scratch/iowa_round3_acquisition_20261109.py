"""iowa_till acquisition round 3: the trio-standard 54 km footprint.
ROUND 3: round 2 (40 km) cannot cover the 50 km qualification view plus its
1.5 km collar, so this round re-fetches at HALF=27.0 km (54 km, the trio
standard FACTOR footprint); the round-2 payload stays retained.
REUSE CHECK: the locked USGS 3DEP service (additional_bare_earth_20261031)
and the c1_etopo_windows_v6 raw-GIS line; no new downloader. Round 1 failed
because the locked nebraska URLs carry objectIds=5520 / lockRasterIds [5520]
(tile n41w097 at 96-97W) and the ImageServer ignores a bbox parameter when
objectIds is set, so the catalogue "confirmed" the wrong tile and the export
rendered empty over 94.2W. Round 2 queries the catalogue by a proper
geometry envelope (no objectIds), asserts the returned tiles are the 1-degree
tiles the bbox arithmetic predicts, then exports with those IDs locked.
Raw acquisition only: no eligibility, mask, terrain or attempt; imagery was
already acquired in round 1.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,subprocess,math
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'iowa_round3_acquisition_20261109';work=ev/'_w_ia3_20261109';out.mkdir();work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n');deadline=time.monotonic()+1500
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets,per,limit):
 remaining=min(600,int(deadline-time.monotonic()-40))
 if remaining<40:raise TimeoutError('Round allocation exhausted')
 cfg=dict(purpose='raw-gis-discovery',max_download_bytes=limit,max_asset_bytes=per,assets=assets)
 write(name+'.catalog.json',cfg);dest=out/name
 with (work/(name+'.log')).open('x') as log:
  subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(dest),'--budget-seconds',str(remaining)],check=True,stdout=log,stderr=log)
 r=read(dest/'manifest.json');assert r['download_complete'] and sha(dest/'raw_gis_assets.zip')==r['archive_sha256']
 print(name,'complete',r['download_bytes'],flush=True);return dest,r
def raw(directory,manifest,ident):
 import zipfile
 row=next(r for r in manifest['assets'] if r['id']==ident)
 with zipfile.ZipFile(directory/'raw_gis_assets.zip') as z:data=z.read(row['member'])
 assert hashlib.sha256(data).hexdigest()==row['sha256'];return data,row
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 locked=read(ev/'additional_bare_earth_20261031.catalog.json')['assets']
 neb=next(x for x in locked if abs(x['centre_wgs84'][0]-40.5)<1e-9)
 LAT,LON=41.0,-94.2;HALF=27.0
 dlat=HALF/111.1;dlon=HALF/(111.32*math.cos(math.radians(LAT)))
 bbox=[LON-dlon,LAT-dlat,LON+dlon,LAT+dlat]
 # Predict the 1-degree 1/3-arc-second tiles the envelope intersects
 # (tile nYYwXXX spans [YY-1,YY] north and [-XXX,-XXX+1] east).
 names=set()
 for la in range(math.floor(bbox[1]),math.ceil(bbox[3])):
  for lo in range(math.floor(bbox[0]),math.ceil(bbox[2])):
   names.add('n%02dw%03d'%(la+1,-lo))
 # Catalogue query by geometry envelope, no objectIds.
 u=urlsplit(neb['catalog_query_url']);base=urlunsplit((u.scheme,u.netloc,u.path,'',''))
 q=dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR='4326',
  spatialRel='esriSpatialRelIntersects',where="Category=1",outFields='OBJECTID,Name,Category,LowPS,DEM_Type,VerticalDatum,ProductName',
  returnGeometry='false',f='json')
 catq=base+'?'+urlencode(q)
 md,mr=fetch('iowa_catalogue_r2',[dict(id='iowa_till_catalogue_r2',url=catq)],8*2**20,16*2**20)
 b,_=raw(md,mr,'iowa_till_catalogue_r2');cat=json.loads(b)
 assert 'error' not in cat,cat
 feats=[f['attributes'] for f in cat['features']]
 # The catalogue also returns higher-resolution products (ned19 1/9-arc-second
 # tiles, 2020 Iowa LiDAR projects); lock the seamless 1/3-arc-second tiles
 # for like-for-like support with the other locked neighborhoods and record
 # the rest as alternatives for the qualification review.
 seam=[f for f in feats if f['Name'] in names]
 assert {f['Name'] for f in seam}==names,(sorted(f['Name'] for f in seam),names)
 ids=sorted(f['OBJECTID'] for f in seam)
 alternatives=[dict(name=f['Name'],objectid=f['OBJECTID'],low_ps_m=f.get('LowPS')) for f in feats if f['Name'] not in names]
 print('tiles',sorted(names),'ids',ids,'alternatives',len(alternatives),flush=True)
 # Export with iowa's raster IDs locked (the per-neighborhood mosaic rule,
 # rebuilt for this neighborhood).
 ue=urlsplit(neb['export_url']);eq={k:v[-1] for k,v in parse_qs(ue.query).items()}
 eq.update(bbox=','.join(map(str,bbox)),size='4096,4096',
  mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST'),separators=(',',':')))
 export=urlunsplit((ue.scheme,ue.netloc,ue.path,urlencode(eq),''))
 ed,er=fetch('iowa_export_r2',[dict(id='iowa_till_export_r2',url=export)],8*2**20,16*2**20)
 eb,_=raw(ed,er,'iowa_till_export_r2');exp=json.loads(eb)
 assert 'href' in exp and urlsplit(exp['href']).netloc==urlsplit(neb['export_url']).netloc,exp
 ud,ur=fetch('iowa_native_r2',[dict(id='iowa_till_dtm',url=exp['href'],reference_id='iowa_till',bbox_wgs84=bbox,export_metadata=exp,locked_raster_ids=ids)],224*2**20,256*2**20)
 drow=next(x for x in ur['assets'] if x['id']=='iowa_till_dtm')
 data,_=raw(ud,ur,'iowa_till_dtm')
 assert len(data)>10*2**20,('DEM payload too small, mosaic still empty',len(data))
 assert data[:4] in (b'II*\x00',b'MM\x00*'),data[:8]
 write('READBACK.json',dict(status='IOWA_ROUND3_ACQUIRED_NOT_QUALIFIED',
  centre_latlon=[LAT,LON],half_km=HALF,bbox_wgs84=bbox,
  locked_raster_ids=ids,tiles=sorted(names),higher_resolution_alternatives=alternatives,
  vertical_datum=sorted({f.get('VerticalDatum') for f in seam}),
  low_ps_m=sorted({f.get('LowPS') for f in seam}),
  dem_archive=str(ud/'raw_gis_assets.zip'),dem_archive_sha256=ur['archive_sha256'],
  dem_member=drow['member'],dem_member_sha256=drow['sha256'],dem_bytes=len(data),
  effective_export_m_per_px=2*HALF*1000/4096,
  download_bytes=dict(catalogue=mr['download_bytes'],export_meta=er['download_bytes'],dem=ur['download_bytes']),
  round1_diagnosis='the locked nebraska URLs carry objectIds / lockRasterIds for tile n41w097; the ImageServer ignores bbox when objectIds is set, so round 1 validated the wrong tile and exported empty; round 2 queries by geometry envelope and locks the intersecting tiles',
  terrain_attempts=0,layouts=0,physical_steps=0,
  limitations=['Raw acquisition only; grid rebuild, qualification, imagery screening and the confirm plate precede any eligibility.','Round-1 imagery (iowa_imagery) is reused; it was fetched by plain BBOX and is unaffected by the mosaic rule.']))
 print('iowa round 2 complete',len(data),flush=True)
