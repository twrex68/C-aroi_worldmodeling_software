"""Discover documented alternate GNS WFS and dated Environment Canterbury items."""
import argparse, hashlib, json, time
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
def fetch(name,url,seconds,xml=False):
    row=dict(id=name,url=url);report['responses'].append(row)
    try:
        with verified_windows_response(url,8_000_000,a.out/name,request_seconds=seconds):pass
        p=a.out/name/'response.bin'
        data=ET.fromstring(p.read_bytes()) if xml else read(p)
        if not xml:
            assert not data.get('error'),data.get('error')
            (a.out/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
        else:
            (a.out/(name+'.xml')).write_bytes(p.read_bytes())
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
        save();return data
    except Exception as exc:
        row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
caps=fetch('gns_wfs_capabilities','https://maps.gns.cri.nz/geology/wfs?service=WFS&request=GetCapabilities&version=1.0.0',20,True)
if caps is not None:
    rows=[]
    for feature in caps.iter():
        if feature.tag.split('}')[-1]!='FeatureType':continue
        values={c.tag.split('}')[-1]:c.text for c in feature}
        if 'geol' in str(values).lower():rows.append(values)
    report['gns_layers']=rows
base='https://gisimagery.ecan.govt.nz/arcgis/rest/services/Imagery/Latest_Imagery/ImageServer'
fetch('ecan_service',base+'?f=json',10)
b=meta['sources'][2]['study_bounds']['2193']
q=dict(f='json',where='Category=1',geometry=','.join(map(str,b)),geometryType='esriGeometryEnvelope',inSR=2193,
    spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='false')
data=fetch('ecan_items',base+'/query?'+urlencode(q),20)
if data:
    report['ecan_catalogue_complete']=not data.get('exceededTransferLimit',False)
    report['ecan_items']=len(data.get('features',[]))
report.update(status='DISCOVERY_COMPLETE_NOT_QUALIFIED',seconds=time.monotonic()-start);save()
