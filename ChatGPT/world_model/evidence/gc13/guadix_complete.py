"""Recover exact missing map IDs and use declared WMS layers, retaining failures."""
import argparse,hashlib,json,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
oldp=R/'ChatGPT/world_model/evidence/gc13/guadix_r1/out/REPORT.json';old=read(oldp);rows={x['id']:x for x in old['responses']}
report=dict(previous_report_sha256=sha(oldp),responses=[],qualified=False)
def fetch(ident,url,limit,seconds):
    row=dict(id=ident,url=url)
    try:
        folder=a.out/ident
        with verified_windows_response(url,limit,folder,request_seconds=seconds):pass
        p=folder/'response.bin';raw=p.read_bytes()
        if b'ServiceException' in raw[:1200] or b'Internal Server Error' in raw[:1200]:raise ValueError('Provider returned an exception document, not requested content')
        row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    report['responses'].append(row);save(a.out/'REPORT.json',report);return row
for ident in ('magna_ids','magna_units'):assert sha(R/rows[ident]['path'])==rows[ident]['sha256']
ids=read(R/rows['magna_ids']['path']);prior=read(R/rows['magna_units']['path']);field=ids['objectIdFieldName'];fs=prior['features']
missing=sorted(set(ids['objectIds'])-{f['properties'][field] for f in fs});assert len(missing)==549
url='https://mapas.igme.es/gis/rest/services/Cartografia_Geologica/IGME_MAGNA_50/MapServer/11/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,missing)),outSR=25830,outFields='*',returnGeometry='true'))
row=fetch('missing_units',url,14000000,12)
if row['status']=='RETAINED':
    tail=read(R/row['path']);assert not tail.get('exceededTransferLimit',False)
    assert {f['properties'][field] for f in tail['features']}==set(missing)
    fs+=tail['features'];assert len(fs)==len({f['properties'][field] for f in fs})==len(ids['objectIds'])
    save(a.out/'COMPLETE_UNITS.geojson',dict(type='FeatureCollection',crs=prior['crs'],features=sorted(fs,key=lambda f:f['properties'][field])))
    report['geology']=dict(features=len(fs),exact_id_set=True,path=(a.out/'COMPLETE_UNITS.geojson').relative_to(R).as_posix(),sha256=sha(a.out/'COMPLETE_UNITS.geojson'),original_geometry=True)
wms='https://www.ign.es/wms-inspire/pnoa-ma?'
cap=fetch('pnoa_capabilities',wms+urlencode(dict(service='WMS',version='1.3.0',request='GetCapabilities')),2000000,8)
if cap['status']=='RETAINED':
    doc=ET.fromstring((R/cap['path']).read_bytes());ns={'w':'http://www.opengis.net/wms'}
    layers=[dict(name=e.findtext('w:Name',namespaces=ns),title=e.findtext('w:Title',namespaces=ns),queryable=e.get('queryable')) for e in doc.findall('.//w:Layer',ns)]
    report['layers']=layers
    assert any(x['name']=='OI.OrthoimageCoverage' for x in layers)
    base=dict(service='WMS',version='1.3.0',layers='OI.OrthoimageCoverage',styles='',crs='EPSG:25830',bbox=','.join(map(str,old['bounds'])),width=780,height=780,format='image/png')
    im=fetch('pnoa_overview',wms+urlencode(dict(base,request='GetMap')),6000000,16)
    if im['status']=='RETAINED':
        with Image.open(R/im['path']) as img:
            img.load();assert img.size==(780,780);img.save(a.out/'guadix_pnoa_raw.png')
        report['image']=dict(path=(a.out/'guadix_pnoa_raw.png').relative_to(R).as_posix(),sha256=sha(a.out/'guadix_pnoa_raw.png'),bounds=old['bounds'],crs='EPSG:25830',shape=[780,780],nominal_pixel_m=50,coverage_qualified=False)
    queryable=[x['name'] for x in layers if x['queryable']=='1' and x['name']]
    for k,layer in enumerate(queryable[:2]):
        fetch('pnoa_info_'+str(k),wms+urlencode(dict(base,request='GetFeatureInfo',layers=layer,query_layers=layer,info_format='text/html',i=390,j=390,feature_count=10)),500000,6)
save(a.out/'REPORT.json',report)
print(json.dumps(dict(geology=report.get('geology'),layers=report.get('layers'),image=report.get('image'),responses=[dict(id=x['id'],status=x['status']) for x in report['responses']]),indent=2))
