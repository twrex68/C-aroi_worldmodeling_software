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
body=np.load(D/'land_r3/out/water.npy')
wet=body>0
frame=np.zeros_like(wet);frame[[0,-1]]=True;frame[:,[0,-1]]=True

with np.load(D/'land_r3/out/controls.npz') as f:net=f['net'];levels=f['levels']
fixed=net|wet|frame
base=np.load(D/'land_r3/out/terrain.npy')

tex=np.load(D/'test_r2/out/texture.npy')
def reroute(a):
    choice=np.arange(n,dtype=np.int32).reshape(H,W)
    best=np.zeros_like(base)
    for y in (-1,0,1):
        for x in (-1,0,1):
            if not (x or y):continue
            slope=(a-np.roll(a,(-y,-x),(0,1)))/np.hypot(y*dy,x*dx)[:,None]
            change=slope>best
            best[change]=slope[change]
            choice[change]=np.flatnonzero(change)+y*W+x
    choice[wet|frame]=np.flatnonzero(wet|frame)
    return choice.ravel(),best
q,grade=reroute(base)
p,_=reroute(tex)
a,_=reroute(base.astype('f').astype(float))
b,_=reroute(tex.astype('f').astype(float))
def trace(q):
    r=q.copy()
    for _ in range(24):r=r[r]
    assert np.array_equal(q[r],r)
    return r
r=trace(p)
ids=np.flatnonzero(net)
wetids=body.flat[r[ids]]
gs=group.ravel()[ids]
rows=[]
for c in read(D/'land_r3/out/controls.json'):
    selected=ids[gs==c['group']]
    terminal=np.unique(r[selected])
    rows.append(dict(group=c['group'],body=c['receiving'],wrong=int((wetids[gs==c['group']]!=c['receiving']).sum()),contacts=len(terminal),steepest_m_km=float(grade.flat[selected].max())))
save('bygroup.json',rows)
dry=~(wet|frame)
pit=(p==np.arange(n))&dry.ravel()
src=read(folder/'inventory.json')
outside={k:v for k,v in src['components'].items() if v['box'][0]<Y0 or v['box'][1]<X0 or v['box'][2]>4050 or v['box'][3]>4710}
ii=np.flatnonzero(net&~wet)
starts=ii[~np.isin(ii,p[ii])]
report=dict(outside=outside,isolated=[k for k in info['edges'] if not k['bodies']],groups=len(rows),wrong=sum(x['wrong'] for x in rows),pits=int(pit.sum()),changed=int((q!=p).sum()),float32_changed=int((a!=b).sum()),float32_base_vs_double=int((q!=a).sum()),frame=int((dry.ravel()&frame.flat[r]).sum()),frozen=int((base[fixed]!=tex[fixed]).sum()),network_leaks=int((~(net|wet).ravel()[p[ids]]).sum()),grade_m_km=np.percentile(grade[dry],[10,50,90,99,100]).tolist(),net_grade_m_km=np.percentile(grade[net],[10,50,90,99,100]).tolist(),ink_frame=int(frame.flat[r[ink.ravel()]].sum()),water_stage_errors=int(sum((tex[body==i]!=v).sum() for i,v in level.items())))
save('audit.json',report)
assert not any(report[k] for k in ('wrong','pits','changed','frozen','network_leaks','water_stage_errors'))

# Render a data plot of the generated heights and routed cells.
from PIL import ImageDraw,ImageFont
h=base[::3,::3]
u,v=np.gradient(h)
light=np.clip((u+v)/np.sqrt(120**2+u*u+v*v)*.45+.88,.38,1.25)
rgb=np.stack([np.interp(h,[0,400,1300,2600,5000],c)*light for c in ([160,193,213,176,245],[194,205,182,137,243],[155,155,127,103,240])],axis=2).clip(0,255).astype('uint8')
rgb[wet[::3,::3]]=[175,216,235]
rgb[nd.maximum_filter(net,5)[::3,::3]]=[0,65,128]
chart=Image.new('RGB',(1210,1190),'white')
chart.paste(Image.fromarray(rgb),(20,74))
d=ImageDraw.Draw(chart)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
d.text((20,9),'Lishan and Palantine    /    Regional drainage test    /    Experimental heights',fill='#19384a',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25))
d.text((20,43),'Dark blue shows routed river marks. Red rings show unresolved fragments. Frame edges are open.',font=font,fill='#19384a')
for edge in report['isolated']:
    yy,xx=np.where(group==edge['k'])
    x,y=20+xx.mean()/3,74+yy.mean()/3
    d.ellipse((x-8,y-8,x+8,y+8),outline='#b52526',width=3)
for i,s in [(2,'R01'),(4,'R06')]:
    yy,xx=np.where(body==i)
    d.text((20+xx.mean()/3,74+yy.mean()/3),s,font=font,fill='#0c3653',stroke_fill='white',stroke_width=2,anchor='mm')
chart.save(out/'overview.png')
