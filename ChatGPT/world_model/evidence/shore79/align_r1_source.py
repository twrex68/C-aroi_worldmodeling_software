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

from world_model.production_research.channel_network import connected_surface
from world_model.evidence.flow74.regional import areas,accumulate
sys.path.insert(0,str(E/'flow74'))
from world_model.evidence.source76.channel import choose
from itertools import groupby
checked(rec/'lp_mega_rivers_20261127/author_map.png','c8924255a18c2c273e13df8bc7f133f5388fa323c885dde90ce93060de135450')
assert np.all(np.isfinite(base[land])) and np.all(np.isfinite(prior[land]))
n=H*W
ids=np.arange(n)
rim=np.zeros_like(land)
rim[[0,-1]]=True
rim[:,[0,-1]]=True
shore=np.array([c['water'] for c in new['contacts']])-[y0,x0]
pool,mouth=shore@np.array([W,1])
assert lake.flat[pool] and cls.flat[mouth]==0
routes=[]
for pts in lines:
    path=raster(pts)
    assert land[tuple(path.T)].all()
    # Collapse revisits to the same native cell at map scale, preserving order.
    order=list(dict.fromkeys((path@np.array([W,1])).tolist()))
    routes.append(np.array(order))
seq=[int(v) for v,g in groupby(blocks[(routes[2]//W+y0)//96,(routes[2]%W+x0)//96])]
assert seq==new['district_sequence']
allmarks=np.concatenate(routes)
assert len(np.unique(allmarks))==len(allmarks)
marks=np.zeros_like(land)
marks.flat[allmarks]=True
from scipy.spatial import cKDTree

with np.load(checked(RF/'uplift_field_20260927_v2_lp/lp_uplift_field.npz','e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')) as f:
    start=f['z_start'][sl].astype(float)
assert np.isfinite(start[land]).all()

folder=R/'Review/Cearoi reference images/Current Authoritative'
reg=read(rec/'lp_authored_rivers_20261215/registration.json')
srcpng=checked(folder/'Lishan and palantine authored rivers.png',reg['source_sha256'])
M=np.array(reg['map_xy1_to_source_xy'])
def local(y,x):
    return ((M[1,0]*x+M[1,1]*y)/2+M[1,2],(M[0,0]*x+M[0,1]*y)/2+M[0,2])
def world(y,x):
    return (np.array(tr.world_yx(y,x))+.5)*16-.5
def sample(im,func,tag):
    yy,xx=func(*np.mgrid[y0:y1,x0:x1])
    t,l=int(yy.min()),int(xx.min())
    crop=im.crop((l,t,int(xx.max())+2,int(yy.max())+2)).convert('RGB')
    crop.save(out/(tag+'.png'))
    r,g,b=np.asarray(crop).astype(int).transpose(2,0,1)
    wet=(b>180)&(r<120)&(g>145)
    ink=(r<90)&(g>=160)&(g<=170)&(b>=98)&(b<=136)
    stamps=(r>g+10)&(r>b+30)
    wat,nb=nd.label(wet,np.ones((3,3)))
    comp=np.bincount(wat.ravel())
    dist,ix=nd.distance_transform_edt(~wet,return_indices=True)
    d=nd.distance_transform_edt(~ink)
    ds=nd.distance_transform_edt(~stamps)
    Y=np.rint(yy-t).astype(int);X=np.rint(xx-l).astype(int)
    rows=[]
    for path in routes:
        q=Y.flat[path],X.flat[path]
        def pick(arr):
            return np.round(arr[q][[0,-1]],2).tolist()
        rows.append(dict(gap=pick(dist),component=pick(wat[tuple(ix)]),ink=pick(d),stamp=pick(ds),ink_percentiles=np.percentile(d[q],[50,90,99]).tolist(),wet=int(wet[q].sum())))
    save(tag+'.json',dict(components=sorted(enumerate(comp.tolist()),key=lambda a:-a[1])[:6],paths=rows))
    return wet[Y,X],ink[Y,X],wat[Y,X]
wet,ink,cc=sample(Image.open(srcpng),local,'lp')
Image.MAX_IMAGE_PIXELS=16384*7696
layers=read(D/'extract_r1/out/layers.json')
glob,_,wc=sample(Image.open(checked(D/'extract_r1/out/layer0.png',layers[0]['sha'])),world,'world')
np.savez_compressed(out/'source.npz',wet=wet,ink=ink,cc=cc,world=glob)
save('diff.json',dict(old_water_now_land=int((~land&~wet).sum()),dry_now_wet=int((land&wet).sum()),world_xor=int((glob^wet).sum())))
