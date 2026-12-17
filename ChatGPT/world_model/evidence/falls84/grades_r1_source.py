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

paths={k:np.array(p)-origin for k,p in read(D/'trace_r1/out/paths.json').items()}
names=['West','Northeast','East']
def length(k):return chain(paths[k])[-1]
water=np.load(B/'land_r3/out/water.npy')
coast=np.argwhere((water==6)&nd.binary_dilation(water==0,hood))
lat,lon=latlon(*coast.T)
def plain(point):
    d=metric.gc_km(*latlon(*point),lat,lon)
    i=np.argmin(d)
    return float(90+240*(1-np.exp(-d[i]/450))),float(d[i]),(coast[i]+origin).tolist()
split=paths['West'][0]
assert np.array_equal(split,paths['upstream'][-1]) and np.array_equal(split,paths['sea'][0])
assert water[tuple(paths['sea'][-1])]==6
S=plain(split)[0]
data={'split':plain(split)}
heads={k:float(sample16(paths[k][:1])[0]) for k in ['upstream','Northeast','East']}
profiles={}
# Compute height trials from local plain and intact rim, not old saddle identities.
for k in names:
    P,km,near=plain(paths[k][-1])
    top=P+300
    pickup=S if k=='West' else heads[k]
    trials=[]
    for label,crest in [('intact',top),('half relief',P+150),('plain',P),('lowered 30',P-30),('lowered 60',P-60)]+[(str(h),h) for h in (358.,542.,619.)]:
        trials.append(dict(label=label,crest=crest,headroom=pickup-crest,passes=bool(pickup-crest>=20 and crest<top and crest> -220)))
    data[k]=dict(plain=P,shore_km=km,shore_yx=near,rim=top,pickup=pickup,km=length(k),trials=trials)
# Prefer unraised western plain and intermediate relief at mountain-fed notches.
crests={k:data[k]['plain']+150 for k in names}
crests['West']=min(S-20,data['West']['plain']-30)
term={'West':(-2500,6),'Northeast':(-2260,5),'East':(-2180,4)}
for k,p in paths.items():
    d=chain(p)
    if k.endswith('Floor'):
        target,width=term[k[:-5]]
        # synthetic longitudinal fall across the signed floor band,
        # with a separate metric crater profile at the terminal
        d=np.unique(np.r_[d,d[-1]-np.arange(0,width*2.5,.1)])
        t=d/d[-1]
        g=np.exp(-.5*((d[-1]-d)/(width/2))**2)
        vals=(-230-40*t)*(1-g)+target*g
    else:
        a,b={'upstream':(heads['upstream'],S),'sea':(S,0.),'West':(S,crests['West']),'Northeast':(heads['Northeast'],crests['Northeast']),'East':(heads['East'],crests['East'])}[k]
        t=d/d[-1]
        vals=b+(a-b)*(1-t)*(1-.6*t if k in heads else 1)
    profiles[k]=np.column_stack([d,vals]).tolist()
    assert np.all(np.diff(vals)<0)
data['chosen']=crests
data['heads']=heads
save('grades.json',data)
save('profiles.json',profiles)
