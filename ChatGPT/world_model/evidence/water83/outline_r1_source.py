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

from PIL import ImageFont,ImageDraw
crop=checked(Path(os.environ['TEMP'])/'codex-clipboard-46806b25-5df1-4256-be56-d519d4228c8d.png','ab15453cc3e38fd4d38b3d073a50855b2f26fddd84ca4c7cac6bcf6b017b48ad')
img=np.asarray(Image.open(crop).convert('RGB'))
r,g,b=img.astype(int).transpose(2,0,1)
mask=(abs(r-b)<12)&(abs(r-g)<12)&(r<120)
cc=nd.label(mask,hood)[0]
close=nd.binary_fill_holes(cc==cc[410,740])
def bbox(a):
    y,x=np.where(a)
    return np.array([y.min(),x.min(),y.max()+1,x.max()+1])
def stat(a):
    y,x,u,v=bbox(a)
    return [int(a.sum()),[int(x+X0),int(y+Y0),int(v+X0),int(u+Y0)]]
def iou(a,b):return float((a&b).sum()/(a|b).sum())
ty,tx,by,bx=bbox(close)
y,x,u,v=bbox(floor)
scale=np.mean([(by-ty)/(u-y),(bx-tx)/(v-x)])
offset=np.array([(ty+by)/2,(tx+bx)/2])-scale*np.array([(y+u)/2,(x+v)/2])
def proj(a):return nd.affine_transform(a.astype('u1'),np.eye(2)/scale,-offset/scale,output_shape=close.shape,order=0)>0
def edge(a):return a&~nd.binary_erosion(a)
scores={}
for name,a in [('current',floor),('prior',rift)]:
    p=proj(a)
    scores[name]=dict(shape=stat(a),iou=iou(close,p),edge_px=np.percentile(nd.distance_transform_edt(~edge(p))[edge(close)],[50,95,100]).tolist())
scores.update(close=bbox(close).tolist(),scale=float(scale),offset=offset.tolist(),ratio=float(rift.sum()/floor.sum()))
# Independently compare black crater symbols with the transformed native centres.
symbols=(r<65)&(b<65)&(g<58)&nd.binary_erosion(close,iterations=15)
labels,count=nd.label(symbols,hood)
centers=nd.center_of_mass(symbols,labels,[int(i) for i in np.argsort(np.bincount(labels.ravel())[1:])[-4:]+1])
scores['symbols']={}
for name,entry in read(D/'check_r2/out/sils.json').items():
    if not name.startswith('Sil'):continue
    p=np.array(entry[0])*scale+offset
    scores['symbols'][name]=float(min(np.linalg.norm(p-q) for q in centers))
save('compare.json',scores)
assert scores['current']['iou']>.97
np.savez_compressed(out/'reference.npz',floor=floor[y:u,x:v],origin_yx=[Y0+y,X0+x],close=close,scale=scale,offset_yx=offset)
# Plot measured footprints on the same axes in close-up coordinates.
a=np.zeros((*close.shape,3),np.uint8)
a[:]=[240,238,223]
a[close]=[128,140,132]
a[nd.maximum_filter(edge(proj(rift)),4)]=[180,59,29]
a[nd.maximum_filter(proj(group>0),4)]=[24,95,160]
a[nd.maximum_filter(edge(proj(floor)),2)]=[26,56,48]
chart=Image.new('RGB',(a.shape[1],a.shape[0]+90),'white')
chart.paste(Image.fromarray(a),(0,90))
draw=ImageDraw.Draw(chart)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
draw.text((20,10),'Riftlands   /   Measured footprints on the same scale',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27),fill='#243d41')
draw.text((20,50),'Gray   Your close-up      Dark edge   Current LP drawing      Rust   Older class boundary      Blue   River marks',font=font,fill='#243d41')
for j in centers:
    cy,cx=j;cy+=90
    draw.ellipse((cx-7,cy-7,cx+7,cy+7),fill='#20322f')
for c,title in zip(read(D/'verify_r1/out/contacts.json'),['West','Northeast','East']):
    cy,cx=(np.array(c['yx'])-[Y0,X0])*scale+offset
    draw.text((cx,cy+110),title,font=font,fill='#143d51',stroke_width=3,stroke_fill='white')
chart.save(out/'comparison.png')
