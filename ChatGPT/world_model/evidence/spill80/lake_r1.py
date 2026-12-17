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

auth=read(rec/'lp_geography_20261216/scope.json')
checked(R/auth['source'],auth['sha256'])
assert len(auth['outlets'])==2
prev=E/'shore79'
hashes={v['file'].replace(chr(92),'/'):v['sha256'].lower() for v in csv.DictReader((prev/'identities.csv').open(encoding='utf-8-sig'))}
def prior_file(k):return checked(prev/k,hashes[k])
land=cls>=4
H,W=land.shape
from world_model.production_research.channel_network import connected_surface
from world_model.evidence.flow74.regional import areas,accumulate
sys.path.insert(0,str(E/'flow74'))
from world_model.evidence.source76.channel import choose
from itertools import groupby

n=H*W
ids=np.arange(n)
rim=np.zeros_like(land)
rim[[0,-1]]=True
rim[:,[0,-1]]=True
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

with np.load(prior_file('basin_r3/out/regional.npz')) as f:
    stop=f['stop']
    wet=f['wet']
with np.load(prior_file('align_r1/out/source.npz')) as f:cc=f['cc']
trace=stop&~rim&~wet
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

from scipy.optimize import isotonic_regression
from scipy.spatial import cKDTree
reg=read(rec/'lp_authored_rivers_20261215/registration.json')
M=np.array(reg['map_xy1_to_source_xy'])
origin=np.floor(M@[x0/2,y0/2,1])
with np.load(prior_file('basin_r3/out/marked.npz')) as f:wc=f['wc']
def shore(body):
    return cKDTree(np.argwhere(wc==body)[:,::-1]+origin)
lakeside,sea=shore(1),shore(3)
paths=read(prev/'verify_r1/out/paths.json')
assert sum(p['outlet'] for p in paths)==2
def samples(p):
    xy=np.array(p['source_image_xy'])
    i=0 if p['outlet'] else -1
    gap,j=lakeside.query(xy[i])
    assert gap<=4
    if p['outlet']:
        gap,k=sea.query(xy[-1])
        assert gap<=4
        xy=np.vstack([lakeside.data[j],xy,sea.data[k]])
    else:xy=np.vstack([xy,lakeside.data[j]])
    x,y=2*np.linalg.solve(M[:,:2],(xy-M[:,2]).T)
    lat,lon=tr.latlon(y,x)
    d=np.r_[0,np.cumsum(metric.gc_km(lat[1:],lon[1:],lat[:-1],lon[:-1]))]
    assert np.all(np.diff(d)>0)
    coord=np.array([y-y0,x-x0])
    assert (coord>=0).all() and (coord[0]<H-1).all() and (coord[1]<W-1).all()
    return xy,d,coord
def fit(h,d,outlet,stage):
    # Fit the closest monotone profile after factoring out a small positive grade.
    fall=.001*d
    interior=slice(1,-1) if outlet else slice(None,-1)
    u=h[interior]+fall[interior]
    low=fall[-1] if outlet else stage+fall[-1]
    high=stage if outlet else np.inf
    assert high>low
    p=isotonic_regression(u,increasing=False).x.clip(low,high)
    z=h.copy()
    z[interior]=p-fall[interior]
    if outlet:z[0]=stage
    z[-1]=0 if outlet else stage
    assert np.all(-np.diff(z)>=.001*np.diff(d)-1e-8)
    # Exact L-infinity lower bound from all ordered pairs and the fixed endpoints.
    need=max(float((u-np.minimum.accumulate(u)).max()/2),float(low-u.min()),float(u.max()-high))
    bound=np.minimum.accumulate(np.minimum(u+need,high))
    assert (bound>=np.maximum(u-need,low)-1e-7).all()
    diff=z[interior]-h[interior]
    return z,dict(min_max_m=round(need,3),rise_steps=int((np.diff(h[interior])>0).sum()),rmse_m=round(float(np.sqrt(np.mean(diff**2))),3),cut_m=round(float(-diff.min()),3),raise_m=round(float(diff.max()),3))
profiles={};rows={}
stage0=float(np.median(prior[lake&(cc==1)]))
assert stage0>10
for name,parent in [('prior',prior),('regional',start)]:
    field=parent.copy()
    field[missing]=field[tuple(idx[:,missing])]
    for p in paths:
        key=name+'_'+str(p['id'])
        xy,d,coord=samples(p)
        h=nd.map_coordinates(field,coord,order=1)
        assert np.isfinite(h).all()
        row=dict(length_km=float(d[-1]),imputed=int(nd.map_coordinates(missing.astype(int),coord,order=0).sum()),outlet=p['outlet'])
        for factor in [.75,1.,1.25]:
            z,row[str(factor)]=fit(h,d,p['outlet'],stage0*factor)
            if factor==1:
                profiles[key]=np.column_stack((xy,d,h,z))
        rows[key]=row
save('lake.json',dict(stage=stage0,paths=rows))
np.savez_compressed(out/'profiles.npz',**profiles)
