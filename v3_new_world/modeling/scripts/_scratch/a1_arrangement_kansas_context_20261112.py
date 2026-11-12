"""One bounded alternative imagery check inside the approved Kansas frame.
REUSE CHECK: a1_expansion_acquire and verified_windows_response from the
existing v11 downloader. DEM, old imagery and accepted masks remain intact.
"""
from pathlib import Path
from urllib.parse import urlencode,urlsplit
import argparse,hashlib,json,sys,traceback,time
from c1_etopo_windows_v11 import verified_windows_response
from PIL import Image
from pyproj import CRS
from rasterio.warp import transform_bounds
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir();start=time.monotonic()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
proof=B/'av12/out/REPORT.json';assert read(proof)['passed'] and read(proof)['minimum_planning_shortfall_km2']>0
approved=B/'a1_expansion_checkpoint_20261112/APPROVAL.json';assert read(approved)['author_reply_verbatim']=='Approve Kansas expansion'
old=B/'a1_expansion_acquire_20261112/out/REPORT.json'
target=CRS.from_proj4('+proj=aeqd +lat_0=39.5 +lon_0=-100.5 +datum=WGS84 +units=m +no_defs')
bbox=list(transform_bounds(target,4326,27500,-34500,34500,34500,densify_pts=41))
result=dict(status='KANSAS_APPROVED_FOOTPRINT_CONTEXT_CHECK',shortfall_proof_sha256=sha(proof),footprint_approval_sha256=sha(approved),bbox_wgs84=bbox,assets=[],new_admission=False,new_elevation_provider=False,layouts=0)
def save():(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
def fetch(name,url,cap,seconds):
    assert time.monotonic()-start<100
    with verified_windows_response(url,cap,O/name,request_seconds=seconds):pass
    p=O/name/'response.bin';result['assets'].append(dict(id=name,path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url));save();return p
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
service_path=B/'ak12/out/service/response.bin';service=read(service_path);assert 'error' not in service
assert read(B/'ak12/out/catalogue/response.bin').get('exceededTransferLimit') is True
result.update(reused_service_sha256=sha(service_path),diagnosis='Broad query was truncated at the advertised 50-record limit. Restrict this check to the east strip already inside the approved 65 km view, with complete locked primary NAIP IDs.',proposed_view_bounds_m=[28500,-32500,32500,32500])
fields=[f['name'] for f in service.get('fields',[])];result['service_fields']=fields;result['service_description']=service.get('serviceDescription');result['copyright']=service.get('copyrightText');result['mosaic_rules']=service.get('defaultMosaicMethod');save()
catalog=read(fetch('catalogue',base+'/query?'+urlencode(dict(f='json',where='Category=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',outSR=4326,resultRecordCount=50)),5000000,18))
assert 'error' not in catalog and not catalog.get('exceededTransferLimit') and catalog.get('features')
ids=sorted(f['attributes']['OBJECTID'] for f in catalog['features']);assert len(ids)<=service['maxMosaicImageCount']
assert {f['attributes']['Year'] for f in catalog['features']}=={2023}
result.update(catalogue_records=len(ids),locked_image_ids=ids,image_year=2023);save()
mosaic=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST'))
export=read(fetch('export',base+'/exportImage?'+urlencode(dict(f='json',bbox=','.join(map(str,bbox)),bboxSR=4326,imageSR=4326,size='512,4000',format='png32',mosaicRule=mosaic,interpolation='RSP_BilinearInterpolation',adjustAspectRatio='false')),1000000,25));assert 'href' in export
assert urlsplit(export['href']).hostname==urlsplit(base).hostname
image=fetch('imagery',export['href'],70000000,25)
with Image.open(image) as im:assert im.size==(512,4000);im.verify()
result['export']=export;result['image']=dict(path=str(image.relative_to(R)),sha256=sha(image),bbox_wgs84=[export['extent'][k] for k in ('xmin','ymin','xmax','ymax')],width=export['width'],height=export['height']);save()
layer='https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60'
ids_doc=read(fetch('water_ids',layer+'/query?'+urlencode(dict(f='json',where='1=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')),1000000,15));assert 'error' not in ids_doc
ids=sorted(ids_doc.get('objectIds') or []);assert len(ids)<=500
features=[]
if ids:
    features=read(fetch('water',layer+'/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,ids)),outFields='*',returnGeometry='true',outSR=4326,returnZ='false')),10000000,15))['features']
assert sorted(int(f['properties']['OBJECTID']) for f in features)==ids
(O/'water.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)),encoding='utf-8')
result.update(status='CONTEXT_RETAINED_REQUIRES_REGISTRATION_AND_SCREENING',water_features=len(ids),water_sha256=sha(O/'water.geojson'),seconds=time.monotonic()-start);save()
