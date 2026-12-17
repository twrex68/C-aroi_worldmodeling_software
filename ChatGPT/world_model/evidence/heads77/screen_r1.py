from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[3400,3600,5824,5312],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib
from scipy import ndimage as nd
from PIL import Image
E=D.parent;T=E/'tracks15'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p


from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric
box=[3400,3600,5824,5312]
y0,x0,y1,x1=box
sl=np.s_[y0:y1,x0:x1]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
prior=np.load(source('parent'),mmap_mode='r')[sl].astype(float)
base=np.load(checked(RF/'cont_elev_lp_rf1.npy','dd36da3654dddf225ad07e858a7a21edb8ab5e9f200db6581389cb329f1ee1cc'),mmap_mode='r')[sl].astype(float)
with np.load(source('partition')) as f:
    cls=f['cls'][sl]; lake=(cls==2)&(f['lake_id'][sl]==4)
with np.load(source('blocks')) as f:blocks=f['instance']
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=D.parents[1]/'obligations/records'
new=read(rec/'lp_r06_20261215/OUTLET.json')
checked(rec/'lp_authored_rivers_20261215/author_map.png',read(rec/'lp_authored_rivers_20261215/registration.json')['source_sha256'])
network=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
lines=[np.asarray(e['native_yx'])-[y0,x0] for e in network['edges'] if e['id'] in ('ink-06-e01','ink-07-e01') and e['flow']['upstream_node']==e['from_node']]
assert len(lines)==2 and new['retired']=='ink-10-e01'
lines.append(np.asarray(new['native_yx'])-[y0,x0])
land=cls>=4
H,W=land.shape
def raster(line):
    p=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(a-b)*4)) for a,b in zip(line,line[1:])])
    r=np.rint(p).astype(int)
    return r[np.r_[True,np.any(np.diff(r,axis=0),axis=1)]]

from itertools import groupby
audit=[]
for line in lines:
    p=raster(line)
    y,x=p.T
    audit.append(dict(shape=p.shape,start=p[0].tolist(),end=p[-1].tolist(),classes=np.unique(cls[y,x],return_counts=True)[0].tolist(),dry=int(land[y,x].sum()),lake=int(lake[y,x].sum()),sea=int((cls[y,x]==0).sum()),districts=[int(v) for v,g in groupby(blocks[(y+y0)//96,(x+x0)//96])],z=[prior[y[0],x[0]],prior[y[-1],x[-1]]],lake_distance=[float(nd.distance_transform_edt(~lake)[tuple(j)]) for j in p[[0,-1]]]))
save('audit.json',dict(lines=audit,levels=np.percentile(prior[lake],[0,50,100]).tolist(),classes=np.unique(cls).tolist(),finite=int(np.isfinite(base[land]).sum()),dry=int(land.sum()),shoreline=np.argwhere(lake).min(axis=0).tolist()))
