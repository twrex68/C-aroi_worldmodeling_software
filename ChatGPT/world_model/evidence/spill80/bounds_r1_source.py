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

reg=read(rec/'lp_authored_rivers_20261215/registration.json')
M=np.array(reg['map_xy1_to_source_xy'])
stage=read(D/'lake_r1/out/lake.json')['stage']
def corridor(z,xy):
    x,y=2*np.linalg.solve(M[:,:2],(xy-M[:,2]).T)
    la,lo=tr.latlon(y,x)
    ns=metric.gc_km(la,lo,*tr.latlon(y+1,x))
    # Include every bilinear support corner. Expand east-west at the higher latitude.
    east=metric.gc_km(la,lo,*tr.latlon(y,x+1))
    west=metric.gc_km(*tr.latlon(y-12,x),*tr.latlon(y-12,x+1))
    rx=20/np.minimum(east,west)+1
    ry=10/ns+1
    assert np.max(ry)<12
    lower=[];upper=[];missing_count=[]
    for a,b,h,w in zip(y-y0,x-x0,ry,rx):
        patch=np.s_[int(np.floor(a-h)):int(np.ceil(a+h))+1,int(np.floor(b-w)):int(np.ceil(b+w))+1]
        assert a-h>=0 and a+h<H-1 and b-w>=0 and b+w<W-1
        lower.append(z[patch].min())
        upper.append(z[patch].max())
        missing_count.append(int((missing[patch]|wet[patch]).sum()))
    # Note any unsupported cells rather than inferring a hard elevation there.
    low=np.where(np.array(missing_count)>0,-np.inf,lower)
    high=np.where(np.array(missing_count)>0,np.inf,upper)
    k=np.argmax(low)
    violation=(low-np.minimum.accumulate(high))/2
    j=int(np.argmax(violation))
    return dict(xy=xy[k].tolist(),lower=float(low[k]),above_stage=float(low[k]-stage),pair_bound=max(0.,float(violation[j])),pair_xy=xy[j].tolist(),above=int((low>stage).sum()),unknown=int(np.count_nonzero(missing_count)),samples=len(low),native_yx=[round(y[k]),round(x[k])],cls=int(cls[round(y[k])-y0,round(x[k])-x0]))
rows={}
with np.load(D/'lake_r1/out/profiles.npz') as f:
    for key in f.files:
        xy=f[key][:,:2];z=f[key][:,-1]
        outlet=key.endswith(('24','25'))
        assert (np.diff(z)<0).all() and (z[0]==stage and z[-1]==0 if outlet else z[-1]==stage)
        if outlet:
            rows[key]=corridor(start if key.startswith('regional') else prior,xy)
save('corridor.json',rows)
# Unify equal-height flats and count only those without any lower neighboring cell.
@njit
def unionflat(parent,i,j):
    for k in range(len(i)):
        a=find(parent,i[k]);b=find(parent,j[k])
        if a!=b:parent[max(a,b)]=min(a,b)
def flat(z):
    z=np.where(wet,0.,z)
    z[missing]=z[tuple(idx[:,missing])]
    base=choose(z,edges,stop)
    parent=ids.copy()
    for a,b,_ in edges:
        equal=z[a]==z[b]
        unionflat(parent,grid[a][equal],grid[b][equal])
    r=ends(parent)
    escape=stop.ravel()|(base!=ids)
    open_=np.bincount(r[escape],minlength=n)>0
    closed=~open_[r]
    counts=np.bincount(r[closed])
    return dict(terminals=int((~escape).sum()),escape_flat=int((~escape&~closed).sum()),closed_groups=int((counts>0).sum()),single=int((counts==1).sum()),largest=int(counts.max()))
history={}
for name,z in [('v13',np.load(RF/'heights_v13_20260920_v3/lp_elev_v13.npy',mmap_mode='r')[sl].astype(float)),('v14',np.load(RF/'heights_v14_20260920_v1/lp_elev_v14.npy',mmap_mode='r')[sl].astype(float)),('regional',start),('prior',prior)]:
    history[name]=flat(z)
    save('groups.json',history)
