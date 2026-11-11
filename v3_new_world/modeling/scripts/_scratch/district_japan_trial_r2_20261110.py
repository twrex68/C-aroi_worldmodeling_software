"""Compare GSJ 512px numeric WebP with the four underlying GSI PNG tiles."""
from pathlib import Path
import math,json,hashlib,io,traceback
import numpy as np
from PIL import Image
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_japan_trial_r2_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
lat,lon=35.2,140.1;z=14;n=2**z;x=int((lon+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
records=[]
def get(name,url):
    with verified_windows_response(url,4*2**20,OUT/name) as response:raw=response.read(4*2**20)
    im=Image.open(io.BytesIO(raw));a=np.array(im.convert('RGBA')).astype('int32')
    q=a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2];valid=(a[:,:,3]==255)&(q!=2**23);q[q>=2**23]-=2**24;v=q*0.01
    records.append(dict(name=name,url=url,sha256=hashlib.sha256(raw).hexdigest(),valid_cells=int(valid.sum())))
    return v,valid
try:
    v,m=get('gsj',f'https://gbank.gsj.jp/seamless/elev2/gsidem5a/{z}/{x}/{y}.webp');assert v.shape==(512,512)
    ref=np.zeros((512,512));mask=np.zeros((512,512),dtype=bool)
    for iy in range(2):
        for ix in range(2):
            a,b=get(f'gsi_{iy}_{ix}',f'https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/{z+1}/{2*x+ix}/{2*y+iy}.png')
            ref[iy*256:(iy+1)*256,ix*256:(ix+1)*256]=a;mask[iy*256:(iy+1)*256,ix*256:(ix+1)*256]=b
    both=m&mask;assert both.sum()>10000
    delta=np.abs(v[both]-ref[both]);report=dict(status='READ_BACK_COMPARISON',common_cells=int(both.sum()),max_error_m=float(delta.max()),median_error_m=float(np.median(delta)),p99_error_m=float(np.percentile(delta,99)),mask_equal=bool(np.array_equal(m,mask)),records=records,layouts=0,terrain_attempts=0,qualified=False,bank_sample=False)
    (OUT/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
except Exception:
    (WORK/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
