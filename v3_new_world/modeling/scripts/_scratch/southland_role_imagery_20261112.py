"""Dated rural imagery for the existing exact Southland reference frame.
REUSE CHECK: verified HTTPS helper, saved ArcGIS layer metadata and the pinned
local AEQD source frame. Rural layer only, no undocumented fallback mosaic.
"""
from pathlib import Path
from urllib.parse import urlencode,urlparse
import argparse,hashlib,json,traceback,sys
import numpy as np
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
row=read(B/'lc12/out/REPORT.json')['sources'][0];assert row['id']=='nz_southland_downs'
base='https://maps.es.govt.nz/image/rest/services/Imagery/ImageCache2023/MapServer'
report=dict(source=row['id'],inputs=[dict(path=row['path'],sha256=row['sha256'])],results=[],new_admission_km2=0,layouts=0)
def save(): (O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(name,url,cap=8000000):
    r=dict(id=name,url=url);report['results'].append(r)
    try:
        with verified_windows_response(url,cap,O/name,request_seconds=22):pass
        p=O/name/'response.bin';r.update(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return p
    except Exception as exc:r['failure']=repr(exc);save();return None
bb=row['bbox_wgs84']
args=dict(f='json',where='Category=1',geometry=','.join(map(str,bb)),geometryType='esriGeometryEnvelope',inSR=4326,
    spatialRel='esriSpatialRelIntersects',outFields='OBJECTID,Name,DateCaptured,LowPS,HighPS',returnGeometry='true',outSR=4326,resultRecordCount=2000)
fp=fetch('rural_footprints',base+'/7/query?'+urlencode(args))
if fp:
    q=read(fp);assert 'error' not in q,q
    report['footprints']=dict(count=len(q['features']),exceeded_transfer_limit=q.get('exceededTransferLimit',False),
        dates=sorted(set(str(f['attributes'].get('DateCaptured')) for f in q['features'])),field_metadata=q['fields'])
sr=json.dumps(dict(wkt=row['crs_wkt']),separators=(',',':'))
args=dict(f='json',bbox='-25000,-25000,25000,25000',bboxSR=sr,imageSR=sr,size='4000,4000',format='png32',transparent='true',layers='show:8',dpi=96)
mp=fetch('rural_export_metadata',base+'/export?'+urlencode(args))
if mp:
    q=read(mp);assert 'error' not in q,q
    assert q['width']==q['height']==4000
    ex=q['extent'];assert all(abs(ex[k]-v)<.01 for k,v in zip(('xmin','ymin','xmax','ymax'),(-25000,-25000,25000,25000))),ex
    url=q['href'];assert urlparse(url).hostname=='maps.es.govt.nz' and url.startswith('https://')
    p=fetch('rural_image',url,35000000)
    if p:
        a=np.asarray(Image.open(p).convert('RGBA'));assert a.shape==(4000,4000,4)
        report['image']=dict(path=p.relative_to(R).as_posix(),sha256=sha(p),shape=list(a.shape),extent=ex,
            transform=[12.5,0,-25000,0,-12.5,25000,0,0,1],opaque_km2=int((a[:,:,3]==255).sum())*.00015625,
            partial_alpha_pixels=int(((a[:,:,3]>0)&(a[:,:,3]<255)).sum()),source_layer=8,
            native_product_spacing_m=.25,delivered_spacing_m=12.5,source_package_sha256=row['sha256'])
save()
