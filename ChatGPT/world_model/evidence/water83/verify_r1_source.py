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

# Piecewise uniform grade in physical distance between shared junctions.
edgelegs=[routes[0][:routes[0].index(j1)+1],routes[1][:routes[1].index(j1)+1],routes[2][:routes[2].index(j2)+1],trace(j1)[:trace(j1).index(j2)+1],trace(j2)]
result=[]
for leg in edgelegs:
    a,b=latlon(*np.array(leg).T)
    d=np.r_[0,np.cumsum(metric.gc_km(a[:-1],b[:-1],a[1:],b[1:]))]
    top,base=stages[leg[0]],stages[leg[-1]]
    for t,z0 in zip(leg,np.interp(d,[0,d[-1]],[top,base])):stages[t]=float(z0)
    result.append(dict(length=float(d[-1]),grade=float((top-base)/d[-1]),top=top,base=base))
assert len(set(sum(edgelegs,[])))==len(stages)
for a,b in nextcell.items():
    assert stages[a]>stages[b] and water[a] and water[b]
    assert np.abs(np.subtract(a,b)).sum()==1
save('profiles.json',result)
save('stations.json',[[int(y)+Y0,int(x)+X0,v] for (y,x),v in stages.items()])
# Does a traced western branch actually touch the floor?
dist_floor=nd.distance_transform_edt(~floor)
evidence=[]
for i in (37,44,52):
    y,x=np.where((group==i)&ink)
    j=np.argmin(dist_floor[y,x])
    pt=[int(y[j]),int(x[j])]
    evidence.append(dict(group=i,mark=int(lbl[tuple(pt)]),yx=(np.array(pt)+[Y0,X0]).tolist(),distance_pixels=float(dist_floor[tuple(pt)]),nearby=int(np.sum(dist_floor[y,x]<=3)),saddles_km=[round(dist(pt,project(t['crest_yx'])),1) for t in sites]))
save('contacts.json',evidence)
# Endpoint-continuity of the Saral connection independently of inherited grade.
m=group==22
src=m&nd.binary_dilation(wc==32,hood)
dst=m&nd.binary_dilation(water,hood)
assert src.any() and dst.any() and nd.binary_propagation(src,structure=hood,mask=m)[dst].all()
# Verify the open north exit reaches the actual exterior, not a local pocket.
assert nd.binary_propagation(water & frame,mask=water)[tuple(nodes['sea'])]
# Northern locator and mismatch plot
y0,x0=0,70
h,w=1400,2240
arr=np.zeros((h,w,3),np.uint8)
arr[:]=[234,233,217]
box=np.s_[y0:y0+h,x0:x0+w]
arr[(water|(wc==32))[box]]=[156,206,229]
arr[((signed>0)&(wc==0))[box]]=[182,72,35]
arr[nd.maximum_filter(m,6)[box]]=[17,82,123]
canvas=Image.new('RGB',(1160,815),'white')
canvas.paste(Image.fromarray(arr).resize((1120,700)),(20,70))
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
def xy(p):return ((p[1]-x0)/2+20,(p[0]-y0)/2+70)
for leg in edgelegs+[paths['tail_sea']]:
    draw.line([xy(p) for p in leg],fill='#11527b',width=3)
for k,pt in [('Wuran',nodes['7']),('Osul',nodes['8']),('Carrand',nodes['1']),('Saral',np.mean(np.argwhere(wc==32),axis=0)),('Falls',nodes['head'])]:
    draw.text(xy(pt),k,font=font,fill='#113653',stroke_width=2,stroke_fill='white',anchor='mm')
for k,pt in enumerate([j1,j2],1):
    x,y=xy(pt);draw.ellipse((x-8,y-8,x+8,y+8),fill='#032f51')
    draw.text((x,y),str(k),font=font,fill='white',anchor='mm')
draw.text((20,10),'Northern lake network   /   Connectivity test',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24),fill='#193544')
draw.text((20,43),'Dark blue shows test paths and the drawn Saral link. Rust marks older lake bed samples on current land.',font=font,fill='#193544')
draw.text((20,778),'1   Wuran joins Osul.       2   Carrand joins their combined flow.       The shared outlet turns north beyond the falls.',font=font,fill='#193544')
canvas.save(out/'north.png')
