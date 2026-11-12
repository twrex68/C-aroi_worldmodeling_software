"""Bounded approved Kansas expansion, retaining raw source identities.
REUSE CHECK: extend the trio acquisition recipe with verified_windows_response
from c1_etopo_windows_v11; use the existing locked 3DEP and WELD endpoints
and complete-ID 3DHP protocol. Scratch orchestration, never imported.
"""
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode
import argparse,hashlib,json,sys,traceback,time,zipfile
from pyproj import CRS
from rasterio.warp import transform_bounds
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir();start=time.monotonic()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
def save(name,j):(O/name).write_text(json.dumps(j,indent=2)+'\n',encoding='utf-8')
approval=dict(author_reply_verbatim='Approve Kansas expansion',date='2026-11-12',source_id='kansas_west',centre_latlon=[39.5,-100.5],view_km=65,raw_context_km=69,owned_seconds=400,output_bytes=500000000,layouts=1,additional_resource_allowance=0,source_admission=False,arrangement_or_fit=False,proposal_path='ChatGPT/world_model/A1_50M_BINDING_2026-11-12.md',proposal_sha256=sha(R/'ChatGPT/world_model/A1_50M_BINDING_2026-11-12.md'),question_verbatim='Approve expanding the existing Kansas source, centred at 39.50 degrees N, 100.50 degrees W, from a 50 x 50 km view to 65 x 65 km, with 69 x 69 km download context? The proposal uses 400 seconds, 500 MB and one existing layout. New masks would still need confirmation.')
save('APPROVAL.json',approval)
result=dict(status='APPROVED_EXPANSION_RAW_ACQUISITION',assets=[],newly_admitted_km2=0,layouts=0)
def fetch(ident,url,cap,seconds):
    if time.monotonic()-start>145:raise TimeoutError('Acquisition reserve reached')
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin';row=dict(id=ident,path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url);result['assets'].append(row);save('REPORT.json',result);return p
def query(url,changes):
    u=urlsplit(url);q={k:v[-1] for k,v in parse_qs(u.query).items()};q.update(changes);return urlunsplit((u.scheme,u.netloc,u.path,urlencode(q),''))
base=next(r for r in read(B/'additional_bare_earth_20261031.catalog.json')['assets'] if r['centre_wgs84']==[39.5,-100.5])
target=CRS.from_proj4('+proj=aeqd +lat_0=39.5 +lon_0=-100.5 +datum=WGS84 +units=m +no_defs')
bbox=list(transform_bounds(target,4326,-34500,-34500,34500,34500,densify_pts=41));result.update(raw_bbox_wgs84=bbox,target_crs_wkt=target.to_wkt(),target_bounds_m=[-32500,-32500,32500,32500])
catalog=read(fetch('catalogue',base['catalog_query_url'],2000000,18));assert len(catalog['features'])==1 and catalog['features'][0]['attributes']['OBJECTID']==4692
service=read(fetch('service',base['service_url'],4000000,18));assert 'error' not in service
export=read(fetch('export',query(base['export_url'],dict(bbox=','.join(map(str,bbox)),size='4096,4096')),2000000,30));assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(base['export_url']).netloc
dem=fetch('dem',export['href'],80000000,35)
archive=O/'source.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:z.write(dem,'kansas_west.tif')
result['source']=dict(id='kansas_west_dtm',format='gdal_average_geotiff_zip',path=str(archive),sha256=sha(archive),centre_wgs84=[39.5,-100.5],members=[dict(member='kansas_west.tif',sha256=sha(dem),crs='EPSG:4326',registration='Area')],vertical_datum='North American Vertical Datum of 1988 (NAVD 88)')
old=next(r for r in read(B/'trio_widened_acquisition_20261109_r2/imagery_widened/manifest.json')['assets'] if r['reference_id']=='kansas_west')
image=fetch('imagery',query(old['url'],dict(BBOX=','.join(map(str,bbox)),WIDTH='3072',HEIGHT='3072')),30000000,25)
with Image.open(image) as im:assert im.size==(3072,3072);im.verify()
result['imagery']=dict(path=str(image.relative_to(R)),sha256=sha(image),bbox_wgs84=bbox,shape=[3072,3072],product='NASA Landsat WELD annual 30 m',epoch='2000-12-01',nominal_request_sampling_m=69000/3072)
layer='https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60'
meta=read(fetch('water_ids',layer+'/query?'+urlencode(dict(f='json',where='1=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')),2000000,18));assert 'error' not in meta
ids=sorted(meta.get('objectIds') or []);assert len(ids)<=2000;features=[]
for k in range(0,len(ids),500):
    p=fetch('water_'+str(k//500),layer+'/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,ids[k:k+500])),outFields='*',returnGeometry='true',outSR=4326,returnZ='false')),8000000,18);features.extend(read(p)['features'])
assert sorted(int(f['properties']['OBJECTID']) for f in features)==ids
save('water.geojson',dict(type='FeatureCollection',features=features));result.update(water_count=len(ids),water_sha256=sha(O/'water.geojson'),catalogue_attributes=catalog['features'][0]['attributes'],export=export,approval_sha256=sha(O/'APPROVAL.json'),limitations=['WELD is dated 2000, not current imagery.','A bounding geographic rectangle contains the approved 69 km raw square; admission is confined to the 65 km AEQD view.','No new source admitted; all prior grids and masks remain unchanged.']);save('REPORT.json',result)
print(json.dumps(dict(assets=len(result['assets']),water_features=len(ids),bytes=sum(r['bytes'] for r in result['assets']),elapsed=time.monotonic()-start)))
