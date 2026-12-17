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
    body=f['body'];paint=f['paint'];z=f['v13'].astype(float);cls=f['cls'];rift=f['rim']
summary=read(D/'prep_r1/out/summary.json')
levels={int(k):v for k,v in summary['levels'].items()}
# Classify adjoining northern tributary contacts by nearest signed footprint.
registry={row['obligation_id']:row for row in read(D.parents[1]/'obligations/REGISTRY.json')['obligations']}
profile=read(D.parents[1]/'profiles/lp_d109_water_and_high_plains_v1.json')
names=['carrand','wuran','osul','saral']
signed=np.zeros((H,W),np.uint8)
for name,code in zip(names,[1,7,8,3]):
    authlake=profile['lakes'][name]
    payload=dict(authlake['bed_payload'],origin_yx=registry[authlake['obligation_id']]['locator']['origin_yx'])
    with np.load(checked(R/payload['path'],payload['sha256'])) as f:
        y=f['cell_y'].astype(int)+payload['origin_yx'][0]
        x=f['cell_x'].astype(int)+payload['origin_yx'][1]
    xy=np.rint(M@np.stack([x/2,y/2,np.ones(len(y))])).astype(int)
    signed[xy[1]-Y0,xy[0]-X0]=code
    levels[code]=authlake['design_surface_m']
ii=nd.distance_transform_edt(signed==0,return_distances=False,return_indices=True)
north=body==1
body[north]=signed[tuple(ii[:,north])]
del ii
levels[6]=0.
# Wet body 6 represents the ocean. Preserve explicit inland Riftlands contacts.
wet=body>0
components,num=nd.label(paint,hood)
labels=[]
nearest=nd.distance_transform_edt(~rift,return_distances=False,return_indices=True)
for k,box in enumerate(nd.find_objects(components),1):
    y,x=np.where(components[box]==k)
    y+=box[0].start;x+=box[1].start
    s=np.unique(lbl[y,x])
    if 176 in s or 190 in s:
        j=np.argmin((y-nearest[0,y,x])**2+(x-nearest[1,y,x])**2)
        body[y[j],x[j]]=9
    elif len(y)<15 and not wet[nd.binary_dilation(components==k,hood)].any():pass
levels[9]=0.
del nearest
wet=body>0
paint&=~wet
group,ng=nd.label(paint,hood)
edges=[]
for k,box in enumerate(nd.find_objects(group),1):
    y,x=np.where(group[box]==k);y+=box[0].start;x+=box[1].start
    adj=np.zeros(len(x),np.uint16)
    for dy in [-1,0,1]:
        for dx in [-1,0,1]:adj|=1<<body[y+dy,x+dx].astype(np.uint16)
    bodies=[i for i in range(1,10) if (adj&(1<<i)).any()]
    edges.append(dict(k=k,n=len(x),source=np.unique(lbl[y,x]).tolist(),bodies=bodies))
save('network.json',dict(edges=edges,levels=levels,signed_pixels=int((signed>0).sum()),mismatch=int(((signed>0)&(signed!=body)).sum())))
np.savez_compressed(out/'graph.npz',group=group,body=body,signed=signed)
