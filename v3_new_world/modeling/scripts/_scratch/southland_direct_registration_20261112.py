"""Exact pixel-centre image sampling after bounded warp differences were found.
REUSE CHECK: same retained dated native image and unchanged source frame. Direct
coordinate transforms replace only the image lookup, never elevation values.
"""
from pathlib import Path
import argparse,json,hashlib,sys,traceback
import numpy as np
from PIL import Image
from rasterio.warp import transform
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
source=read(B/'lc12/out/REPORT.json')['sources'][0];im=read(B/'ri12r2/out/REPORT.json')['image']
assert sha(R/im['path'])==im['sha256'];raw=np.asarray(Image.open(R/im['path']).convert('RGBA'))
step,_,west,_,_,north=im['transform'][:6];photo=np.zeros((2000,2000,3),np.uint8);coverage=np.zeros((2000,2000),bool)
for y0 in range(0,2000,100):
    yy,xx=np.mgrid[y0:y0+100,0:2000]
    x,y=transform(source['crs_wkt'],'EPSG:2193',(-25000+(xx.ravel()+.5)*25),(25000-(yy.ravel()+.5)*25))
    ci=np.floor((np.asarray(x)-west)/step).astype(int);ri=np.floor((north-np.asarray(y))/step).astype(int)
    assert np.all((ci>=0)&(ci<4000)&(ri>=0)&(ri<4000))
    photo[y0:y0+100]=raw[ri,ci,:3].reshape(100,2000,3);coverage[y0:y0+100]=(raw[ri,ci,3]==255).reshape(100,2000)
p=O/'southland_direct_25m.npz';np.savez_compressed(p,photo=photo,image_coverage=coverage)
with np.load(p) as f:saved=f['photo'];sc=f['image_coverage'];assert np.array_equal(saved,photo) and np.array_equal(sc,coverage)
# Independent transformer API and row-batch arrangement, original source read.
tr=Transformer.from_crs(source['crs_wkt'],2193,always_xy=True);checked=0
for x0 in range(0,2000,100):
    yy,xx=np.mgrid[0:2000,x0:x0+100];x,y=tr.transform(-25000+(xx+.5)*25,25000-(yy+.5)*25)
    ci=np.floor((x-west)/step).astype(int);ri=np.floor((north-y)/step).astype(int)
    assert np.array_equal(saved[:,x0:x0+100],raw[ri,ci,:3]) and np.array_equal(sc[:,x0:x0+100],raw[ri,ci,3]==255)
    checked+=ci.size
result=dict(passed=True,package=dict(path=p.relative_to(R).as_posix(),sha256=sha(p)),native_image=im,
    source_package=dict(path=source['path'],sha256=source['sha256']),crs_wkt=source['crs_wkt'],transform=source['transform'],
    direct_source_pixels_verified=checked,registered_opaque_km2=int(sc.sum())/1600,
    supersedes_registered_image_only='rr12/out/nz_southland_modern.npz',old_warp_neighbour_differences=140951,
    elevation_changed=False,layouts=0,new_admission_km2=0)
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print('verified',checked)
