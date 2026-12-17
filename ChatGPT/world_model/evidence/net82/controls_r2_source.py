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

# Preserve the current wet mask. A blue sliver cut off from the open sea
# by the signed lake cannot be an independent zero-stage marine receiver.
labels,count=nd.label(body==6,hood)
marine=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
d,nearest=nd.distance_transform_edt(~np.isin(body,[1,7,8]),return_indices=True)
fringe=(body==6)&(~np.isin(labels,marine)|(d<=6))
body[fringe]=body[tuple(nearest[:,fringe])]
save('partition.json',dict(reassigned=int(fringe.sum()),max_gap=float(d[fringe].max()),signed_mismatch=int(((signed>0)&(body!=signed)).sum())))
del nearest,labels,d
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

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import find_objects
# Fix longitudinal controls in order of geodesic distance from a designated receiver.
index=np.full((H,W),-1,np.int32)
net=np.zeros_like(wet)
records=[]
for edge,slc in zip(info['edges'],find_objects(group)):
    if not edge['bodies']:continue
    k=edge['k'];ys,xs=np.where(group[slc]==k);ys+=slc[0].start;xs+=slc[1].start
    m=len(ys)
    index[ys,xs]=np.arange(m)
    edge['bodies']=sorted(set(int(b) for a in (-1,0,1) for c in (-1,0,1) for b in np.unique(body[ys+a,xs+c]) if b))
    sources=edge['source']
    # The blue Carrand continuation is connected to the sea in the drawing.
    # Treat ambiguous edge contacts as lake inflows, never extra lake exits.
    outlet=any(i in sources for i in (118,143,262,263,347))
    target=min(edge['bodies'],key=level.get) if outlet else max(edge['bodies'],key=level.get)
    order=[];others=[];dist=[];adj={b:np.zeros(m,bool) for b in edge['bodies']}
    for y in range(-1,2):
        for x in range(-1,2):
            if not (x or y):continue
            j=index[ys+y,xs+x]
            a=np.where(j>=0)[0]
            order.extend(a);others.extend(j[a]);dist.extend(np.hypot(y*dy[ys[a]],x*dx[ys[a]]))
            for b in adj:adj[b]|=body[ys+y,xs+x]==b
    cost=csr_matrix((dist,(order,others)),shape=(m,m))
    d=dijkstra(cost,indices=np.flatnonzero(adj[target]),min_only=True)+pitch/2
    assert np.isfinite(d).all()
    base=level[target]
    if outlet:
        pool=max(edge['bodies'],key=level.get)
        stage=level[pool]
        start=d[adj[pool]].min()
        # Only the contact closest along the channel can sit below the lake.
        gap=np.min(d[adj[pool]&(d>start)]-start,initial=pitch)
        grade=base+(stage-base)*(d/(start+gap*.4))**.91
        # Shore-parallel tails must descend more steeply along the
        # stroke than back into the pool at every contact.
        tail=dijkstra(cost,indices=np.flatnonzero(adj[pool]&(d==start)),min_only=True)
        span=max(pitch,tail[adj[pool]].max()+pitch)
        rise=.1*np.expm1(np.minimum(32.,2.*tail/min(dx.min(),dy.min())))/np.expm1(min(32.,2.*span/min(dx.min(),dy.min())))
        grade=np.where(d>start,stage+rise+.05*np.maximum(0.,tail-span),grade)
    else:
        # An increasing moving grade from the receiving water into higher relief.
        grade=base+.065*d+.000028*d*d
    # Additional rise toward source elevations, respecting connecting downstream pixels.
    attachment=guide[ys,xs]
    high=np.maximum(0.,attachment-grade)
    pred=np.array(order);dst=np.array(others)
    if not outlet:
        # Carry source elevations into upland branches without imposing a new dam downstream.
        high=np.minimum(high, .003*d*d)
        grade=grade+high*.74
        for i in np.argsort(d):
            if adj[target][i]:continue
            nodes=cost.indices[cost.indptr[i]:cost.indptr[i+1]]
            parent=nodes[np.argmin(d[nodes])]
            grade[i]=max(grade[i],grade[parent]+.04*(d[i]-d[parent]))
    levels[ys,xs]=grade
    net[ys,xs]=True
    records.append(dict(group=k,source=sources,receiving=target,outlet=outlet,n=m,max=float(grade.max()),min=float(grade.min())))
    index[ys,xs]=-1
np.save(out/'water.npy',body)
save('controls.json',records)
np.savez_compressed(out/'controls.npz',levels=levels,net=net)
