"""Diagnose the failed native merge comparison without publishing a replacement grid."""
import argparse,json,traceback,sys
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import rasterio
from rasterio.merge import merge
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
r=read(D/'masks_r1/out/REPORT.json');b=read(R/'ChatGPT/world_model/evidence/dv13/catalogue_r1/out/REPORT.json')['query_bbox_lonlat'];s=1/3600;b=[b[0]-s*3,b[1]-s*3,b[2]+s*3,b[3]+s*3]
with ExitStack() as stack:
 src=[stack.enter_context(rasterio.open(R/h['path'])) for h in r['native_headers']];out={};data={}
 for method in ('first','last','min','max'):
  v,tr=merge(src,bounds=b,method=method,nodata=-999999,dtype='float32');data[method]=v[0];out[method]=dict(min=float(v.min()),max=float(v.max()),zero=int((v==0).sum()),nodata=int((v==-999999).sum()))
 delta=abs(data['max']-data['min']);rr,cc=np.unravel_index(delta.argmax(),delta.shape);x,y=tr*(float(cc)+.5,float(rr)+.5)
 out['location']=dict(row=int(rr),col=int(cc),lon=x,lat=y,values={k:float(v[rr,cc]) for k,v in data.items()},samples=[dict(path=h['path'],bounds=list(ds.bounds),pixel=next(ds.sample([(x,y)])).tolist(),nodata=ds.nodata) for h,ds in zip(r['native_headers'],src)])
 out['different_first_last']=int((data['first']!=data['last']).sum());out['max_first_last']=float(abs(data['first']-data['last']).max())
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
