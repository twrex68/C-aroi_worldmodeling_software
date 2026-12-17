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

flow=read(D/'flow_r1/out/results.json')
assert flow['max_balance']<1e-7 and flow['thresholds']['0']==0
scale=(np.mean(dy[crop[0]]),np.mean(dx[crop[0]]))
dry=~basin
depth=nd.distance_transform_edt(basin,sampling=scale)
dist=nd.distance_transform_edt(dry,sampling=scale)
edge=dry&nd.binary_dilation(basin,hood)
terrain=noise(shape,85,[(24,1),(9,.55),(3,.25),(1,.1)])
rugged=noise(shape,484,[(13,1),(4,.5),(1,.25)])
# Separate outer uplift and inner floor, leaving the actual irregular outline fixed.
width=65+20*np.tanh(terrain*.8)+15*np.tanh(rugged)
plain=324+np.clip(terrain*21+10*rugged,-75,90)
rim=plain+300*(1-smooth(dist/width))+np.clip(28*rugged,-52,70)
rim[edge]=np.maximum(575,rim[edge])
ground=np.where(basin,-244+17*np.tanh(terrain+0.3*rugged)-8*smooth(depth/200),rim)
fixed=np.zeros(shape,bool)
levels=np.zeros(shape)
bridges={}
for k,p in paths.items():
    pp=p-box
    valid=((pp>=0)&(pp<shape)).all(axis=1)
    ids=tuple(pp[valid].T)
    val=values(k)[valid]
    assert np.allclose(levels[ids][fixed[ids]],val[fixed[ids]])
    fixed[ids]=True;levels[ids]=val
for k in sites:
    a=paths[k][-1]-box;b=paths[k+'Floor'][0]-box
    pts=np.rint(np.linspace(a,b,max(abs(a-b))+1)).astype(int)
    bridges[k]=(pts+box).tolist()
    for i,p in enumerate(pts[1:-1],1):
        assert not fixed[tuple(p)]
        fixed[tuple(p)]=True
        levels[tuple(p)]=np.linspace(values(k)[-1],-230,len(pts))[i]
# Add relief around the long mountain-fed approaches. Grade valley sides
# into the shared guide before pinning the longitudinal witnesses.
for inside in [False,True]:
    support=fixed&(basin==inside)
    d,ix=nd.distance_transform_edt(~support,sampling=scale,return_indices=True)
    bed=levels[tuple(ix)]
    blend=nd.gaussian_filter(np.maximum(0,bed-450),4)
    if not inside:
        ground[dry]+=((blend+smooth(blend/400)*(300+180*terrain+105*rugged))*np.exp(-(d/95)**2)*smooth(dist/70))[dry]
    # Laterally variable profile width and a near-bed slope break.
    spread=(17 if inside else 24)*(1+.32*np.tanh(terrain))
    shoulder=bed+(4 if inside else 18)*np.sqrt(d)+(1 if inside else 6)*d*(1+.3*np.tanh(rugged))
    w=smooth(d/spread)
    new=(1-w)*np.minimum(ground,shoulder)+w*ground
    region=(basin==inside)
    ground[region]=new[region]
# Prevent the terminal point floors from propagating across the flat interior.
ground[basin&~fixed]=np.clip(ground[basin&~fixed],-280,-220)
# Reserve a positive bank on both sides of the explicit split.
for inside in (False,True):
    q=nd.maximum_filter(np.where(fixed&(basin==inside),levels,-1e5),size=3)
    ids=(basin==inside)&~fixed
    ground[ids]=np.maximum(ground[ids],q[ids]+(1 if inside else 18))
ground[fixed]=levels[fixed]
assert np.isfinite(ground).all()
save('joins.json',bridges)
np.savez_compressed(out/'rim.npz',elevation=ground,mask=basin,control=fixed,origin_yx=box)
save('stats.json',dict(scale=scale,minimum=float(ground.min()),maximum=float(ground.max()),low_edge=int((edge&(ground<500)).sum()),controls=int(fixed.sum())))
