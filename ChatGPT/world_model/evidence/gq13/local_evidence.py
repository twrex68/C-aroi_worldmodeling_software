"""Bounded finer fan imagery and retained Canterbury structural context.

Reuse gs13 HTTP custody and gc13 segment-distance calculation. No elevation.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
import numpy as np
from rasterio.warp import transform_geom
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
focus=read(D/'focus_r1/out/FOCUS.json');req=[]
for row in focus['guadix']:
    q=dict(row);q['url']='https://www.ign.es/wms-inspire/pnoa-ma?'+urlencode(dict(service='WMS',version='1.3.0',request='GetMap',layers='OI.OrthoimageCoverage',styles='',crs=row['crs'],bbox=','.join(map(str,row['bbox'])),width=row['width'],height=row['height'],format='image/jpeg'));req.append(q)
def fetch(q):
    q=dict(q)
    try:
        folder=a.out/q['id']
        with verified_windows_response(q['url'],3000000,folder,request_seconds=10):pass
        p=folder/'response.bin';assert p.read_bytes()[:2]==b'\xff\xd8';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p))
    except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    return q
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(fetch,req))
cp=R/'ChatGPT/world_model/evidence/cq13/context_r1/out/faults/response.bin';features=read(cp)['features'];centre=np.array(focus['canterbury']['windows'][1]['centre']);near=[]
for f in features:
    if not any('reverse' in str(f['properties'].get(k,'')).lower() for k in ('dom_sense','sub_sense')):continue
    g=transform_geom(4326,32759,f['geometry']);lines=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']];best=float('inf');nearest=None
    for line in lines:
        v=np.asarray(line)[:,:2];s=v[:-1];d=v[1:]-s;den=(d*d).sum(1);ph=np.divide(((centre-s)*d).sum(1),den,out=np.zeros_like(den),where=den>0).clip(0,1);points=s+ph[:,None]*d;ds=((points-centre)**2).sum(1);idx=int(ds.argmin())
        if ds[idx]<best:best=float(ds[idx]);nearest=points[idx].tolist()
    near.append(dict(id=f['id'],properties=f['properties'],distance_m=best**.5,nearest_point=nearest,geometry=g))
near=sorted(near,key=lambda x:x['distance_m'])[:5]
out=dict(focus_sha256=sha(D/'focus_r1/out/FOCUS.json'),faults_path=cp.relative_to(R).as_posix(),faults_sha256=sha(cp),guadix=rows,
    canterbury_centre=centre.tolist(),nearest_reverse_faults=near,source_admissions=0,limits=['Proximity is context, not a core boundary or causal proof.','Finer imagery identifies visible works, not their elevation error.'])
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(guadix=[dict(id=x['id'],status=x['status']) for x in rows],near=[dict(distance_m=x['distance_m'],properties=x['properties']) for x in near]),indent=2))
