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

# Test whether the old DEM across the retired perimeter is creating enclosed
# ramps. Compare absolutely no DEM imports with a guide using only spatial
# support of uplands rather than old absolute elevations.
support_m=nd.gaussian_filter(np.maximum(uplift,0),15)
context=nd.gaussian_filter(np.maximum(base-330,0),9)
high=nd.gaussian_filter(np.where(trunk,bed,0),10)/np.maximum(0.0002,nd.gaussian_filter(trunk.astype(float),10))
amplitude=nd.gaussian_filter(np.maximum(high-400,0),9)*np.exp(-np.square(ds/170))
relief=plain+(7+grain*4)*rng+12*grain+300*(1-smooth((d-5)/(80+28*np.tanh(grain))))
@njit
def condition(z,seed,basin):
    h,w=z.shape
    a=z.copy()
    seen=seed.copy()
    q=[(0.,np.int64(0))]
    heappop(q)
    for i in np.flatnonzero(seed):heappush(q,(a.flat[i],i))
    while q:
        v,i=heappop(q)
        y,x=divmod(i,w)
        for u in range(max(0,y-1),min(h,y+2)):
            for t in range(max(0,x-1),min(w,x+2)):
                j=u*w+t
                if seen.flat[j] or basin.flat[j]!=basin.flat[i]:continue
                seen.flat[j]=True
                a.flat[j]=max(a.flat[j],v+.01)
                heappush(q,(a.flat[j],j))
    return a
# For comparison, split height corrections between lows and their
# downstream obstructions. A strictly descending parent can carry the
# lower half of the correction through an editable sill.
@njit
def balance(z,upper,seed,basin):
    h,w=z.shape
    v=upper.copy()
    floor=z.copy()
    order=np.argsort(upper.ravel())
    parent=np.full(z.size,-1,np.int64)
    for i in order:
        if seed.flat[i]:continue
        y,x=divmod(i,w);a=1e10
        for u in range(y-1,y+2):
            for t in range(x-1,x+2):
                j=u*w+t
                if basin.flat[i]!=basin.flat[j] or upper.flat[j]>=upper.flat[i]:continue
                if floor.flat[j]<a:parent[i]=j;a=floor.flat[j]
        if parent[i]<0:raise ValueError("no descending parent")
        floor.flat[i]=max(a+.005,z.flat[i]-max(3.,.08*abs(z.flat[i])))
        v.flat[i]=max(floor.flat[i],.5*(z.flat[i]+upper.flat[i]))
    for i in order[::-1]:
        j=parent[i]
        if j>=0 and not seed.flat[j]:v.flat[j]=min(v.flat[j],v.flat[i]-.003)
    return v


with np.load(D/'relief_r1/out/input.npz') as f:original=f['height'];fixed=f['seed']
core=np.zeros(shape,bool);core[80:830,100:960]=True
seed=fixed|basin

# Reconstruct the exterior without accepting the old rim or old heights
# as elevations. Keep a continuous fall toward the surrounding tributaries.
live=(margin>0)&~frame
# Old absolute heights are allowed to inform mountain scale only.
mountain=nd.gaussian_filter(np.maximum(guide-820,0),4)*smooth((d-85)/120)
relief0=relief+(amplitude+.58*mountain)*(1+(.14*grain+.11*rng)*smooth(ds/50))
# Broaden flanks on high approaches without raising stream beds.
shoulder=val+ds*(5+2.3*np.tanh(rng)+.27*np.sqrt(np.maximum(val-300,0)))
transition=smooth(ds/(105+23*np.tanh(grain)))
landform=transition*relief0+(1-transition)*shoulder
# Without this envelope, channels can become fences above neighboring lows.
landform=np.maximum(landform,val-25*ds)
taper=smooth(nd.distance_transform_edt(~frame,sampling=geo)/150)*smooth(margin/80)
# Restore large-scale context around the other networks while removing old circles.
context_weight=taper*smooth((np.minimum(d,dist)-115)/170)
landform+=context_weight*np.maximum(0,nd.gaussian_filter(base,6)-landform)*.43
trial=landform*taper+base*(1-taper)
with np.load(D/'relief_r1/out/input.npz') as f:initial=f['raw']
# Keep legacy high blocks out of adjacent depressions. Use relief from
# independent highland support only where the guide already rises.
parent=np.load(D/'guide_r1/out/without.npy')
target=parent+np.clip(trial-parent,-90,180)*smooth((parent-355)/450)
target+=np.maximum(0,shoulder-parent)*(1-smooth(ds/50))*.64
target=nd.gaussian_filter(target,1.5)*.35+target*.65
target[basin]=parent[basin]
crest=plain+300+24*np.tanh(grain)+10*np.tanh(rng)
bound=nd.maximum_filter(np.where(trunk,bed,-1e6),3)
minimum=np.maximum(0,bound+2.)
target=np.maximum(minimum,target)
target[fixed_other|frame]=base[fixed_other|frame]
target[trunk]=bed[trunk]
raw=np.where(basin,original,target)
wall=edge&~trunk
assert not (wall&fixed).any()
# The thresholded blue ink can leave enclosed exterior pixels inside
# the gray boundary. Keep the original mask, treating isolated specks
# surrounded by inner wall as local rim runoff, not exterior basins.
outward=nd.binary_propagation((frame|fixed)&~(wall|basin),structure=hood,mask=~(wall|basin))
speck=~(wall|basin|outward)
save('specks.json',dict(n=int(speck.sum()),sample=(np.argwhere(speck)[:10]+box).tolist()))
assert speck.sum()<100
wall|=speck
# Exclude rim cells as potential drainage roots during construction.
mask=basin|wall
raw[wall]=crest[wall]
temp=raw.copy()
temp[wall]=10000
src=seed|wall
high=condition(temp,src,mask)
low=balance(temp,high,src,mask)
low[~src]=np.maximum(low[~src],minimum[~src])
z=condition(low,src,mask)
# Sample actual heights across the divide. No routing mask during erosion.
outer=~(basin|wall|edge)
adj=nd.maximum_filter(np.where(outer,z,-1e5),3)
z[wall]=np.maximum(crest[wall],adj[wall]+1)
metrics={}
for name,m in [('core',core&outer),('wall',wall),('outer',outer)]:
    v=(z-raw)[m]
    metrics[name]=[float(np.percentile(abs(v),95)),float(v.max()),float(v.min()),int((v>10).sum()),float(z[m].max())]
save('metrics.json',metrics)
assert z.max()<10000
np.save(out/'restored.npy',z)
