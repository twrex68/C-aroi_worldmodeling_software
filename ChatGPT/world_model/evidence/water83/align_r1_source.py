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
def nearest(mask,pt):
    pts=np.argwhere(mask)
    return pts[np.argmin(np.sum((pts-pt)**2,axis=1))]
def nearby(a):return np.rint(a+[Y0,X0]).astype(int).tolist()
water=wc==1
course=np.array([project(p) for p in falls['falls']['course_native_yx']])
strip=np.array([project([r['y'],x]) for r in falls['patch']['row_spans'] for x in r['removed_columns']])
junctions=[project(x['approximate_native_locator_yx']) for x in flow['confluence_areas'].values()]
anchors={}
for i in (1,7,8):
    a=(signed==i)&water
    anchors[str(i)]=np.array(np.unravel_index(nd.distance_transform_edt(a).argmax(),a.shape))
anchors.update(west=junctions[0],east=junctions[1],head=course[0],tail=course[-1])
north=course[-1]+[-100,0]
anchors['sea']=nearest(water,north)
cn=dict(anchors={k:[nearby(pt),bool(water[tuple(pt)])] for k,pt in anchors.items()},strip=[len(strip),int(water[tuple(strip.T)].sum())],course=[len(course),int(water[tuple(course.T)].sum())],steps=[bool(water[tuple(project(s['native_yx']))]) for s in falls['falls']['steps']])
cn['diff']={i:dict(total=int((signed==i).sum()),dry=int(((signed==i)&(wc==0)).sum()),other=int(((signed==i)&(wc!=0)&(body!=i)).sum())) for i in (1,7,8,3)}
paths={}
for a,b in [('7','west'),('8','west'),('west','east'),('1','east'),('east','head'),('tail','sea')]:
    start,end=anchors[a],anchors[b]
    low=np.maximum(0,np.minimum(start,end)-100)
    high=np.maximum(start,end)+101
    s=np.s_[low[0]:high[0],low[1]:high[1]]
    m=water[s].copy()
    if a in ['1','7','8']:m&=np.isin(signed[s],[0,int(a)])
    if a=='tail':m[:,:start[1]-low[1]-2]=False
    p=path(m,start-low,end-low)
    paths[a+'_'+b]=(np.array(p)+low).tolist() if p else []
cn['lengths']={k:len(v) for k,v in paths.items()}
save('north.json',cn);save('paths.json',paths)
# Compare gray floor and the old class reference, independently.
r,g,b=rgb.astype(int).transpose(2,0,1)
dark=(abs(r-b)<12)&(abs(r-g)<12)&(r<120)
floor=nd.binary_fill_holes(nd.label(dark,hood)[0]==nd.label(dark,hood)[0][tuple(project([3100,5200]))])
res={}
for k,pt in [(row['site'],project(row['crest_yx'])) for row in sites]+[(k,nearest(lbl==k,nearest(floor,project([3004,4832])))) for k in (176,190,200)]:
    if k>4:
        d=nd.distance_transform_edt(~floor)
        y,x=np.where(lbl==k);j=np.argmin(d[y,x]);pt=np.array([y[j],x[j]])
    other=nearest(floor,pt)
    res[k]=dict(source_xy=nearby(pt)[::-1],floor_km=dist(pt,other),old_km=dist(pt,nearest(rift,pt)),to_saddles_km=[dist(pt,project(t['crest_yx'])) for t in sites],floor_xy=nearby(other)[::-1])
save('rift.json',res)
np.savez_compressed(out/'mask.npz',floor=floor)
