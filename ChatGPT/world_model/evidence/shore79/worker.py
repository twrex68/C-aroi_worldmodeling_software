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

# Source components count as continuous receiving lines only when they reach mapped water.
from numba import njit
from scipy import ndimage as nd
def ends(q):
    r=q.copy()
    for _ in range(q.size.bit_length()):
        if np.array_equal(r,r[r]):break
        r=r[r]
    assert (q[r]==r).all()
    return r
@njit
def find(parent,a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
@njit
def connect(q,root,protected,src,dst,order):
    # Kruskal over local catchments. Keep every existing receiver except the
    # uphill link at a pass and the single reverse path down to the old pit.
    parent=np.arange(len(q))
    total=0
    for k in order:
        i=src[k];j=dst[k]
        a=find(parent,root[i]);b=find(parent,root[j])
        if a==b or (protected[a] and protected[b]):continue
        if protected[a]:
            i,j=j,i
            a,b=b,a
        parent[a]=b
        while True:
            nxt=q[i]
            q[i]=j
            if nxt==i:break
            j,i=i,nxt
        total+=1
    return total
with np.load(D/'align_r1/out/source.npz') as f:
    wet=f['wet'];cc=f['cc']
rgb=np.asarray(Image.open(D/'align_r1/out/lp.png')).astype(int)
r,g,b=rgb.transpose(2,0,1)
water=(b>180)&(r<120)&(g>145)
ink=(r<100)&(g>=155)&(g<=170)&(b>=91)&(b<=155)&~water
eight=np.ones((3,3),bool)
lbl,_=nd.label(nd.binary_closing(ink,eight)&~water,eight)
wc,_=nd.label(water,eight)
lake0=wc==1
# Allow up to three pixels of antialiasing at the contact, without bridging components.
near=nd.binary_dilation(water,eight,iterations=3)
ids0,counts=np.unique(lbl[near&ink],return_counts=True)
ids0=ids0[np.bincount(lbl.ravel())[ids0]>=15]
contacts=[]
for i in ids0:
    y,x=np.where((lbl==i)&nd.binary_dilation(lake0,eight,iterations=3))
    if len(y):
        contacts.append(dict(id=int(i),xy=[int(np.median(x)),int(np.median(y))],pixels=int((lbl==i).sum()),waters=np.unique(wc[nd.binary_dilation(lbl==i,eight,iterations=3)&water]).tolist()))
save('contacts.json',contacts)
np.savez_compressed(out/'marked.npz',lbl=lbl,wc=wc,ink=ink)
reg=read(rec/'lp_authored_rivers_20261215/registration.json')
M=np.array(reg['map_xy1_to_source_xy'])
def transform(y,x):
    return ((M[1,0]*x+M[1,1]*y)/2+M[1,2],(M[0,0]*x+M[0,1]*y)/2+M[0,2])
t,l=map(int,transform(y0,x0))
Y,X=transform(*np.mgrid[y0:y1,x0:x1])
cl=lbl[np.rint(Y-t).astype(int),np.rint(X-l).astype(int)]
trace=np.isin(cl,ids0)&~wet
# Interpolate only dry cells lacking old terrain. Preserve author water throughout.
missing=~land&~wet
idx=nd.distance_transform_edt(~land,return_distances=False,return_indices=True)
lat,lon=tr.latlon(np.arange(y0,y1)[:,None],np.arange(x0,x1)[None,:])
weights=areas(tr,metric.RADIUS_KM,np.arange(y0,y1+1)-.5,np.arange(x0,x1+1)-.5)*(~wet).ravel()
edges=[]
for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
    a=np.s_[0:H-dy,max(0,-dx):W-max(dx,0)]
    b=np.s_[dy:H,max(0,dx):W-max(-dx,0)]
    edges.append((a,b,metric.gc_km(lat[a],lon[a],lat[b],lon[b])))
grid=ids.reshape(H,W)
def run(name,parent,useink):
    z=np.where(wet,0.,parent)
    z[missing]=parent[tuple(idx[:,missing])]
    stop=wet|rim|(trace if useink else False)
    free=~stop.ravel()
    raw=choose(z,edges,stop)
    root=ends(raw)
    spill=connected_surface(z,np.ones_like(stop),stop,np.full_like(z,.0005))
    fill=choose(spill,edges,stop)
    pairs=[]
    for a,b,_ in edges:
        i,j=grid[a].ravel(),grid[b].ravel()
        mask=(root[i]!=root[j])&(free[root[i]]|free[root[j]])
        pairs.append((i[mask],j[mask]))
    i,j=[np.concatenate(x) for x in zip(*pairs)]
    order=np.argsort(np.maximum(z.flat[i],z.flat[j]),kind='stable')
    basin=raw.copy()
    joins=connect(basin,root,stop.ravel(),i,j,order)
    assert joins==int(((raw==ids)&free).sum())
    rows=dict(joins=joins,added_ground=int(missing.sum()),filled=int(((spill-z)>.001).sum()),max_raise=float((spill-z).max()))
    category=np.where(cc==1,1,np.where(wet,2,np.where(rim,3,4+cl))).ravel()
    def audit(q,key):
        r=ends(q)
        assert stop.ravel()[r].all() and (q[~free]==ids[~free]).all()
        area,flag=accumulate(q,weights,(nd.maximum_filter(rim,3)&~wet).ravel())
        assert np.isclose(area[~free].sum(),weights.sum())
        diff=z.flat[q]-z.ravel()
        kind=category[r]
        rows[key]=dict(changed=int((q!=raw).sum()),uphill=int((diff>0).sum()),max_step=float(diff.max()),lake=int((kind[free]==1).sum()),other_water=int((kind[free]==2).sum()),rim=int((kind[free]==3).sum()),river=int((kind[free]>=4).sum()),edge_touched=int(flag[~free].sum()),branch={str(c['id']):int((kind[free]==4+c['id']).sum()) for c in contacts})
        # Restrict uphill tests to raw land, avoiding proxy water and missing heights.
        supported=free&~missing.ravel()&~missing.flat[q]&~wet.flat[q]
        up=diff[supported&(diff>0)]
        rows[key].update(supported_up=len(up),p95_rise=float(np.percentile(up,95)),above100=int((up>100).sum()))
        return kind
    a=audit(fill,'blanket');b=audit(basin,'basin')
    alt=raw.copy()
    reverse=np.argsort(-np.maximum(z.flat[i],z.flat[j]),kind='stable')[::-1].copy()
    assert connect(alt,root,stop.ravel(),i,j,reverse)==joins
    ar=ends(alt);br=ends(basin);fr=ends(fill)
    assert stop.ravel()[ar].all()
    inside=free&~rim.flat[ar]&~rim.flat[br]&~rim.flat[fr]
    rows['compare']=dict(inside=int(inside.sum()),reverse_exact=int((inside&(ar!=br)).sum()),reverse_class=int((inside&(category[ar]!=b)).sum()),fill_exact=int((inside&(fr!=br)).sum()),fill_class=int((inside&(a!=b)).sum()))
    # Verify the two saved networks independently of the pointer doubling labels.
    rows['different_class']=int((a[free]!=b[free]).sum())
    rows['eligible']=int(free.sum())
    save(name+'.json',rows)

r,g,b=rgb.transpose(2,0,1)
orange=(r>114)&(g>=150)&(g<=171)&(b<81)&(r+b<213)
a,nlab=nd.label(nd.binary_closing(np.pad(orange,2),eight)[2:-2,2:-2],eight)
j=np.argmax(np.bincount(a.ravel())[1:])+1
dd,ii=nd.distance_transform_edt(~ink,return_indices=True)
cy,cx=np.where(a==j)
k=dd[cy,cx].argmin()
p=cy[k],cx[k]
save('orange.json',dict(contact_xy=[int(cx[k]+l),int(cy[k]+t)],river_xy=(ii[:,p[0],p[1]][::-1]+[l,t]).tolist(),gap=float(dd[p]),pixels=len(cx),left=int(cx.min())))
for name,parent in [('regional',start),('prior',prior)]:run(name,parent,True)
