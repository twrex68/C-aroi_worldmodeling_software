"""Bounded provider mapping and Canterbury imagery COG index discovery."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode
import xml.etree.ElementTree as ET
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/REPORT.json')
report=dict(status='IN_PROGRESS',responses=[],qualified=False);start=time.monotonic()
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(name,url,seconds=15,xml=False):
    row=dict(id=name,url=url);report['responses'].append(row)
    try:
        with verified_windows_response(url,15_000_000,a.out/name,request_seconds=seconds):pass
        p=a.out/name/'response.bin';v=ET.fromstring(p.read_bytes()) if xml else read(p)
        if not xml:
            assert not v.get('error'),v.get('error')
            (a.out/(name+'.json')).write_text(json.dumps(v,indent=2),encoding='utf-8')
        else:(a.out/(name+'.xml')).write_bytes(p.read_bytes())
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return v
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
# Exact prefix was published in LINZ's aerial tileset configuration.
prefix='2193/canterbury_2024_0.2m/01JEQ87YCWJG5GSV4R20D2ZV00/'
v=fetch('canterbury_basemaps_index','https://linz-basemaps.s3.ap-southeast-2.amazonaws.com/?'+urlencode({'list-type':2,'prefix':prefix,'max-keys':1000}),12,True)
if v is not None:
    n={'s':'http://s3.amazonaws.com/doc/2006-03-01/'}
    report['basemaps_index']=dict(truncated=v.findtext('s:IsTruncated',namespaces=n),files=[{c.tag.split('}')[-1]:c.text for c in r} for r in v.findall('s:Contents',n)])
base='https://gis.dogami.oregon.gov/arcgis/rest/services/Public/OGDC6/MapServer/3'
fetch('western_cascades_geology_layer',base+'?f=json',10)
b=meta['sources'][0]['study_bounds']['4326']
q=dict(f='geojson',where='1=1',geometry=','.join(map(str,b)),geometryType='esriGeometryEnvelope',inSR=4326,
    spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',outSR=4326)
g=fetch('western_cascades_geology',base+'/query?'+urlencode(q),25)
if g:report['western_geology']=dict(features=len(g.get('features',[])),exceeded_transfer_limit=g.get('exceededTransferLimit'),qualification=False)
report.update(status='MAPPING_ROUTE_CHECK_COMPLETE_NOT_QUALIFIED',seconds=time.monotonic()-start);save()
