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
declared.require_inside('lp',[0,0,7572,8192],root=R)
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



rec=W/'obligations/records'
auth=read(rec/'lp_geography_20261216/scope.json')

from scipy.spatial import cKDTree
import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from numba import njit
from heapq import heappop,heappush
hood=np.ones((3,3),bool)
Y0,X0=760,1200
sl=np.s_[Y0:4050,X0:4710]
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
tr=NativeTransform.from_json(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json')
B=E/'net82'
folder=B/'survey_r1/out'
with np.load(folder/'source.npz') as f:lbl=f['lbl'][sl].copy();wc=f['wc'][sl].copy();ink=f['ink'][sl].copy()
H,W=wc.shape
n=H*W
def native(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return np.rint(y).astype(int),np.rint(x).astype(int)
def sample(a):
    result=np.empty((H,W),a.dtype)
    for t in range(0,H,128):
        y,x=native(np.arange(t,min(t+128,H))[:,None],np.arange(W)[None,:])
        assert y.min()>=0 and x.min()>=0 and y.max()<a.shape[0] and x.max()<a.shape[1]
        result[t:t+128]=a[y,x].reshape(-1,W)
    return result

with np.load(B/'prep_r1/out/input.npz') as f:
    z=f['v13'].astype(float);cls=f['cls'];rift=f['rim']
with np.load(B/'graph_r2/out/graph.npz') as f:
    group=f['group'];body=f['body'];signed=f['signed']
info=read(B/'graph_r2/out/network.json')
level={int(k):v for k,v in info['levels'].items()}
# Local physical sampling on the registered map.
def latlon(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return tr.latlon(y,x)
row=np.arange(H)
lat,lon=latlon(row,W//2)
dy=metric.gc_km(lat,lon,*latlon(row+1,W//2))
dx=metric.gc_km(lat,lon,*latlon(row,W//2+1))
pitch=np.mean([dy,dx])
wet=body>0
frame=np.zeros_like(wet);frame[[0,-1]]=True;frame[:,[0,-1]]=True


rgb=np.asarray(Image.open(checked(R/auth['source'],auth['sha256'])).convert('RGB'))[sl]
def project(yx):
    return np.rint((M@np.array([yx[1]/2,yx[0]/2,1]))[::-1]-[Y0,X0]).astype(int)

A=E/'water83'
origin=np.array([Y0,X0])
contacts=read(A/'verify_r1/out/contacts.json')
h16=np.load(RF/'heights_v16_20260923_v12/lp_elev_v16.npy',mmap_mode='r')
prev=np.load(B/'land_r3/out/terrain.npy',mmap_mode='r')
ref=np.load(A/'outline_r1/out/reference.npz')
floor=np.zeros_like(wet)
y,x=ref['origin_yx']-origin
m=ref['floor']
floor[y:y+m.shape[0],x:x+m.shape[1]]=m
assert floor.sum()==97892
def chain(p):
    a,b=latlon(*np.array(p).T)
    return np.r_[0.,np.cumsum(metric.gc_km(a[1:],b[1:],a[:-1],b[:-1]))]
def sample16(p):
    y,x=native(*np.array(p).T)
    return h16[y,x].astype(float)

F=E/'falls84'
paths={k:np.array(p) for k,p in read(F/'trace_r1/out/paths.json').items()}
prof={k:np.array(p) for k,p in read(F/'grades_r1/out/profiles.json').items()}
sites=['West','Northeast','East']
g=read(F/'grades_r1/out/grades.json')
box=np.array([1410,3300])
shape=(750,860)
lo=box-origin
crop=np.s_[lo[0]:lo[0]+shape[0],lo[1]:lo[1]+shape[1]]
basin=floor[crop]
assert basin.sum()==97892
def values(k):
    return np.interp(chain(paths[k]-origin),*prof[k].T)
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
def noise(shape,seed,scales):
    rng=np.random.default_rng(seed)
    field=0.
    for sigma,w in scales:
        b=nd.gaussian_filter(rng.normal(size=shape),sigma)
        field=field+w*b/b.std()
    return field

with np.load(D/'rim_r1/out/rim.npz') as f:z0=f['elevation'];fixed=f['control']
edge=(~basin)&nd.binary_dilation(basin,hood)
gates=edge&fixed
seed=fixed.copy()
seed[[0,-1]]=True;seed[:,[0,-1]]=True
# Maintain a continuous outer divide around the floor except for the
# approved notches. Separate ordinary hillslope runoff from channel flow.
low=z0.copy()
low[edge&~fixed]=np.maximum(550.,low[edge&~fixed])
@njit
def condition(z,seed,basin):
    h,w=z.shape
    a=z.copy()
    seen=seed.copy()
    q=[(0.,np.int64(0))]
    heappop(q)
    for i in np.flatnonzero(seed):heappush(q,(a.flat[i],i))
    while q:
        v,i=heappop(q)
        y,x=divmod(i,w)
        for u in range(max(0,y-1),min(h,y+2)):
            for t in range(max(0,x-1),min(w,x+2)):
                j=u*w+t
                if seen.flat[j] or basin.flat[j]!=basin.flat[i]:continue
                seen.flat[j]=True
                a.flat[j]=max(a.flat[j],v+.01)
                heappush(q,(a.flat[j],j))
    return a
# For comparison, split height corrections between lows and their
# downstream obstructions. A strictly descending parent can carry the
# lower half of the correction through an editable sill.
@njit
def balance(z,upper,seed,basin):
    h,w=z.shape
    v=upper.copy()
    floor=z.copy()
    order=np.argsort(upper.ravel())
    parent=np.full(z.size,-1,np.int64)
    for i in order:
        if seed.flat[i]:continue
        y,x=divmod(i,w);a=1e10
        for u in range(y-1,y+2):
            for t in range(x-1,x+2):
                j=u*w+t
                if basin.flat[i]!=basin.flat[j] or upper.flat[j]>=upper.flat[i]:continue
                if floor.flat[j]<a:parent[i]=j;a=floor.flat[j]
        floor.flat[i]=max(a+.005,z.flat[i]-max(3.,.08*abs(z.flat[i])))
        v.flat[i]=max(floor.flat[i],.5*(z.flat[i]+upper.flat[i]))
    for i in order[::-1]:
        j=parent[i]
        if j>=0 and not seed.flat[j]:v.flat[j]=min(v.flat[j],v.flat[i]-.003)
    return v
upper=condition(low,seed,basin)
z=balance(low,upper,seed,basin)
z[edge&~fixed]=np.maximum(550.,z[edge&~fixed])
z=condition(z,seed,basin)
assert np.array_equal(z[fixed],z0[fixed])
def pits(a):
    r=np.ones_like(seed)
    for y in [-1,0,1]:
        for x in [-1,0,1]:
            b=np.roll(basin,(y,x),(0,1))
            r&=(b!=basin)|(a<=np.roll(a,(y,x),(0,1)))
    return int((r&~seed).sum())
info=dict(cut=float((low-z).max()),raised10=int((z-low>10).sum()),old10=int((upper-low>10).sum()),gates=(np.argwhere(gates)+box).tolist(),before=pits(z0),after=pits(z),max_fill=float((z-low).max()),raised=int((z>low).sum()),max_barrier_adjust=float((low-z0).max()),lowest_other=float(z[edge&~fixed].min()),floor_max=float(z[basin&~fixed].max()),paths={})
for k,p in paths.items():
    idx=p-box
    valid=((idx>=0)&(idx<shape)).all(1)
    v=z[tuple(idx[valid].T)]
    info['paths'][k]=dict(n=len(v),bad=int((np.diff(v)>=0).sum()),error=float(abs(v-values(k)[valid]).max()))
save('audit.json',info)
np.savez_compressed(out/'terrain.npz',elevation=z,mask=basin,control=fixed,origin_yx=box)
assert info['after']==0 and not any(a['bad'] or a['error']>1.e-8 for a in info['paths'].values())
