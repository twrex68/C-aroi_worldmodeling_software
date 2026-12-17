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
def ctrl(k):
    a=read(D.parents[1]/('profiles/carrand_'+k+'_approval_v1.json'))['control']
    return read(checked(R/a['path'],a['sha256']))
flow=ctrl('broad_flow')
falls=ctrl('falls_geography')
sites=read(RF/'l8_routing_20260924_v16_p2d_lp/lp_l8_report.json')['riftlands_falls_r80_3']
def dist(a,b):return float(metric.gc_km(*latlon(*a),*latlon(*b)).item())

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
def path(mask,start,end):
    h,w=mask.shape
    ii=np.flatnonzero(mask)
    pairs=[]
    for step in (1,w):
        ok=(ii+step<h*w)
        if step==1:ok&=(ii%w<w-1)
        a=ii[ok];a=a[mask.flat[a+step]]
        pairs.append(np.array([a,a+step]))
    a,b=np.hstack(pairs)
    mat=csr_matrix((np.ones(len(a)),(a,b)),shape=(mask.size,mask.size))
    k=np.ravel_multi_index(start,mask.shape)
    dest=np.ravel_multi_index(end,mask.shape)
    cost,pred=dijkstra(mat,indices=k,directed=False,return_predecessors=True)
    if not np.isfinite(cost[dest]):return []
    seq=[dest]
    while seq[-1]!=k:seq.append(pred[seq[-1]])
    return np.array(np.unravel_index(seq[::-1],mask.shape)).T.tolist()

folder=D/'align_r1/out'
res=read(folder/'north.json')
paths=read(folder/'paths.json')
water=wc==1
floor=np.load(folder/'mask.npz')['floor']

# Geometry only, connectivity to Sil windows with no inherited floor enlargement.
ref=np.load(D/'outline_r1/out/reference.npz')
y,x=ref['origin_yx']-[Y0,X0]
m=ref['floor']
assert np.array_equal(m,floor[y:y+len(m),x:x+m.shape[1]]) and floor.sum()==m.sum()
centres=read(D/'check_r2/out/sils.json')
starts={k:np.array(v[0])-[y,x] for k,v in centres.items() if k.startswith('Sil')}
# Label interior by nearest window along in-floor, eight-neighbor steps.
from collections import deque
nbr=[(a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b]
def solve(keys):
    d=np.full(m.shape,-1,int);j=np.zeros_like(d)
    q=deque()
    for k in keys:
        p=tuple(starts[k])
        assert m[p];d[p]=0;j[p]=list(starts).index(k)+1;q.append(p)
    while q:
        a,b=q.popleft()
        for u,v in nbr:
            i,l=a+u,b+v
            if 0<=i<m.shape[0] and 0<=l<m.shape[1] and m[i,l] and d[i,l]<0:
                d[i,l]=d[a,b]+1;j[i,l]=j[a,b];q.append((i,l))
    return d,j
d,labels=solve(starts)
alt,reverse=solve(reversed(starts))
assert np.array_equal(d,alt)
res=dict(floor=int(m.sum()),unreachable=int((m&(d<0)).sum()),ties=int((labels!=reverse).sum()),contacts=[])
for row in read(D/'verify_r1/out/contacts.json'):
    origin=np.array(row['yx'])-[Y0+y,X0+x]
    pts=np.argwhere(m)
    p=tuple(pts[np.argmin(((pts-origin)**2).sum(1))])
    seq=[p]
    while d[p]>0:
        p=next((p[0]+u,p[1]+v) for u,v in nbr if 0<=p[0]+u<len(m) and 0<=p[1]+v<m.shape[1] and d[p[0]+u,p[1]+v]==d[p]-1 and labels[p[0]+u,p[1]+v]==labels[p])
        seq.append(p)
    assert d[p]==0
    res['contacts'].append(dict(mark=row['mark'],window=list(starts)[labels[p]-1],tied=bool(labels[seq[0]]!=reverse[seq[0]]),path_yx=(np.array(seq)+[Y0+y,X0+x]).tolist()))
assert res['unreachable']==0
save('floor.json',res)
# Independent count of connected river components that actually meet this boundary.
near=nd.binary_dilation(floor,hood,iterations=2)&ink
save('adjacent.json',dict(groups=np.unique(group[near]).tolist(),marks=np.unique(lbl[near]).tolist()))
