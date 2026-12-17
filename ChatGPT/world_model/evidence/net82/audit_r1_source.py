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

with np.load(D/'controls_r1/out/controls.npz') as f:net=f['net'];levels=f['levels']
fixed=net|wet|frame
base=np.load(D/'land_r2/out/terrain.npy')
@njit
def route(z,stop,dx,dy):
    h,w=z.shape
    result=np.arange(z.size,dtype=np.int32)
    for i in range(z.size):
        if stop.flat[i]:continue
        y,x=divmod(i,w)
        best=0.
        for a in range(-1,2):
            for b in range(-1,2):
                if not (a or b):continue
                j=i+a*w+b
                v=(z.flat[i]-z.flat[j])/np.hypot(a*dy[y],b*dx[y])
                if v>best:best=v;result[i]=j
    return result
@njit
def guard(z,q,noise,dx,dy):
    h,w=z.shape
    alpha=np.ones(z.size)
    for i,j in enumerate(q):
        if i==j:continue
        y,x=divmod(i,w)
        u,v=divmod(j,w)
        f=1./np.hypot((u-y)*dy[y],(v-x)*dx[y])
        best=(z.flat[i]-z.flat[j])*f
        # A lower bound on each grade advantage, even if any of the
        # three perturbations are later reduced independently.
        for a in range(-1,2):
            for b in range(-1,2):
                k=i+a*w+b
                if k==j:continue
                g=0. if i==k else 1./np.hypot(a*dy[y],b*dx[y])
                margin=best-(z.flat[i]-z.flat[k])*g
                harm=max(0.,(g-f)*noise.flat[i])+max(0.,f*noise.flat[j])+max(0.,-g*noise.flat[k])
                if harm<=0.:continue
                cap=max(0.,.95*margin/harm)
                alpha[i]=min(alpha[i],cap)
                alpha[j]=min(alpha[j],cap)
                alpha[k]=min(alpha[k],cap)
    return alpha.reshape(h,w)
def ends(q):
    r=q.copy()
    for _ in range(28):
        a=r[r]
        if np.array_equal(r,a):break
        r=a
    assert np.array_equal(r,q[r])
    return r
def graph(z):
    q=route(z,wet|frame,dx,dy)
    r=ends(q)
    dry=(~(wet|frame)).ravel()
    pit=dry&(q==np.arange(n,dtype=np.int32))
    return q,r,dict(pits=int(pit.sum()),trapped=int(pit[r].sum()),rim=int((dry&frame.ravel()[r]).sum()))

q,r,ref=graph(base)

data={}
for i in [11,32,49,63,92]:
    ids=np.flatnonzero(group==i)
    t,c=np.unique(body.flat[r[ids]],return_counts=True)
    near=ids[nd.binary_dilation(wet,hood).ravel()[ids]]
    data[i]=[dict(zip(t.tolist(),c.tolist())),[]]
    for j in near:
        y,x=divmod(int(j),W)
        b=body[y-1:y+2,x-1:x+2]
        data[i][1].append([x+X0,y+Y0,round(base[y,x],3),int(body.flat[q[j]]),np.unique(b).tolist(),int(signed[y,x])])
save('contacts.json',data)
