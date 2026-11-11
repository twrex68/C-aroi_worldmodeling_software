"""Verify GSJ numeric tile encoding against its independent Terrarium encoding."""
from pathlib import Path
import math,json,hashlib,io
import numpy as np
from PIL import Image
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_japan_trial_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
lat,lon=35.25,134.75;z=12;n=2**z;x=int((lon+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
arrays=[];records=[]
for name,prefix in [('numeric',''),('terrarium','terrarium/')]:
    url=f'https://gbank.gsj.jp/seamless/elev2/{prefix}hyogodem/{z}/{x}/{y}.webp'
    with verified_windows_response(url,4*2**20,OUT/name) as response:raw=response.read(4*2**20)
    im=Image.open(io.BytesIO(raw));a=np.array(im.convert('RGBA')).astype('int32');assert a.shape==(512,512,4)
    if name=='numeric':
        q=a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2];q[q>=2**23]-=2**24;v=q*0.01
    else:v=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
    valid=a[:,:,3]==255;assert np.any(valid);arrays.append((v,valid));records.append(dict(encoding=name,url=url,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),valid_cells=int(valid.sum()),minimum=float(v[valid].min()),maximum=float(v[valid].max())))
v0,m0=arrays[0];v1,m1=arrays[1];assert np.array_equal(m0,m1);error=float(np.max(np.abs(v0[m0]-v1[m0])));assert error<=1/256+1e-6,error
(OUT/'REPORT.json').write_text(json.dumps(dict(status='DUAL_ENCODING_AGREEMENT',tile_xyz=[x,y,z],records=records,max_error_m=error,qualified=False,bank_sample=False,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
