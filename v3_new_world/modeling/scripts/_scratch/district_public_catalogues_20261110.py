"""Bounded public coverage probes using the existing durable raw-GIS importer.
No roster entry is counted as a sample; empty public coverage remains evidence.
"""
from pathlib import Path
import hashlib, json, math, os, subprocess, sys, time, zipfile
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[4]
B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_public_catalogues_20261110/out'; OUT.mkdir(); WORK=OUT.with_name('work'); WORK.mkdir()
SCRIPTS=ROOT/'v3_new_world/modeling/scripts'
deadline=time.monotonic()+1300
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj):
    with p.open('x',encoding='utf-8') as f: json.dump(obj,f,indent=2); f.flush(); os.fsync(f.fileno())
def fetch(name,url):
    left=min(120,int(deadline-time.monotonic()-40))
    if left<40: raise TimeoutError('Global discovery allocation exhausted')
    cat=OUT/(name+'.catalog.json'); dest=OUT/name
    save(cat,dict(purpose='raw-gis-discovery',max_download_bytes=16*2**20,max_asset_bytes=16*2**20,assets=[dict(id=name,url=url)]))
    with (WORK/(name+'.log')).open('x') as log:
        proc=subprocess.run([sys.executable,'-B',str(SCRIPTS/'c1_etopo_windows_v8.py'),'--raw-gis-catalog',str(cat),'--out',str(dest),'--budget-seconds',str(left),'--raw-response-evidence'],stdout=log,stderr=log)
    if not (dest/'manifest.json').exists(): return None,dict(status='WORKER_FAILED',exit=proc.returncode)
    m=read(dest/'manifest.json')
    if not m['download_complete']: return None,dict(status='ACQUISITION_FAILED',failure=m.get('failure'))
    with zipfile.ZipFile(dest/'raw_gis_assets.zip') as z: raw=z.read(m['assets'][0]['member'])
    assert hashlib.sha256(raw).hexdigest()==m['assets'][0]['sha256']
    try: body=json.loads(raw)
    except ValueError: return None,dict(status='NON_JSON_RESPONSE',bytes=len(raw))
    save(OUT/(name+'.json'),body)
    return body,dict(status='METADATA_RETAINED',sha256=m['assets'][0]['sha256'],bytes=len(raw))

rows=read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']; results=[]
root,receipt=fetch('pgc_collections','https://stac.pgc.umn.edu/api/v1/collections')
results.append(dict(id='pgc_collections',**receipt))
service='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer'
meta,receipt=fetch('usgs_service',service+'?f=json');results.append(dict(id='usgs_service',**receipt))
pgc_up=bool(root and 'collections' in root)
for row in rows:
    provider=row['provider']; lat,lon=row['centre_latlon']; half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20)
    # Catalogue search uses a conservative envelope; it is not an admitted mask.
    half*=1.3
    bbox=[lon-half/(111.32*math.cos(math.radians(lat))),lat-half/111.1,lon+half/(111.32*math.cos(math.radians(lat))),lat+half/111.1]
    collection=None; route=None
    if provider.startswith('US3DEP'):
        route='USGS'
        query=dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR='4326',spatialRel='esriSpatialRelIntersects',where='Category=1',outFields='*',returnGeometry='true',outSR='4326',f='json')
        url=service+'/query?'+urlencode(query)
    elif provider.startswith(('ARCTICDEM','EARTHDEM','HMA8')):
        route='PGC'
        collection='arcticdem-mosaics-v4.1-2m' if provider.startswith('ARCTICDEM') else 'earthdem-strips-s2s041-2m'
        if not pgc_up:
            results.append(dict(id=row['id'],bank=row['bank'],route=route,status='SERVICE_DISCOVERY_FAILED'));continue
        url='https://stac.pgc.umn.edu/api/v1/search?'+urlencode(dict(collections=collection,bbox=','.join(map(str,bbox)),limit=100))
    else: continue
    body,receipt=fetch(row['id'],url)
    result=dict(id=row['id'],bank=row['bank'],route=route,collection=collection,search_bbox_wgs84=bbox,**receipt)
    if body is not None:
        result.update(returned_features=len(body.get('features',[])),error=body.get('error'),has_next=any(l.get('rel')=='next' for l in body.get('links',[])),exceeded_transfer_limit=body.get('exceededTransferLimit',False))
        if route=='USGS':result['products']=sorted({str(f['attributes'].get('ProductName')) for f in body.get('features',[])})
    results.append(result)
    save(OUT/(row['id']+'.receipt.json'),result)
save(OUT/'REPORT.json',dict(status='PUBLIC_COVERAGE_PROBED_NOT_SAMPLED',results=results,layouts=0,terrain_attempts=0))
