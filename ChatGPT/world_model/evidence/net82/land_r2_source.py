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
folder=D/'survey_r1/out'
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

with np.load(D/'prep_r1/out/input.npz') as f:
    z=f['v13'].astype(float);cls=f['cls'];rift=f['rim']
with np.load(D/'graph_r2/out/graph.npz') as f:
    group=f['group'];body=f['body'];signed=f['signed']
info=read(D/'graph_r2/out/network.json')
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
# Use the inherited ground as an experimental guide away from the controls.
land=(cls>=4)&~wet
idx=nd.distance_transform_edt(~land,return_distances=False,return_indices=True)
guide=nd.gaussian_filter(np.maximum(1.,z[tuple(idx)]),1.6)
del idx
levels=np.zeros_like(z)
for k,v in level.items():levels[body==k]=v

with np.load(D/'controls_r1/out/controls.npz') as f:
    levels=f['levels'];net=f['net']
fixed=wet|net|frame
levels[frame&~wet]=guide[frame&~wet]
shore=wet&~nd.binary_erosion(wet,hood)
anchors=net|shore
# Interpolate broad adjustments before assigning physically connected hillslopes.
goal=np.log(guide)
for km in (120.,60.,30.,15.):
    sigma=km/pitch
    w=nd.gaussian_filter(anchors.astype(float),sigma)
    corr=np.where(anchors,np.log(np.maximum(1.,levels)),0.)
    goal+=(nd.gaussian_filter(corr,sigma)-goal*w)/(w+.8/sigma)
goal=np.exp(goal)
assert goal.max()<=max(guide.max(),levels.max())+.001
floor=nd.maximum_filter(np.where(anchors,levels,0.),size=3)+.04
@njit
def build(guide,low,fixed,seeds,control,dx,dy):
    h,w=guide.shape
    z=np.full(guide.size,np.inf)
    z0=guide.ravel()
    l=low.ravel()
    f=fixed.ravel()
    for i in np.flatnonzero(f):z[i]=control.flat[i]
    heap=[(0.,np.int64(0))]
    heappop(heap)
    for i in np.flatnonzero(seeds):heappush(heap,(z[i],i))
    while heap:
        height,i=heappop(heap)
        if height!=z[i]:continue
        y,x=divmod(i,w)
        for a in range(max(-1,-y),min(2,h-y)):
            for b in range(max(-1,-x),min(2,w-x)):
                j=i+a*w+b
                if f[j] or z[j]<=height:continue
                step=np.hypot(dy[y]*a,dx[y]*b)
                # Each monotone proposal only depends on a finalized downslope cell.
                rise=max(.035*step,.8*(z0[j]-z0[i])+.06*(z0[j]-height))
                candidate=max(l[j],height+rise)
                if candidate<z[j]:
                    z[j]=candidate
                    heappush(heap,(candidate,j))
    return z.reshape(h,w)
ground=build(goal,floor,fixed,anchors|frame,levels,dx,dy)
assert np.isfinite(ground).all() and np.array_equal(ground[fixed],levels[fixed])
assert ground.max()<max(guide.max(),levels.max())*1.5
np.save(out/'terrain.npy',ground)
save('ground.json',dict(n=int(net.sum()),min=float(ground[~fixed].min()),max=float(ground.max()),pitch=pitch,perimeter=int((frame&~wet).sum())))
