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

from PIL import ImageDraw,ImageFont
legs=read(D/'check_r2/out/corridors.json')
nodes={k:np.array(v[0])-[Y0,X0] for k,v in res['anchors'].items()}
# Build upstream from the shared trunk. Stop at first touch to avoid
# duplicated or diverging junctions. Use actual shared station lengths.
nextcell={}
actual={}
for key in ('east_head','west_east','1_east','7_west','8_west'):
    p=list(map(tuple,legs[key][2]))
    j=next((j for j,x in enumerate(p) if x in nextcell),len(p)-1)
    actual[key]=p[:j+1]
    for u,v in zip(p[:j],p[1:j+1]):nextcell[u]=v
def trace(pt):
    p=[pt]
    while p[-1] in nextcell:
        p.append(nextcell[p[-1]])
        assert len(p)<2000
    assert p[-1]==tuple(nodes['head'])
    return p
def length(p):
    a,b=latlon(*np.array(p).T)
    return float(metric.gc_km(a[:-1],b[:-1],a[1:],b[1:]).sum())
routes=[trace(actual[k][0]) for k in ('7_west','8_west','1_east')]
j1=next(x for x in routes[0] if x in set(routes[1]))
j2=next(x for x in routes[2] if x in set(routes[0]) and x in set(routes[1]))
assert j1[1]<j2[1] and set(routes[2]).isdisjoint(routes[0][:routes[0].index(j1)])
dists=list(map(length,routes))
grade=max((v-400)/l for v,l in zip([level[7],level[8],level[1]],dists))
stages={tuple(nodes['head']):400.}
for p,lake in zip(routes,[7,8,1]):
    a,b=latlon(*np.array(p).T)
    ds=metric.gc_km(a[:-1],b[:-1],a[1:],b[1:])
    cap=level[lake]
    for pt,remain in zip(p,np.r_[np.cumsum(ds[::-1])[::-1],0]):
        stages[pt]=min(stages.get(pt,np.inf),400+grade*remain,cap-.001*(ds.sum()-remain))
assert all(abs(stages[p[0]]-level[i])<1e-6 for p,i in zip(routes,[7,8,1]))
assert all(stages[a]>stages[b] for a,b in nextcell.items())
save('network.json',dict(junctions=[(np.array(j)+[Y0,X0]).tolist() for j in [j1,j2]],junction_m=[stages[j1],stages[j2]],length_km=dists,max_mean_lower_bound=grade,stations=len(stages),offset_km=[dist(j,nodes[k]) for j,k in [(j1,'west'),(j2,'east')]]))
save('stations.json',[[int(y)+Y0,int(x)+X0,v] for (y,x),v in stages.items()])
# Analytic locator chart. Source raster cells, no edits to the drawing.
sil=read(D/'check_r2/out/sils.json')
region=np.s_[720:1310,2080:2980]
f=floor[region]
mask=group[region]
def xy(pt):return (int(pt[1]-2080),int(pt[0]-720))
canvas=Image.new('RGB',(960,725),'white')
a=np.zeros((*f.shape,3),np.uint8)
a[:]=[235,233,215];a[f]=[171,178,165]
a[nd.maximum_filter(mask>0,3)]=[20,100,160]
canvas.paste(Image.fromarray(a),(30,75))
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
def label(pt,name,color,shift):
    x,y=xy(pt);x+=30;y+=75
    draw.ellipse((x-5,y-5,x+5,y+5),fill=color,outline='white')
    draw.text((x+shift[0],y+shift[1]),name,font=font,fill=color,stroke_fill='white',stroke_width=2)
draw.text((30,12),'Riftlands   /   Authored rivers and historical waterfall sites',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24),fill='#203942')
draw.text((30,45),'Blue lines show river marks. Gray shows the current floor. The red dots locate the three chosen saddles.',fill='#203942',font=font)
for k,v in sil.items():
    if k.startswith('Sil'):label(v[0],k,'#2a4738',(8,-17))
for t,name in zip(sites,['WSW  358 m','W  542 m','E  619 m']):
    label(project(t['crest_yx']),name,'#a12c18',(-115,5) if t['site']!=4 else (10,-4))
for k,v in read(folder/'rift.json').items():
    if k in ('176','190','200'):
        label(np.array(v['source_xy'][::-1])-[Y0,X0],k,'#004372',(-40,-23))
draw.text((30,680),'Numbers identify river marks. North is up. Source pixel coordinates span x 3280–4179 and y 1480–2069.',fill='#203942',font=font)
canvas.save(out/'rift.png')
