"""Candidate discovery round 1: iowa_till in full, six provider probes.
REUSE CHECK: the locked USGS service URLs (bbox-swapped for the new iowa
centre, the 31 Oct pattern) and the c1_etopo_windows_v6 raw-GIS line; no
new downloader. Each campaign runs separately so an individual provider
failure is retained as evidence without killing the round (the 5 Nov
Spanish-500 convention). The six foreign probes fetch one small landing or
capabilities document each, recording reachability and access requirements
for nz_southland_downs, nsw_rolling_slopes, caux_picardy, devon_rolling,
poland_till and hokkaido_rolling; their data acquisitions follow in their
own rounds. Discovery payloads only: no eligibility, mask, terrain, attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,subprocess,math
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'candidate_discovery_20261109';work=ev/'_w_cd1_20261109';out.mkdir();work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n');deadline=time.monotonic()+1700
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
 remaining=min(420,int(deadline-time.monotonic()-40))
 if remaining<40:raise TimeoutError('Discovery allocation exhausted')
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
 ins=read(ev/'source_eligibility_20261031/INSPECTION.json')
 neb=next(x for x in locked if abs(x['centre_wgs84'][0]-40.5)<1e-9)
 results=dict(campaigns={},iowa=None,probes={})
 # iowa_till: the same locked USGS 3DEP service with a fresh bbox.
 LAT,LON=41.0,-94.2;HALF=20.0
 dlat=HALF/111.1;dlon=HALF/(111.32*math.cos(math.radians(LAT)))
 bbox=[LON-dlon,LAT-dlat,LON+dlon,LAT+dlat]
 export=query(neb['export_url'],dict(bbox=','.join(map(str,bbox)),size='4096,4096'))
 catq=query(neb['catalog_query_url'],dict(geometry=','.join(map(str,bbox))) if 'geometry' in parse_qs(urlsplit(neb['catalog_query_url']).query) else dict(bbox=','.join(map(str,bbox))))
 try:
  md,mr=fetch('iowa_metadata',[dict(id='iowa_till_catalogue',url=catq),dict(id='iowa_till_export',url=export)],8*2**20,32*2**20)
  b,_=raw(md,mr,'iowa_till_export');exp=json.loads(b)
  assert 'href' in exp and urlsplit(exp['href']).netloc==urlsplit(neb['export_url']).netloc,exp
  q,_=raw(md,mr,'iowa_till_catalogue');cat=json.loads(q)
  coverage=bool(cat.get('features')) and 'error' not in cat
  ud,ur=fetch('iowa_native',[dict(id='iowa_till_dtm',url=exp['href'],reference_id='iowa_till',bbox_wgs84=bbox,export_metadata=exp)],224*2**20,256*2**20)
  spec=next(x['spec'] for x in ins['references'] if x['spec']['id']=='nebraska_loess')
  im=read(Path(spec['imagery'])/'manifest.json');old=next(x for x in im['assets'] if x['id']==spec['imagery_id'])
  iurl=query(old['url'],dict(BBOX=','.join(map(str,bbox)),WIDTH='2048',HEIGHT='2048'))
  ip,imf=fetch('iowa_imagery',[dict(id='iowa_till_imagery',url=iurl,reference_id='iowa_till',bbox_wgs84=bbox)],32*2**20,48*2**20)
  results['iowa']=dict(status='ACQUIRED_NOT_QUALIFIED',centre_latlon=[LAT,LON],half_km=HALF,bbox_wgs84=bbox,catalogue_coverage=coverage,
   dem_archive=str(ud/'raw_gis_assets.zip'),dem_archive_sha256=ur['archive_sha256'],dem_member=next(x['member'] for x in ur['assets']),dem_member_sha256=next(x['sha256'] for x in ur['assets']),
   imagery_archive=str(ip/'raw_gis_assets.zip'),imagery_manifest_sha256=sha(ip/'manifest.json'),
   effective_export_m_per_px=2*HALF*1000/4096,download_bytes=dict(metadata=mr['download_bytes'],dem=ur['download_bytes'],imagery=imf['download_bytes']))
 except Exception as exc:
  results['iowa']=dict(status='DISCOVERY_FAILED_RETAINED',error=str(exc)[:300])
  print('iowa discovery failed:',exc,flush=True)
 # Foreign provider probes: one small document each, separate campaigns.
 probes=[('nz_southland_downs','linz_landing','https://data.linz.govt.nz/'),
  ('nsw_rolling_slopes','elvis_landing','https://elevation.fsdf.org.au/'),
  ('caux_picardy','ign_fr_rgealti','https://geoservices.ign.fr/rgealti'),
  ('devon_rolling','ea_uk_survey','https://environment.data.gov.uk/survey'),
  ('poland_till','gugik_wcs_caps','https://mapy.geoportal.gov.pl/wss/service/PZGIK/NMT/GRID1/WCS/DigitalTerrainModelFormatTIFF?SERVICE=WCS&REQUEST=GetCapabilities'),
  ('hokkaido_rolling','gsi_fgd_landing','https://fgd.gsi.go.jp/download/menu.php')]
 for cand,pid,url in probes:
  try:
   d,m=fetch('probe_'+pid,[dict(id=pid,url=url)],4*2**20,8*2**20)
   row=next(x for x in m['assets'] if x['id']==pid)
   results['probes'][cand]=dict(status='REACHABLE',url=url,bytes=row.get('bytes',None),member_sha256=row['sha256'],directory=str(d))
  except Exception as exc:
   results['probes'][cand]=dict(status='PROBE_FAILED_RETAINED',url=url,error=str(exc)[:200])
  print(cand,results['probes'][cand]['status'],flush=True)
 write('READBACK.json',dict(status='CANDIDATE_DISCOVERY_ROUND1_RECORDED_NOT_QUALIFICATION',results=results,terrain_attempts=0,layouts=0,physical_steps=0,
  limitations=['iowa_till payloads are raw discovery; grid rebuild, qualification, imagery screening and the confirm plate follow before any eligibility.','Provider probes record reachability of one document each; API keys, licences, datum handling and delivery protocols are assessed in each candidate’s own acquisition round.','A failed probe or acquisition is retained evidence; candidates are replaceable while the category bank keeps at least 7 areas.']))
 print('discovery round 1 complete',flush=True)
