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

from scipy.sparse.csgraph import dijkstra
from scipy.sparse import csr_matrix
paths={}
for row,name in zip(contacts,['West','Northeast','East']):
    pt=np.array(row['yx'])-origin
    mask=group==row['group']
    mask[tuple(pt)]=1
    points=np.argwhere(mask)
    ids={tuple(p):i for i,p in enumerate(points)}
    u=[];v=[]
    for i,(y,x) in enumerate(points):
        for a,b in [(0,1),(1,0),(1,1),(1,-1)]:
            j=ids.get((y+a,x+b))
            if j is not None:u.append(i);v.append(j)
    la,lo=latlon(*points.T)
    cost=metric.gc_km(la[u],lo[u],la[v],lo[v])
    g=csr_matrix((cost,(u,v)),shape=(len(ids),len(ids)))
    def tree(index):return dijkstra(g,directed=False,indices=index,return_predecessors=True)
    def back(pred,i):
        path=[i]
        while pred[path[-1]]>=0:path.append(int(pred[path[-1]]))
        return path
    lip=ids[tuple(pt)]
    d,pred=tree(lip)
    assert np.isfinite(d).all()
    if name=='West':
        sea=nd.binary_dilation(body==6,hood)[mask]
        mouth=int(np.argmin(np.where(sea,d,np.inf)))
        assert sea[mouth]
        cost,p=tree(mouth)
        head=int(np.argmax(cost))
        trunk=back(p,head)
        spur=back(p,lip)
        split=next(i for i in spur if i in set(trunk))
        paths['upstream']=points[trunk[:trunk.index(split)+1]]
        ocean=np.argwhere(body==6)
        end=ocean[np.argmin(((ocean-points[mouth])**2).sum(1))]
        paths['sea']=np.vstack([points[trunk[trunk.index(split):]],end])
        paths[name]=points[spur[:spur.index(split)+1][::-1]]
    else:paths[name]=points[back(pred,int(np.argmax(d)))]
for row,name in zip(read(A/'floor_r2/out/floor.json')['contacts'],['West','Northeast','East']):
    paths[name+'Floor']=np.array(row['path_yx'])-origin
info={}
for name,p in paths.items():
    vals=sample16(p)
    info[name]=dict(n=len(p),yx=(p[[0,-1]]+origin).tolist(),km=round(chain(p)[-1],2),v16=np.round(vals[[0,-1]],1).tolist(),minmax=[float(vals.min()),float(vals.max())],v82=prev[tuple(p[[0,-1]].T)].tolist(),inside=int(floor[tuple(p.T)].sum()),profile=np.round(vals[np.linspace(0,len(vals)-1,8).astype(int)],1).tolist())
save('info.json',info)
save('paths.json',{k:(p+origin).tolist() for k,p in paths.items()})
