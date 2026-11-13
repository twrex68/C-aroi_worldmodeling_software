"""Resolve the observed DOGAMI transfer limit with exact object-id pagination."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=a.root/'ChatGPT/world_model/evidence/sa13';start=time.monotonic()
report=dict(status='IN_PROGRESS',responses=[],pages=[],query_complete=False,qualified=False)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(name,url):
    row=dict(id=name,url=url);report['responses'].append(row)
    if time.monotonic()-start>25:row['status']='NOT_ATTEMPTED_TIME_RESERVE';save();return None
    try:
        with verified_windows_response(url,12_000_000,a.out/name,request_seconds=12):pass
        p=a.out/name/'response.bin';v=read(p);assert not v.get('error'),v.get('error')
        (a.out/(name+'.json')).write_text(json.dumps(v,separators=(',',':')),encoding='utf-8')
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return v
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
base='https://gis.dogami.oregon.gov/arcgis/rest/services/Public/OGDC6/MapServer/3'
b=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/REPORT.json')['sources'][0]['study_bounds']['4326']
q=dict(f='json',where='1=1',geometry=','.join(map(str,b)),geometryType='esriGeometryEnvelope',inSR=4326,
    spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')
data=fetch('all_ids',base+'/query?'+urlencode(q))
if data:
    ids=set(data['objectIds']);field=data['objectIdFieldName']
    old=D/'mapping_routes_r1/out/western_cascades_geology.json'
    have={f['properties'][field] for f in read(old)['features']};assert have<=ids
    report.update(total_ids=len(ids),id_field=field,reused_page=old.relative_to(a.root).as_posix(),reused_page_sha256=sha(old))
    missing=sorted(ids-have);report['missing_initially']=len(missing)
    for offset in range(0,min(len(missing),1000),500):
        page=missing[offset:offset+500]
        q=dict(f='geojson',objectIds=','.join(map(str,page)),outFields='*',returnGeometry='true',outSR=4326)
        v=fetch('page_'+str(offset),base+'/query?'+urlencode(q))
        if v is None:break
        assert not v.get('exceededTransferLimit') and {f['properties'][field] for f in v['features']}==set(page)
        p=a.out/('page_'+str(offset)+'.json');report['pages'].append(dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p),features=len(page)))
        have.update(page);save()
    report.update(query_complete=have==ids,retained_ids=len(have),missing_ids=sorted(ids-have))
report.update(status='PAGINATION_FINISHED_NOT_QUALIFIED',seconds=time.monotonic()-start);save()
