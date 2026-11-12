"""Use the service's native EPSG:2193 after its custom-WKT export was empty.
REUSE CHECK: previous footprint catalogue and bounded transport. Validate the
returned CRS before downloading an image; keep the failed empty export.
"""
from pathlib import Path
from urllib.parse import urlencode,urlparse
import argparse,hashlib,json,sys,traceback,math
import numpy as np
from PIL import Image
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
row=read(B/'lc12/out/REPORT.json')['sources'][0];prior=read(B/'ri12/out/REPORT.json')
assert prior['image']['opaque_km2']==0 and prior['image']['extent']['spatialReference']['wkid']==2193
tr=Transformer.from_crs(row['crs_wkt'],2193,always_xy=True)
edge=np.linspace(-25000,25000,101);x,y=tr.transform(np.r_[edge,edge,np.full(101,-25000),np.full(101,25000)],np.r_[np.full(101,-25000),np.full(101,25000),edge,edge])
cx=(min(x)+max(x))/2;cy=(min(y)+max(y))/2;half=math.ceil(max(max(x)-min(x),max(y)-min(y))/25)*12.5
bounds=[cx-half,cy-half,cx+half,cy+half]
report=dict(source=row['id'],prior_export='REJECTED_WRONG_CRS_EMPTY_IMAGE',prior_report_sha256=sha(B/'ri12/out/REPORT.json'),
    source_package_sha256=row['sha256'],results=[],new_admission_km2=0,layouts=0)
def save():(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(name,url,cap):
    r=dict(id=name,url=url);report['results'].append(r)
    with verified_windows_response(url,cap,O/name,request_seconds=28):pass
    p=O/name/'response.bin';r.update(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return p
base='https://maps.es.govt.nz/image/rest/services/Imagery/ImageCache2023/MapServer'
args=dict(f='json',bbox=','.join(map(str,bounds)),bboxSR=2193,imageSR=2193,size='4000,4000',format='png32',transparent='true',layers='show:8',dpi=96)
mp=fetch('rural_export_native',base+'/export?'+urlencode(args),1000000);q=read(mp);assert 'error' not in q,q
assert q['extent']['spatialReference'].get('latestWkid',q['extent']['spatialReference'].get('wkid'))==2193
assert q['width']==q['height']==4000
ex=q['extent'];assert all(abs(ex[k]-v)<.01 for k,v in zip(('xmin','ymin','xmax','ymax'),bounds)),ex
url=q['href'];assert urlparse(url).hostname=='maps.es.govt.nz' and url.startswith('https://')
p=fetch('rural_image_native',url,35000000);a=np.asarray(Image.open(p).convert('RGBA'));assert a.shape==(4000,4000,4) and np.any(a[:,:,3]==255)
spacing=(bounds[2]-bounds[0])/4000
report['image']=dict(path=p.relative_to(R).as_posix(),sha256=sha(p),shape=list(a.shape),extent=ex,
    transform=[spacing,0,bounds[0],0,-spacing,bounds[3],0,0,1],crs='EPSG:2193',
    opaque_pixels=int((a[:,:,3]==255).sum()),partial_alpha_pixels=int(((a[:,:,3]>0)&(a[:,:,3]<255)).sum()),
    native_product_spacing_m=.25,delivered_spacing_m=spacing,source_layer=8,
    footprint_catalogue=prior['results'][0],dates=prior['footprints']['dates'])
save()
