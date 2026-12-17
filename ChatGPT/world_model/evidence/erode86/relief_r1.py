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

F=E/'falls84'
paths={k:np.array(p) for k,p in read(F/'trace_r1/out/paths.json').items()}
prof={k:np.array(p) for k,p in read(F/'grades_r1/out/profiles.json').items()}
sites=['West','Northeast','East']
g=read(F/'grades_r1/out/grades.json')
box=np.array([1330,3200])
shape=(1260,1040)
lo=box-origin
crop=np.s_[lo[0]:lo[0]+shape[0],lo[1]:lo[1]+shape[1]]
basin=floor[crop]
assert basin.sum()==97892
def values(k):
    return np.interp(chain(paths[k]-origin),*prof[k].T)
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
def noise(shape,seed,scales):
    rng=np.random.default_rng(seed)
    field=0.
    for sigma,w in scales:
        b=nd.gaussian_filter(rng.normal(size=shape),sigma)
        field=field+w*b/b.std()
    return field

S=E/'split85'
sea=np.load(B/'land_r3/out/water.npy')[crop]==6
shore=sea&~nd.binary_erosion(sea,hood)
y,x=np.indices(shape)
ry=y+lo[0];rx=x+lo[1]
wy,wx=native(ry,rx)
guide=h16[wy,wx].reshape(shape).astype(float)
base=prev[crop].copy()
sx=dx[crop[0]];sy=dy[crop[0]]
geo=np.array([sy.mean(),sx.mean()])
old=rift[crop]
groups=group[crop]
rows=read(A/'check_r2/out/sils.json')
windows={name:tuple(np.array(rows[name][0])-lo) for name in rows if name.startswith('Sil')}
frame=np.zeros(shape,bool);frame[[0,-1]]=True;frame[:,[0,-1]]=True
edge=~basin&nd.binary_dilation(basin,hood)
trunk=np.zeros(shape,bool)
bed=np.zeros(shape)
for k in ['upstream','sea']+sites:
    p=tuple((paths[k]-box).T)
    trunk[p]=True;bed[p]=values(k)
bridges=read(S/'rim_r1/out/joins.json')
toe=np.zeros(shape,bool)
for k in sites:
    p=tuple((np.array(bridges[k])-box).T)
    bed[p]=np.linspace(g['chosen'][k],-230,len(p[0]))
    trunk[p]=True;toe[p[0][-1],p[1][-1]]=True

# New LP grid. The old class must never select an outlet.
fixed_other=((groups!=0)&~np.isin(groups,[37,44,52]))|np.isin(body[crop],[1,2,3,4,5,6,7,8])
sil=np.zeros(shape,bool)
for name,p in windows.items():sil[p]=1
rng=noise(shape,881,[(21,.62),(8,.48),(2.5,.38),(.9,.18)])
grain=noise(shape,317,[(33,.64),(13,.45),(4,.31),(1,.24)])
d=nd.distance_transform_edt(~basin,sampling=geo)
margin=nd.distance_transform_edt(~fixed_other,sampling=geo)
dist,ix=nd.distance_transform_edt(~(trunk&~basin),sampling=geo,return_indices=True)
# Reach support is continuous across boundaries and extends down to the mouth.
weight=(1-smooth((np.minimum(dist,d)-95)/280))*smooth(margin/80)*smooth(nd.distance_transform_edt(~frame,sampling=geo)/135)
weight[basin|trunk]=1
# Attack the upstream guide: mask historic depressions and old rim, take
# surrounding highland support from mountains at a distance from the old floor.
plain=90+240*(1-np.exp(-nd.distance_transform_edt(~sea,sampling=geo)/450))
uplift=np.maximum(guide-plain,0)*smooth((d-130)/110)
uplift=nd.gaussian_filter(uplift,3)
broad=plain+uplift*.84+grain*(14+.085*uplift)+rng*(8+.055*uplift)
broad+=300*(1-smooth((d-5)/(80+28*np.tanh(grain))))
# Graded distances along the tributaries attached to the western trunk.
@njit
def march(allowed,seed,start,resist,dy,dx,target,lower,adapt):
    h,w=seed.shape
    v=np.full(seed.shape,np.inf)
    q=[(0.,np.int64(0))];heappop(q)
    for i in np.flatnonzero(seed):
        v.flat[i]=start.flat[i];heappush(q,(v.flat[i],i))
    while q:
        z,i=heappop(q)
        if z!=v.flat[i]:continue
        y,x=divmod(i,w)
        for a in range(max(0,y-1),min(h,y+2)):
            for b in range(max(0,x-1),min(w,x+2)):
                j=a*w+b
                if seed.flat[j] or not allowed.flat[j] or v.flat[j]<=z:continue
                step=np.hypot(dy[y]*(y-a),dx[y]*(x-b))
                dz=step*.5*(resist.flat[i]+resist.flat[j])
                if adapt:
                    dz=max(dz,.8*(target.flat[j]-target.flat[i])+.105*(target.flat[j]-z))
                t=max(z+dz,lower.flat[j])
                if t<v.flat[j]:
                    v.flat[j]=t;heappush(q,(t,j))
    return v
