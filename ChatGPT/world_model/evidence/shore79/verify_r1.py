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

from collections import deque
path=D/'basin_r3/out'
with np.load(path/'marked.npz') as f:lbl,wc,ink=f['lbl'],f['wc'],f['ink']
lakeD=nd.distance_transform_edt(wc!=1)
seaD=nd.distance_transform_edt(wc!=3)
rgb=np.asarray(Image.open(D/'align_r1/out/lp.png')).astype(int)
r,g,b=rgb.transpose(2,0,1)
orange=(r>128)&(g>155)&(g<170)&(b<65)
a,_=nd.label(orange,np.ones((3,3)))
j=np.argmax(np.bincount(a.ravel())[1:])+1
dd=nd.distance_transform_edt(~ink)
cy,cx=np.where(a==j)
k=dd[cy,cx].argmin()
save('canal.json',dict(contact_xy=[int(cx[k]),int(cy[k])],gap=float(dd[cy[k],cx[k]]),count=len(cx),left=int(cx.min())))
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
origin=np.floor(M@[x0/2,y0/2,1])
def probe(pt):
    x,y=np.rint(2*np.linalg.solve(M[:,:2],origin+pt[::-1]-M[:,2])).astype(int)-[x0,y0]
    patch=np.s_[max(0,y-15):y+16,max(0,x-15):x+16]
    return [round(float(np.median(z[patch][land[patch]])),2) for z in [prior,start]]
paths=[]
for contact in read(path/'contacts.json'):
    i=contact['id']
    group=lbl==i
    y,x=np.where(group)
    src=(y[lakeD[y,x].argmin()],x[lakeD[y,x].argmin()])
    dst=(y[seaD[y,x].argmin()],x[seaD[y,x].argmin()])
    links={src:None}
    queue=deque([src])
    while queue:
        p=queue.popleft()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                q=p[0]+dy,p[1]+dx
                if group[q] and q not in links:links[q]=p;queue.append(q)
    outlet=3 in contact['waters']
    if not outlet:dst=p
    route=[]
    while dst is not None:
        route.append(dst);dst=links[dst]
    line=np.array(route)
    row=dict(id=i,outlet=outlet,steps=len(route)-1,lake_gap=float(lakeD[src]),closed_pixels=int((~ink[tuple(line.T)]).sum()))
    if outlet:
        row['sea_gap']=float(seaD[route[0]])
        assert row['sea_gap']<=5
        line=line[::-1]
    else:
        row.update(candidate_xy=line[0,::-1].tolist(),source_m=probe(line[0]),mid_m=probe(line[len(line)//2]),edge=bool((line[0]<4).any()))
    row['source_image_xy']=(line[:,::-1]+origin).astype(int).tolist()
    paths.append(row)
assert len(paths)==5 and sum(p['outlet'] for p in paths)==2
save('paths.json',paths)
results={}
for fn in path.glob('*.npz'):
    if fn.stem=='marked':continue
    with np.load(fn) as f:
        stop=f['stop'].ravel()
        for key in ['q','fill']:
            q=f[key]
            assert np.all((q==ids)==stop)
            assert np.max(abs(q//W-ids//W))<=1 and np.max(abs(q%W-ids%W))<=1
            area,_=accumulate(q,np.ones(n),np.zeros(n,bool))
            assert area[stop].sum()==n
            results[fn.stem+'_'+key]=int(area[stop].sum())
assert len(results)==8
save('verified.json',results)
