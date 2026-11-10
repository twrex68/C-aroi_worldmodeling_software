"""Widened US-trio acquisition for the approved LP-E024 category roster.
REUSE CHECK: the 5 Nov r3 orchestration exactly (locked USGS catalogue
bases, c1_etopo_windows_v6 raw-GIS durable fetch line, WELD imagery
manifests); no new downloader, sampler or eligibility is added. The roster
approval (2026-11-09) released this acquisition: raw context widens from
40 km to 54 km per source (serving the approved +-25 km masks with margin),
and the same wider window doubles as the adjacency law's border-context
capture zone. Export size stays 4096x4096, so the effective source support
coarsens from about 9.8 to about 13.2 m per pixel; that is recorded
honestly for the qualification round against the 25 m retained target.
Discovery payloads only: no eligibility, no masks, no terrain, no attempt.
r2: r1's DEM campaign was refused by the downloader's own 700 MB bound (768
requested); nothing was downloaded for it. r2 reuses r1's completed metadata
fetch and runs the DEM and imagery campaigns at 672 MB and 160 MB bounds.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,subprocess
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'trio_widened_acquisition_20261109_r2';work=ev/'_w_twa2_20261109';out.mkdir();work.mkdir()
previous=ev/'trio_widened_acquisition_20261109'
os.environ['NUMBA_CACHE_DIR']=str(work/'n');deadline=time.monotonic()+1720
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def query(url,updates):
 u=urlsplit(url);q={k:v[-1] for k,v in parse_qs(u.query).items()};q.update(updates);return urlunsplit((u.scheme,u.netloc,u.path,urlencode(q),'')).strip()
def fetch(name,assets,per,limit):
 old=previous/name
 if (old/'manifest.json').exists():
  saved=read(old/'manifest.json');cfg=read(previous/(name+'.catalog.json'))
  assert cfg['assets']==assets and cfg['max_asset_bytes']==per and cfg['max_download_bytes']==limit
  if saved['download_complete']:
   assert sha(old/'raw_gis_assets.zip')==saved['archive_sha256']
   write(name+'.reuse.json',dict(directory=str(old),archive_sha256=saved['archive_sha256']))
   print(name,'reused without download',flush=True);return old,saved
 remaining=min(600,int(deadline-time.monotonic()-40))
 if remaining<40:raise TimeoutError('Acquisition allocation exhausted before next phase')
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
 prop=read(ev/'source_variety_proposal_20261105/READBACK.json')
 ins=read(ev/'source_eligibility_20261031/INSPECTION.json')
 locked=read(ev/'additional_bare_earth_20261031.catalog.json')['assets']
 roster=read(ev/'roster_approval_record_20261109/APPROVAL_AND_LAW.json')
 assert roster['roster_approval']['author_reply_verbatim']=='approved'
 FACTOR=2.7   # base half-extent 10 km -> 27 km half (54 km raw context)
 trio=['nebraska_loess','kansas_west','georgia_plain'];us=[];metadata=[];images=[]
 centres={ref['spec']['id']:ref['geometry']['centre_latlon'] for ref in ins['references']}
 for ident in trio:
  lat,lon=centres[ident]
  base=next(x for x in locked if x['centre_wgs84']==[lat,lon] or (abs(x['centre_wgs84'][0]-lat)<1e-9 and abs(x['centre_wgs84'][1]-lon)<1e-9))
  w,s,e,n=base['bbox_wgs84']
  bbox=[lon+FACTOR*(w-lon),lat+FACTOR*(s-lat),lon+FACTOR*(e-lon),lat+FACTOR*(n-lat)]
  export=query(base['export_url'],dict(bbox=','.join(map(str,bbox)),size='4096,4096'))
  metadata.extend([dict(id=ident+'_catalogue',url=base['catalog_query_url']),dict(id=ident+'_export',url=export)])
  us.append(dict(id=ident,bbox=bbox,base=base))
  spec=next(x['spec'] for x in ins['references'] if x['spec']['id']==ident)
  im=read(Path(spec['imagery'])/'manifest.json');old=next(x for x in im['assets'] if x['id']==spec['imagery_id'])
  # The eligibility imagery bbox is the 18 km view (half 9 km); the DEM base
  # half is 10 km. Scale each from its own extent to the 27 km half target.
  ob=old['bbox_wgs84'];IFAC=27.0/9.0
  ibox=[lon+(ob[0]-lon)*IFAC,lat+(ob[1]-lat)*IFAC,lon+(ob[2]-lon)*IFAC,lat+(ob[3]-lat)*IFAC]
  images.append(dict(id=ident+'_imagery',url=query(old['url'],dict(BBOX=','.join(map(str,ibox)),WIDTH='2048',HEIGHT='2048')),reference_id=ident,bbox_wgs84=ibox,prior_metadata=dict(directory=spec['imagery'],archive=spec['imagery_archive'],record=old),role='Wider scientific image context for qualification and the natural-border capture; not terrain eligibility'))
 metadata.append(dict(id='usgs_service',url=locked[0]['service_url']))
 write('PREFLIGHT.json',dict(status='WIDENED_DISCOVERY_ONLY',us_exports=3,raw_extent_km=54,approved_mask_half_km=25,effective_export_m_per_px=54000/4096,border_context='the 54 km raw window around each approved mask is the adjacency-law border-context capture zone',roster_sha256=roster['roster_approval']['roster_sha256'],total_new_payload_guard_bytes=int(1.0*2**30),terrain_attempts=0,layouts=0))
 # Fresh metadata: the r1 staged export links may have expired server-side.
 md,mr=fetch('metadata_r2',metadata,8*2**20,64*2**20);dem_assets=[]
 for row in us:
  ident=row['id'];b,_=raw(md,mr,ident+'_export');export=json.loads(b)
  assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(row['base']['export_url']).netloc,export
  q,_=raw(md,mr,ident+'_catalogue');catalogue=json.loads(q);assert catalogue.get('features') and 'error' not in catalogue
  dem_assets.append(dict(id=ident+'_dtm',url=export['href'],reference_id=ident,bbox_wgs84=row['bbox'],source_locked_catalogue=ident+'_catalogue',export_metadata=export))
 ud,ur=fetch('us_native_widened',dem_assets,224*2**20,672*2**20)
 ip,imf=fetch('imagery_widened',images,32*2**20,160*2**20)
 sources=[]
 for row in us:
  entry=next(x for x in ur['assets'] if x['reference_id']==row['id'])
  sources.append(dict(id=row['id'],bbox_wgs84=row['bbox'],raw_archive=str(ud/'raw_gis_assets.zip'),archive_sha256=ur['archive_sha256'],member=entry['member'],member_sha256=entry['sha256'],crs='EPSG:4326',effective_export_m_per_px=54000/4096))
 write('SOURCES.json',dict(status='WIDENED_DISCOVERY_NOT_ELIGIBILITY',sources=sources,metadata_directory=str(md),imagery_directory=str(ip),imagery_manifest_sha256=sha(ip/'manifest.json'),terrain_attempts=0,physical_steps=0))
 write('READBACK.json',dict(status='TRIO_WIDENED_RAW_DISCOVERY_COMPLETE_NOT_QUALIFICATION',source_manifest_sha256=sha(out/'SOURCES.json'),raw_extent_km=54,approved_mask_half_km=25,effective_export_m_per_px=54000/4096,prior_effective_m_per_px=40000/4096,download_bytes=dict(metadata=mr['download_bytes'],dem=ur['download_bytes'],imagery=imf['download_bytes']),terrain_attempts=0,layouts=0,physical_steps=0,
  limitations=['Raw widened payloads only; raster/georeferencing/overlap/imagery readback, retained-grid rebuild, exclusion masks and all qualification gates still required before any composition.','The export support coarsens to about 13.2 m per pixel at the wider extent; the qualification round records whether that still establishes the 25 m retained target per source.','Natural-border capture uses this wider context and imagery; the border sets are produced at qualification, not here.','No new source mask is eligible until reviewed; existing approvals unchanged.']))
 print('trio widened raw discovery complete',flush=True)
