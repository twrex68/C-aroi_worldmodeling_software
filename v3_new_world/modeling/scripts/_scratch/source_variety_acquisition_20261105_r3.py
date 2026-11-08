"""Wider discovery through existing acquisition-v6; retain prior native data.
REUSE CHECK: c1_etopo_windows_v6 raw-GIS durable recovery, existing locked USGS
catalogue, Spanish native tile catalogues and scientific imagery manifests.
This scratch orchestration only prepares data catalogues and calls that line;
no new downloader, sampler, source eligibility or terrain generator is added.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,subprocess,zipfile,copy
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'source_variety_acquisition_20261105_r3';work=ev/'_w_sva_20261105_r3';out.mkdir();work.mkdir()
previous=ev/'source_variety_acquisition_20261105_r2'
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
 if remaining<40:raise TimeoutError('Discovery allocation exhausted before next phase')
 cfg=dict(purpose='raw-gis-discovery',max_download_bytes=limit,max_asset_bytes=per,assets=assets)
 write(name+'.catalog.json',cfg);dest=out/name
 with (work/(name+'.log')).open('x') as log:
  subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(dest),'--budget-seconds',str(remaining)],check=True,stdout=log,stderr=log)
 r=read(dest/'manifest.json');assert r['download_complete'] and sha(dest/'raw_gis_assets.zip')==r['archive_sha256']
 print(name,'complete',r['download_bytes'],flush=True);return dest,r
def raw(directory,manifest,ident):
 row=next(r for r in manifest['assets'] if r['id']==ident)
 with zipfile.ZipFile(directory/'raw_gis_assets.zip') as z:data=z.read(row['member'])
 assert hashlib.sha256(data).hexdigest()==row['sha256'];return data,row
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 r=read(ev/'source_extent_proposal_20261101_r2/READBACK.json');ins=read(ev/'source_eligibility_20261031/INSPECTION.json')
 locked=read(ev/'additional_bare_earth_20261031.catalog.json')['assets'];us=[];spain=[];retained=[];metadata=[];images=[]
 for ref in r['references']:
  source=ref['source'];crs=source['members'][0]['crs'];ident=ref['id']
  if crs=='EPSG:4326':
   base=next(x for x in locked if x['centre_wgs84']==source['centre_wgs84']);lat,lon=base['centre_wgs84'];w,s,e,n=base['bbox_wgs84'];bbox=[lon+2*(w-lon),lat+2*(s-lat),lon+2*(e-lon),lat+2*(n-lat)]
   export=query(base['export_url'],dict(bbox=','.join(map(str,bbox)),size='4096,4096'))
   metadata.extend([dict(id=ident+'_catalogue',url=base['catalog_query_url']),dict(id=ident+'_export',url=export)])
   us.append(dict(reference=ref,bbox=bbox,base=base))
  elif crs=='EPSG:3042':
   first=read(ev/(ident+'_tiles_20261031_p0.catalog.json'))['assets'][0];x0,y0,x1,y1=first['native_bbox_epsg25830'];cx=x0+10000;cy=y0+10000;assets=[]
   for iy in range(8):
    for ix in range(8):
     if 2<=iy<6 and 2<=ix<6:continue
     box=[cx-20000+ix*5000,cy-20000+iy*5000,cx-15000+ix*5000,cy-15000+iy*5000]
     subset=f'x({box[0]}:{box[2]}),y({box[1]}:{box[3]})'
     assets.append(dict(id=ident+f'_outer_y{iy}_x{ix}',url=query(first['url'],dict(subset=subset)),native_bbox_epsg25830=box,role='Outer delivery tile; not a new geographic example'))
   assert len(assets)==48 and len(source['members'])==64;spain.append(dict(reference=ref,assets=assets))
   lat,lon=source['centre_wgs84'];old=ref['imagery']['bbox_wgs84'];bbox=[lon+(old[0]-lon)*40/18,lat+(old[1]-lat)*40/18,lon+(old[2]-lon)*40/18,lat+(old[3]-lat)*40/18]
  else:
   retained.append(ref);continue
  spec=next(x['spec'] for x in ins['references'] if x['spec']['id']==ident);im=read(Path(spec['imagery'])/'manifest.json');old=next(x for x in im['assets'] if x['id']==spec['imagery_id'])
  images.append(dict(id=ident+'_imagery',url=query(old['url'],dict(BBOX=','.join(map(str,bbox)),WIDTH='2048',HEIGHT='2048')),reference_id=ident,bbox_wgs84=bbox,prior_metadata=dict(directory=spec['imagery'],archive=spec['imagery_archive'],record=old),role='Wider scientific image context, same frozen named layer/epoch; not terrain eligibility'))
 assert len(us)==3 and len(spain)==2 and len(retained)==1 and len(images)==5
 metadata.append(dict(id='usgs_service',url=locked[0]['service_url']))
 write('PREFLIGHT.json',dict(status='DISCOVERY_ONLY',us_exports=3,spanish_new_delivery_tiles=96,reused_spanish_members=128,retained_reference_ids=[r['id'] for r in retained],reference_count=6,raw_discovery_extent_km=40,planned_sampled_view_km=38,total_new_payload_guard_bytes=4*2**30,actual_eligibility_unapproved=True,source_record_sha256=sha(ev/'source_extent_proposal_20261101_r2/READBACK.json'),inputs_preserved=True))
 md,mr=fetch('metadata',metadata,8*2**20,64*2**20);dem_assets=[]
 for row in us:
  ident=row['reference']['id'];b,_=raw(md,mr,ident+'_export');export=json.loads(b)
  assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(row['base']['export_url']).netloc,export
  q,_=raw(md,mr,ident+'_catalogue');catalogue=json.loads(q);assert catalogue.get('features') and 'error' not in catalogue
  dem_assets.append(dict(id=ident+'_dtm',url=export['href'],reference_id=ident,bbox_wgs84=row['bbox'],source_locked_catalogue=ident+'_catalogue',export_metadata=export))
 ud,ur=fetch('us_native',dem_assets,160*2**20,512*2**20);sources=[]
 for row in us:
  ref=row['reference'];entry=next(x for x in ur['assets'] if x['reference_id']==ref['id']);source=copy.deepcopy(ref['source']);source.update(path=str(ud/'raw_gis_assets.zip'),sha256=ur['archive_sha256'],members=[dict(member=entry['member'],sha256=entry['sha256'],crs='EPSG:4326',registration='Area')])
  sources.append(dict(id=ref['id'],source=source,view_km=38,original_reference=ref))
 for row in spain:
  ref=row['reference'];source=ref['source'];assert sha(source['path'])==source['sha256'];parts=[]
  try:
   for i in range(2):parts.append(fetch(ref['id']+f'_outer_{i}',row['assets'][24*i:24*(i+1)],8*2**20,192*2**20))
  except subprocess.CalledProcessError as exc:
   write(ref['id']+'_UNAVAILABLE.json',dict(status='EXPANSION_UNAVAILABLE_OLD_REFERENCE_RETAINED',error=str(exc),completed_parts=[str(d) for d,m in parts]))
   sources.append(dict(id=ref['id'],source=ref['source'],view_km=18,original_reference=ref,cached_context_reused=True))
   print(ref['id'],'expansion failed; completed parts preserved, old context retained',flush=True)
   continue
  combined=out/(ref['id']+'.zip');members=[]
  with zipfile.ZipFile(combined,'x',compression=zipfile.ZIP_STORED) as target:
   with zipfile.ZipFile(source['path']) as old:
    for member in source['members']:
     data=old.read(member['member']);assert hashlib.sha256(data).hexdigest()==member['sha256'];target.writestr(member['member'],data);members.append(member)
   for directory,manifest in parts:
    with zipfile.ZipFile(directory/'raw_gis_assets.zip') as z:
     for asset in manifest['assets']:
      data=z.read(asset['member']);assert hashlib.sha256(data).hexdigest()==asset['sha256'];target.writestr(asset['member'],data)
      members.append(dict(member=asset['member'],sha256=asset['sha256'],crs=source['members'][0]['crs'],registration=source['members'][0]['registration']))
  with combined.open('r+b') as f:f.flush();os.fsync(f.fileno())
  with zipfile.ZipFile(combined) as z:assert z.testzip() is None and len(z.namelist())==112
  new=copy.deepcopy(source);new.update(path=str(combined),sha256=sha(combined),members=members)
  sources.append(dict(id=ref['id'],source=new,view_km=38,original_reference=ref))
  write(ref['id']+'_SOURCE.json',sources[-1]);print(ref['id'],'central native data reused exactly',flush=True)
 for ref in retained:sources.append(dict(id=ref['id'],source=ref['source'],view_km=18,original_reference=ref,cached_context_reused=True))
 write('SOURCES.json',dict(status='DISCOVERY_NOT_ELIGIBILITY',sources=sources,metadata_directory=str(md),native_data_complete=True,terrain_attempts=0,physical_steps=0))
 expanded={r['id'] for r in sources if not r.get('cached_context_reused')}
 images=[r for r in images if r['reference_id'] in expanded]
 ip,im=fetch('imagery',images,32*2**20,160*2**20)
 write('READBACK.json',dict(status='RAW_DISCOVERY_COMPLETE_NOT_SOURCE_QUALIFICATION',source_manifest_sha256=sha(out/'SOURCES.json'),imagery_directory=str(ip),imagery_manifest_sha256=sha(ip/'manifest.json'),source_count=6,new_footprints_adopted=False,terrain_attempts=0,layouts=0,physical_steps=0,limitations=['Actual raster/georeferencing/overlap/imagery readback still required.','No new source mask is eligible until reviewed.','Existing scarp exclusions and accepted examples remain unchanged.']))
 print('wider raw discovery complete',flush=True)