zero=np.zeros(shape)
branch=(groups==37)&(dist>6)&~basin
# Follow the connected stroke, without fixing its entire width as bed.
v=march(groups==37,trunk,bed,.08+.03*np.tanh(rng),sy,sx,broad,zero,True)
branch&=np.isfinite(v)
# Ignore isolated paint when shaping, retain evidence of the coverage.
guide2=np.where(trunk,bed,v)
support=(trunk|branch)&~basin
ds,idx=nd.distance_transform_edt(~support,sampling=geo,return_indices=True)
val=guide2[tuple(idx)]
# Blend lateral bed changes before extrusion to avoid nearest-cell ridges.
for sig in (1.5,4,10,24):
    val=val+(nd.gaussian_filter(val,sig)-val)*smooth(ds/(sig*geo.mean()))
spread=60+22*np.tanh(grain)
a=smooth(ds/spread)
apron=val+ds*(2.2+1.15*np.tanh(rng))+.14*ds*np.maximum(val-400,0)**.55
terrain=(1-a)*apron+a*broad
terrain=np.maximum(terrain,val+np.maximum(val-400,0)*.10*smooth(ds/24)-a*3500)
target=base*(1-weight)+weight*terrain
# Ridge separates exterior from inner wall. No constant threshold wall.
crest=plain+300+24*np.tanh(grain)+10*np.tanh(rng)
notches=nd.distance_transform_edt(~(edge&trunk),sampling=geo)
target[edge]=np.maximum(target[edge],(crest-52*np.exp(-notches/11))[edge])
bound=nd.maximum_filter(np.where(trunk,bed,-1e6),3)
minimum=np.maximum(0,bound+3.)
minimum[edge]=np.maximum(minimum[edge],target[edge])
target=np.maximum(minimum,target)
target[fixed_other|frame]=base[fixed_other|frame]
target[trunk]=bed[trunk]
fixed=fixed_other|frame|trunk
outside=march(~basin,fixed&~basin,target,.025+.07*(1+np.tanh(grain)),sy,sx,target,minimum,True)
# No fixed floor polylines. Variable substrate integrated along the route to all four windows.
travel=march(basin&~toe,sil,zero,np.exp(.82*rng+.46*grain),sy,sx,zero,zero,False)
inner=-276+51*(1-np.exp(-travel/510))
for k,zend in zip(['Sil Noxa','Sil Inferma','Sil Eterna','Sil Arctinis'],[-2500,-2260,-3630,-2180]):inner[windows[k]]=zend
inner[toe]=-230
z=np.where(basin,inner,outside)
assert np.isfinite(z).all()
np.savez_compressed(out/'input.npz',height=z,seed=fixed,raw=target,weight=weight,sil=sil,crest=edge,geology=grain)
report=dict(support=int(branch.sum()),old_rim_outside=int((old&~basin).sum()),other_overlap=int((fixed_other&trunk).sum()),gates=int((edge&trunk).sum()),min_other_crest=float(z[edge&~trunk].min()),max_m=float(z.max()),correction_p95=float(np.percentile(abs(z-target)[~basin],95)),lift10=int(((z-target>10)&~basin).sum()),toe_neighbor_min=[float(nd.minimum_filter(z,3)[tuple(paths[k+'Floor'][0]-box)]) for k in sites])
save('initial.json',report)
