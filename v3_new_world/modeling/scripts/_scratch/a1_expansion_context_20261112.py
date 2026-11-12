"""Retain successful DEM; bounded smaller WELD context after zero-byte timeout.
Reuse verified_windows_response and the earlier complete-ID water protocol.
One 2048-pixel request, no repeat of failed 3072 request, no DEM refetch.
"""
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
import argparse,hashlib,json,sys,time,traceback,zipfile
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir();start=time.monotonic()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
old=B/'a1_expansion_acquire_20261112/out';r=read(old/'REPORT.json');bbox=r['raw_bbox_wgs84']
def save():(O/'REPORT.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
for item in r['assets']:assert sha(R/item['path'])==item['sha256']
dem=old/'dem/response.bin';archive=old/'source.zip'
with zipfile.ZipFile(archive) as z:assert hashlib.sha256(z.read('kansas_west.tif')).hexdigest()==sha(dem)
r['source']=dict(id='kansas_west_dtm',format='gdal_average_geotiff_zip',path=str(archive),sha256=sha(archive),centre_wgs84=[39.5,-100.5],members=[dict(member='kansas_west.tif',sha256=sha(dem),crs='EPSG:4326',registration='Area')],vertical_datum='North American Vertical Datum of 1988 (NAVD 88)')
def fetch(ident,url,cap,seconds):
    if time.monotonic()-start>72:raise TimeoutError('Context recovery reserve reached')
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin';r['assets'].append(dict(id=ident,path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url));save();return p
failed=read(old/'imagery/curl_stats.json');assert failed['exitcode']==28 and failed['size_download']==0
u=urlsplit(failed['url']);q={k:v[-1] for k,v in parse_qs(u.query).items()};q.update(WIDTH='2048',HEIGHT='2048')
p=fetch('imagery_2048',urlunsplit((u.scheme,u.netloc,u.path,urlencode(q),'')),20000000,25)
with Image.open(p) as im:assert im.size==(2048,2048);im.verify()
r['imagery']=dict(path=str(p.relative_to(R)),sha256=sha(p),bbox_wgs84=bbox,shape=[2048,2048],product='NASA Landsat WELD annual 30 m',epoch='2000-12-01',nominal_request_sampling_m=69000/2048)
layer='https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60'
meta=read(fetch('water_ids',layer+'/query?'+urlencode(dict(f='json',where='1=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')),2000000,15));assert 'error' not in meta
ids=sorted(meta.get('objectIds') or []);assert len(ids)<=2000;features=[]
for k in range(0,len(ids),500):
    p=fetch('water_'+str(k//500),layer+'/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,ids[k:k+500])),outFields='*',returnGeometry='true',outSR=4326,returnZ='false')),8000000,15);features.extend(read(p)['features'])
assert sorted(int(f['properties']['OBJECTID']) for f in features)==ids
(O/'water.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)),encoding='utf-8')
r.update(status='RAW_EXPANSION_WITH_BOUNDED_CONTEXT_RECOVERY',water_count=len(ids),water_sha256=sha(O/'water.geojson'),catalogue_attributes=read(old/'catalogue/response.bin')['features'][0]['attributes'],export=read(old/'export/response.bin'),approval_path=str((old/'APPROVAL.json').relative_to(R)),approval_sha256=sha(old/'APPROVAL.json'),recovery='3072 WELD request timed out after 25 seconds with zero bytes; one 2048-pixel request has about 33.7 m nominal support. DEM and archive reused without download or copy.');save();print(json.dumps(dict(water_count=len(ids),elapsed=time.monotonic()-start)))
