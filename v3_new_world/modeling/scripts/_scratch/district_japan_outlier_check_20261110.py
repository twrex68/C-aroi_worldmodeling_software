"""Inspect, without repairing, the tile rejected by the numerical range guard."""
from pathlib import Path
import json,io,hashlib
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_japan_outlier_check_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
j=json.loads((B/'district_japan_samples_20261110/out/awaji_island.READBACK.json').read_text());r=j['tiles'][-1];raw=(B/'district_japan_samples_20261110/out'/r['key']/'response.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256']
image=Image.open(io.BytesIO(raw));a=np.asarray(image.convert('RGBA')).astype('int32');q=a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2];valid=(a[:,:,3]==255)&(q!=2**23);q[q>=2**23]-=2**24;z=q*.01;bad=valid&((z<-1000)|(z>5000));vals,cnts=np.unique(q[bad],return_counts=True)
(OUT/'REPORT.json').write_text(json.dumps(dict(tile=r,bad_cells=int(bad.sum()),total=512*512,range_m=[float(z[valid].min()),float(z[valid].max())],invalid_values_counts_cm=list(zip(vals.tolist(),cnts.tolist()))[:100],examples_rowcol=np.argwhere(bad)[:20].tolist(),mode=image.mode,info=image.info,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
