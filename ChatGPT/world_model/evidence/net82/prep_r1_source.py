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
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
with np.load(checked(R/src['partition']['path'],src['partition']['sha256'])) as f:
    lid=sample(f['lake_id'])
    cls=sample(f['cls'])
v13=sample(np.load(checked(RF/'heights_v13_20260920_v3/lp_elev_v13.npy',read(E/'spill80/history_r1/out/history.json')['v13']['sha']),mmap_mode='r'))
prior=sample(np.load(checked(R/src['parent']['path'],src['parent']['sha256']),mmap_mode='r'))
levels={i:float(np.median(prior[lid==i])) for i in range(1,6)}
body=np.zeros_like(wc,dtype=np.uint8)
body[wc==1]=6
body[(wc==1)&nd.binary_dilation(lid==1,hood,iterations=4)]=1
for i,k in enumerate([29,32,50,71],2):body[wc==k]=i
wet=body!=0
mask=(cls==10)&~wet
sizes=np.bincount(lbl.ravel())
keep=sizes>=8;keep[0]=False
paint=keep[lbl]&~wet
def join(a,b):
    p=np.rint(np.linspace(a,b,2+int(np.linalg.norm(a-b)*3))).astype(int)
    paint[tuple(p.T)]=True
# Join interrupted linework across short antialias gaps only, never the orange canal.
for k,row in read(D/'gaps_r1/out/gaps.json').items():
    if row['dist']<=4 and row['gap']>6:
        a,b=np.array([row['line'],row['other']])[:,::-1]-[Y0,X0]
        join(a,b)
# Identify all drawn contacts by component. Resolve shoreline offsets at map scale.
shore=wet&~nd.binary_erosion(wet,hood)
points=np.argwhere(shore)
tree=cKDTree(points)
components,count=nd.label(paint,hood)
edges0=[]
for j,box in enumerate(nd.find_objects(components),1):
    a,b=box
    coords=np.argwhere(components[box]==j)+[a.start,b.start]
    d,p=tree.query(coords)
    bodies=body[tuple(points[p].T)]
    contacts=[]
    for value in np.unique(bodies[d<=6]):
        ix=np.argmin(np.where(bodies==value,d,np.inf))
        contacts.append([int(value),float(d[ix]),coords[ix].tolist(),points[p[ix]].tolist()])
        join(coords[ix],points[p[ix]])
    edges0.append(dict(id=j,source=np.unique(lbl[tuple(coords.T)]).tolist(),size=len(coords),contacts=contacts))
paint[wet]=False
save('summary.json',dict(levels=levels,edges=edges0))
np.savez_compressed(out/'input.npz',cls=cls,v13=v13,body=body,paint=paint,rim=mask,lid=lid)
