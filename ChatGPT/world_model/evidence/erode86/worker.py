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
# The previous height imports carry an obsolete circular wall beyond
# class 10. Replace the surrounding lowland guide, preserving uplands,
# current support, grades and boundary controls independently.
outside=nd.distance_transform_edt(~old,sampling=geo)
clean=(1-smooth((outside-185)/190))*smooth((d-70)/65)*smooth(margin/75)*smooth((dist-35)/100)
clean*=1-smooth((mountain-20)/260)
lowland=plain+12*grain+9*rng+25*nd.gaussian_filter(grain,12)
target=target*(1-clean)+lowland*clean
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

from cearoi_erosion_v4 import incise_implicit
with np.load(D/'relief_r1/out/input.npz') as f:
    fixed=f['seed'];weight=f['weight'];sil=f['sil'];geology=f['geology'];original=f['height']
balanced=np.load(D/'compare_r1/out/balanced.npy')
lat,lon=latlon(ry,rx)
lat=lat.reshape(shape);lon=lon.reshape(shape)
def length(a,b):
    return metric.gc_km(lat,lon,np.roll(lat,(-a,-b),(0,1)),np.roll(lon,(-a,-b),(0,1)))
dy2=length(1,0);dx2=length(0,1)
dy2[-1]=dy2[-2];dx2[:,-1]=dx2[:,-2]
cross=length(1,1)
cos=(cross**2-dy2**2-dx2**2)/(2*dy2*dx2)
cos[-1]=0;cos[:,-1]=0
area=dy2*dx2*np.sqrt(1-np.clip(cos,-.999,.999)**2)
delta=np.array([(a,b) for a in [-1,0,1] for b in [-1,0,1] if a or b])
L=np.stack([length(a,b).ravel()*1e3 for a,b in delta],axis=1)
stop=frame|np.isin(body[crop],[1,2,3,4,5,6,7,8])|sil
# At each of the three exits keep the illustrated bridge, including
# the east intermediate sample. Elsewhere choose from actual grades.
flat=lambda p:np.ravel_multi_index(tuple((p-box).T),shape)
pair=[]
for k in sites:
    ids=flat(np.array(bridges[k]))
    pair.extend(zip(ids[:-1],ids[1:]))
split=int(flat(paths['West'][0]))
west=int(flat(paths['West'][1]))
ocean=int(flat(paths['sea'][1]))
@njit
def receivers(z,stop,delta,L):
    n=z.size;w=z.shape[1]
    r=np.full(n,-1,np.int64);dist=np.ones(n)
    for i in range(n):
        if stop.flat[i]:continue
        m=0.
        for a in range(8):
            j=i+delta[a,0]*w+delta[a,1]
            slope=(z.flat[i]-z.flat[j])/L[i,a]
            if slope>m:
                r[i]=j;dist[i]=L[i,a];m=slope
    return r,dist
def route(z):
    r,lengths=receivers(z,stop,delta,L)
    for i,j in pair+[(split,ocean)]:
        assert z.flat[i]>z.flat[j]
        r[i]=j
    assert z.flat[split]>z.flat[west]
    return r,lengths
@njit
def transport(order,r,flux,s,w,f):
    for i in order[::-1]:
        if i==s:
            flux[w]+=flux[i]*f
            flux[r[i]]+=flux[i]*(1-f)
        elif r[i]>=0:flux[r[i]]+=flux[i]
@njit
def sediment(order,r,z,flux,area,length,locked,acc,s,w,f):
    mind=np.full(z.size,np.inf)
    dep=0.
    for i in order[::-1]:
        j=r[i]
        if j<0:continue
        sl=(z[i]-z[j])/length[i]
        if sl<.004 and not locked[i]:
            supply=max(0.,flux[i]-3.*np.sqrt(acc[i])*sl)
            add=max(0.,min(.32*supply/area[i],.25*(z[i]-z[j]),mind[i]-z[i]-.00001))
            z[i]+=add;dep+=add*area[i];flux[i]-=add*area[i]
        if i==s:
            flux[w]+=flux[i]*f
            flux[j]+=flux[i]*(1-f)
            mind[w]=min(mind[w],z[i])
        else:flux[j]+=flux[i]
        mind[j]=min(mind[j],z[i])
    return dep

# One distinct junction record with compulsory incoming links where
# different branches occupy adjacent cells. No assumption of two D8 receivers.
incoming=flat(paths['upstream'])
arms=np.zeros(shape,bool)
for k in ('West','sea'):arms.flat[flat(paths[k][1:])]=True
near=nd.binary_dilation(arms,hood,iterations=2)
pair.extend((i,j) for i,j in zip(incoming[:-1],incoming[1:]) if near.flat[i])
with (S/'flow_r1/out/run.csv').open() as handle:
    selected=[row for row in csv.DictReader(handle) if row['case']=='trial' and float(row['inflow'])==100 and float(row['west_minus_sea_bed_m'])==0]
assert len(selected)==1
fraction=float(selected[0]['west_share'])
assert 0<fraction<1 and abs(100*fraction-float(selected[0]['west']))<1e-8
pilot=np.load(out/'restored.npy')
locked=fixed|sil|edge
# Modulate the response away from the fixed controls. Area is a runoff proxy.
cell=area.ravel()
rock=(1+.35*np.tanh(geology))
start_z=pilot.copy()
# Keep all unrelated traces at their baseline heights. Route their
# externally confined drainage through the previous downstream corridor.
anchor=(fixed&~trunk&~frame&~stop)
baseq,_=receivers(base,stop,delta,L)
pts=np.flatnonzero(anchor)
bad0=np.flatnonzero(anchor.ravel()&(receivers(pilot,stop,delta,L)[0]<0))
for i in bad0:
    t=i
    while baseq[t]>=0:
        j=baseq[t]
        if pilot.flat[j]<pilot.flat[t]:break
        if locked.flat[j]:break
        pilot.flat[j]=base.flat[j]
        t=j
# The four enclosed mask samples are inner-wall runoff.
for i,j in read(D/'divide_r2/out/specks.json')['sample']:
    pt=(i-box[0],j-box[1])
    pilot[pt]=max(pilot[pt],nd.minimum_filter(pilot,3)[pt]+5.)
assert np.array_equal(pilot[fixed],start_z[fixed])
start_z=pilot.copy()
bank=nd.maximum_filter(np.where(trunk,bed,-1e6),size=3)
lower=np.where(basin,-279.9,np.maximum(.001,bank+.15))
lower[locked]=-1e6
# Keep first order valley sides adjacent to the ink above the channel.
K=np.where(basin,2.2,7.5)*weight*rock
K[locked]=0
# No coarse sediment deposition above the outer crest.
K[nd.binary_dilation(edge,hood)]=0
K[nd.binary_dilation(sil,hood)]=0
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

# Protect the divide against deposition crossing a one-cell crest.
nobank=nd.binary_dilation(edge,hood)&~basin
deplock=locked|nobank
@njit
def uphold(order,rec,heights,prior):
    for i in order:
        j=rec[i]
        if j>=0 and heights[i]<=heights[j]:
            heights[i]=min(prior[i],heights[j]+.0001)
def run(z,cycles,f):
    z=z.copy()
    logs=[]
    for iteration in range(cycles+1):
        rec,l=route(z)
        pits=(rec<0)&~stop.ravel()
        if pits.any():
            bad=np.argwhere(pits.reshape(shape))
            save('pit_'+str(iteration)+'.json',[[int(i),int(j),float(z[i,j]),bool(locked[i,j]),bool(nobank[i,j]),int(groups[i,j])] for i,j in bad[:30]])
            # Local strictification in the test data only. Abort on any
            # changed river height or if this is a large landscape change.
            check=condition(z,stop|locked,np.zeros_like(stop))
            diff=check-z
            save('adjust_'+str(iteration)+'.json',dict(max=float(diff.max()),n=int((diff>0).sum()),locked=int((locked&(diff>0)).sum()),volume=float((diff*area).sum())))
            assert not (trunk&(diff>0)).any() and diff.max()<60
            z=check
            rec,l=route(z)
            assert not ((rec<0)&~stop.ravel()).any()
        order=np.argsort(z.ravel())
        acc=cell.copy()
        transport(order,rec,acc,split,west,f)
        residual=acc[rec<0].sum()-cell.sum()
        assert acc.min()>0 and abs(residual)<.001 and np.all(z.ravel()[rec>=0]>z.ravel()[rec[rec>=0]])
        row=dict(n=iteration,water_error_km2=float(residual),split_km2=float(acc[split]),west_km2=float(acc[west]),sea_km2=float(acc[ocean]),pits=int(((rec<0)&~stop.ravel()).sum()))
        logs.append(row)
        if iteration==0:
            np.save(out/'area_before.npy',acc.reshape(shape))
            initial=rec.copy()
        if iteration==cycles:break
        before=z.copy()
        incise_implicit(order,rec,z.ravel(),acc,l,locked.ravel(),K.ravel(),.45,1.)
        np.maximum(z,lower,out=z,where=~locked)
        # Uphold the actual downhill edge even if its receiver was
        # prevented from incising by a bank bound.
        uphold(order,rec,z.ravel(),before.ravel())
        # Cells with no available lower slope margin keep their pre-step heights.
        np.minimum(z,before,out=z)
        eroded=(before-z).ravel()*cell
        flux=eroded.copy()
        dep=sediment(order,rec,z.ravel(),flux,cell,l,deplock.ravel(),acc,split,west,f)
        loss=eroded.sum()-dep-flux[rec<0].sum()
        assert flux.min()>=0 and abs(loss)<1e-4
        row.update(eroded=float(eroded.sum()),deposited=float(dep),sediment_error=float(loss),split_load=float(flux[split]),west_load=float(f*flux[split]))
    assert np.array_equal(z[locked],start_z[locked])
    save('cycles.json',logs)
    np.savez_compressed(out/'terrain.npz',height=z,mask=basin,control=locked,origin_yx=box,west_fraction=f,area=acc.reshape(shape),receiver=rec.reshape(shape),pairs=np.array(pair),split=split,west=west,sea=ocean)
    save('result.json',dict(changed=int((rec!=initial).sum()),max_cut=float((start_z-z).max()),max_rise=float((z-start_z).max()),pits=logs[-1]['pits'],junction=len(pair),west_fraction=f))
run(pilot,10,fraction)

from PIL import ImageDraw,ImageFont
import importlib.util
src=out
with np.load(src/'terrain.npz') as f:
    z=f['height'];pairs=f['pairs'];split=int(f['split']);west=int(f['west']);ocean=int(f['sea']);acc=f['area'];q=f['receiver'].ravel();locked=f['control'];assert np.array_equal(f['mask'],basin)
pilot=np.load(out/'restored.npy')
assert np.array_equal(z[locked],pilot[locked]) and acc.min()>0
sil=np.zeros(shape,bool)
for p in windows.values():sil[p]=True
stop=frame|np.isin(body[crop],[1,2,3,4,5,6,7,8])|sil
lat,lon=latlon(ry,rx)
lat=lat.reshape(shape);lon=lon.reshape(shape)
def reroute(z):
    ids=np.arange(z.size).reshape(shape)
    r=np.full(shape,-1,int)
    best=np.zeros(shape)
    for a in [-1,0,1]:
        for b in [-1,0,1]:
            if not (a or b):continue
            step=lambda f:np.roll(f,(-a,-b),(0,1))
            slope=(z-step(z))/(1000*metric.gc_km(lat,lon,step(lat),step(lon)))
            win=slope>best
            r[win]=step(ids)[win];best[win]=slope[win]
    r[stop]=-1
    return r.ravel()
raw=reroute(z)
flat=lambda p:np.ravel_multi_index(tuple((p-box).T),shape)
r=raw.copy();r[pairs[:,0]]=pairs[:,1];r[split]=ocean
assert np.array_equal(r,q)
def trace(t,r):
    seq=[t]
    while r[t]>=0:
        assert z.flat[t]>z.flat[r[t]]
        t=r[t];seq.append(t)
    return np.array(seq)
old={}
with np.load(S/'grade_r2/out/terrain.npz') as f:oldz=f['elevation']
core=np.s_[80:830,100:960]
ans=dict(pits=int(((raw<0)&~stop.ravel()).sum()),overrides=int((raw!=q).sum()),paths={},separate={},raw_upstream_split=bool(split in trace(flat(paths['upstream'][0]),raw)))
routes={}
for k in ['upstream','sea']+sites:
    a=flat(paths[k]);seq=trace(a[0] if k!='West' else west,q)
    hits=np.isin(a,seq)
    end=np.unravel_index(seq[-1],shape)
    dest=next((name for name,p in windows.items() if p==end),'sea' if sea[end] else 'other')
    ans['paths'][k]=dict(hit=bool(hits[-1]),missed=int((~hits).sum()),to=dest,steps=len(seq),raw_hit=bool(a[-1] in trace(a[0] if k!='West' else west,raw)))
    if k in sites and hits[-1]:
        tail=seq[np.where(seq==a[-1])[0][0]:]
        toeid=flat(paths[k+'Floor'][0])
        ans['paths'][k]['toe']=bool(toeid in tail)
        if toeid in tail:
            route=tail[np.where(tail==toeid)[0][0]:]
            routes[k]=(np.array(np.unravel_index(route,shape)).T+box).tolist()
    if k=='upstream':seq=seq[:np.where(seq==split)[0][0]+1] if split in seq else seq
    old[k]=seq
save('routes.json',routes)
def ends(r):
    t=np.where(r<0,np.arange(r.size),r)
    for it in range(23):t=t[t]
    return t
w=ends(q)
ans['floor_sinks']={k:int(np.sum((w==np.ravel_multi_index(v,shape))&basin.ravel())) for k,v in windows.items()}
# Count exterior leakage separately from the wall's own immediate drainage.
cross=(~basin.ravel())&(q>=0)&basin.ravel()[q]
cut=q.copy();cut[cross]=-1
donor=ends(cut)
nongate=cross&~trunk.ravel()
ans['rim']=dict(cross=int(cross.sum()),other_donors=int(((~basin&~edge).ravel()&nongate[donor]).sum()),max_rim_catchment=int(np.max(np.bincount(donor,minlength=z.size)[nongate])))
ans['other_cross_details']=[(int(i),int(j),int(np.bincount(donor,minlength=z.size)[i*shape[1]+j])) for i,j in np.argwhere(nongate.reshape(shape)&(np.bincount(donor,minlength=z.size).reshape(shape)>1))[:12]]
speck=np.zeros(shape,bool)
speck[tuple((np.array(read(D/'divide_r2/out/specks.json')['sample'])-box).T)]=True
ans['rim']['external_excluding_enclosed_wall']=int(((~basin&~edge&~speck).ravel()&nongate[donor]).sum())
ans['split_matches']=bool(q[split]==ocean and z.flat[split]>z.flat[west] and np.array_equal(flat(paths['West'][1:]),old['West'][:len(paths['West'])-1]))
assert ans['split_matches'] and not ans['rim']['external_excluding_enclosed_wall']
save('audit.json',ans)

def light(a):
    u,v=np.gradient(a,geo[0]*1000,geo[1]*1000)
    return np.clip((.65+.59*v-.48*u)/np.sqrt(1+u*u+v*v),0,1)
def shaded(a):
    b=light(a)
    exposure=np.clip(.34+b+2.5*(b-nd.gaussian_filter(b,5)),.27,1.32)
    out=np.stack([exposure*np.interp(a,[-300,-210,200,550,950,2600,3850],c) for c in ([94,133,173,181,174,158,231],[114,147,180,158,139,150,226],[122,141,139,121,117,146,218])],axis=2).clip(0,255).astype('u1')
    return Image.fromarray(out)
def metrics(a):
    b=light(a)
    # physical cross-sections perpendicular to major drawn approaches
    depth=[]
    for k in sites:
        p=paths[k]-box-[80,100]
        for i in range(4,len(p)-4):
            t=(p[i+3]-p[i-3])*geo
            d=np.round(18*np.array([t[1],-t[0]])/np.linalg.norm(t)/geo).astype(int)
            depth.append(.5*(a[tuple(p[i]+d)]+a[tuple(p[i]-d)])-a[tuple(p[i])])
    return dict(depth_m=float(np.median(depth)),brightness=float((b-nd.gaussian_filter(b,4)).std()))
def straight(paths):
    stats=[]
    for p in paths:
        a=np.diff(p,axis=0)
        pts=np.r_[0,np.where(np.any(np.diff(a,axis=0)!=0,axis=1))[0]+1,len(a)]
        stats.extend(np.linalg.norm(np.diff(p[pts],axis=0)*geo,axis=1)*1000)
    return dict(straight=int((np.array(stats)>30000).sum()),longest_m=float(max(stats)))
before=metrics(oldz);after=metrics(z[core]);control=metrics(pilot[core])
before.update(straight([paths[k+'Floor'] for k in sites]))
if routes:after.update(straight([np.array(p) for p in routes.values()]))
sys.path.insert(0,str(E/'flow74'))
import upstream
flags=upstream.check(before,after,matched_depth_change=after['depth_m']-before['depth_m'],ancestry={'inherited':int(trunk.sum())},coverage=None,protected=all(x['hit'] for x in ans['paths'].values()),holdout=False)
save('review.json',dict(before=before,pre=control,after=after,flags=flags))
def plot(im,offset,lines):
    d=ImageDraw.Draw(im)
    for k,p in lines.items():
        d.line([(int(x),int(y)) for y,x in p-offset],fill='#18496a',width=2)
    for k in sites:
        y,x=paths[k][-1]-offset
        d.ellipse((x-5,y-5,x+5,y+5),fill='white',outline='#163e57',width=2)
        d.text((x+9,y+6),k,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16),fill='#153951',stroke_width=2,stroke_fill='white')
    return im
im=shaded(z)
im.save(out/'height.png')
plot(im,box,{k:np.array(np.unravel_index(v,shape)).T+box for k,v in old.items()}).save(out/'basins.png')
pic=Image.new('RGB',(1770,840),'#faf9f3')
draw=ImageDraw.Draw(pic)
for i,(a,label,ls) in enumerate([(oldz,'Earlier prescribed paths',paths),(z[core],'Eroded regional terrain',{k:np.array(np.unravel_index(v,shape)).T+box for k,v in old.items()})]):
    x=18+875*i
    draw.text((x,20),label,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25),fill='#193942')
    pic.paste(plot(shaded(a),box+[80,100],ls),(x,68))
pic.save(out/'compare.png')

from scipy.interpolate import PchipInterpolator
with np.load(out/'terrain.npz') as f:reg=f['height'];q=f['receiver'].ravel()
for k in sites:
    start=paths[k+'Floor'][0]-box
    p=np.ravel_multi_index(tuple(start),shape)
    arr=[p]
    while q[p]>=0:
        p=q[p];arr.append(p)
    pts=np.array(np.unravel_index(arr,shape)).T
    assert tuple(pts[-1]) in windows.values()
    paths[k+'Floor']=pts+box
    prof[k+'Floor']=np.c_[chain(pts+box-origin),reg.flat[arr]]
def render(z,spacing):
    u,v=np.gradient(z,spacing)
    s=(.67+.58*v-.47*u)/np.sqrt(1+u*u+v*v)
    s=np.clip(.4+.89*s+.22*(s-nd.gaussian_filter(s,6)),.2,1.4)
    return Image.fromarray(np.stack([np.interp(z,[-300,-100,250,500,680,1300,3300],c)*s for c in ([98,138,175,186,192,181,232],[115,143,176,166,155,143,227],[119,133,135,122,113,121,215])],axis=2).clip(0,255).astype('u1'))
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
        floor.flat[i]=max(a+.005,z.flat[i]-max(3.,.08*abs(z.flat[i])))
        v.flat[i]=max(floor.flat[i],.5*(z.flat[i]+upper.flat[i]))
    for i in order[::-1]:
        j=parent[i]
        if j>=0 and not seed.flat[j]:v.flat[j]=min(v.flat[j],v.flat[i]-.003)
    return v
summary={}
for ix,k in enumerate(sites):
    lip=paths[k][-1]
    ly=lip[0]-Y0
    sc=np.array([dy[ly],dx[ly]])
    unit=.08;N=801;c=N//2
    y,x=np.mgrid[-c:c+1,-c:c+1]*unit
    r0=lip-box
    coords=np.array([r0[0]+y/sc[0],r0[1]+x/sc[1]])
    coarse=nd.map_coordinates(reg,coords,order=1)
    feather=smooth((32-np.maximum(abs(x),abs(y)))/7)
    # Interpolate the signed distance to the corrected edge.
    sdf=nd.distance_transform_edt(~basin,sampling=sc)-nd.distance_transform_edt(basin,sampling=sc)
    sd=nd.map_coordinates(nd.gaussian_filter(sdf,.62),coords,order=3)
    n=noise(x.shape,850+ix,[(30,.75),(12,.4),(5,.2),(2,.1),(1,.045)])
    f=noise(x.shape,580+ix,[(24,.65),(10,.42),(4,.22),(1,.09)])
    # Curved face, broad outer shoulder, alternating resistant bands.
    t=sd+.45*n
    plain=g[k]['plain']; rim=g[k]['rim']
    high=rim+44*n+16*f-125*smooth(t/25)
    base=-249+18*np.tanh(n+f)
    wall=smooth((t+2.8)/5.6)
    # Link long-wave shoulder and floor changes to this regional solve.
    high+=.65*(coarse-high)*smooth((sd-3)/12)
    base+=.80*(coarse-base)*smooth((-sd-3)/10)
    raw=base+(high-base)*(.58*wall+.28*smooth((t+.55)/1.1)+.14*smooth((t+2.3)/.52))
    # One connected, arc-length sampled path through the bridge.
    p=np.vstack([paths[k],paths[k+'Floor']])
    s=chain(p-origin);s-=s[len(paths[k])-1]
    gap=s[len(paths[k])]
    loc=(p-lip)*sc
    sy=PchipInterpolator(s,loc[:,0]);sx=PchipInterpolator(s,loc[:,1])
    tt=np.unique(np.r_[np.arange(-62,60,.018),0.,gap])
    line=np.c_[sy(tt),sx(tt)]
    # Round stair steps in the source without moving the two anchors.
    rawline=line.copy()
    line=nd.gaussian_filter1d(line,175,axis=0,mode='nearest')
    sw=tt[:,None]
    line+=np.column_stack((.48*np.sin(.45*tt+ix)+.25*np.sin(1.04*tt),.72*np.sin(.54*tt)+.25*np.sin(1.25*tt+ix)))*smooth(np.abs(sw)/10)
    delta=rawline-line
    for j in range(2):
        line[:,j]+=np.interp(tt,[-60,-14,0,gap,gap+12,59],[0,0,delta[tt==0,j][0],delta[tt==gap,j][0],0,0])
    ids=np.rint(line/unit).astype(int)+c
    keep=((ids>=0)&(ids<N)).all(1)
    ids,tt=ids[keep],tt[keep]
    # Remove duplicate visits and any short loops at raster bends.
    pos={};seq=[]
    for j,q in enumerate(map(tuple,ids)):
        if q in pos:
            m=pos[q]
            while len(seq)>m+1:del pos[tuple(ids[seq.pop()])]
            if min(abs(tt[j]),abs(tt[j]-gap))<min(abs(tt[seq[m]]),abs(tt[seq[m]]-gap)):seq[m]=j
        else:pos[q]=len(seq);seq.append(j)
    ids=ids[seq];tt=tt[seq]
    assert (np.max(np.abs(np.diff(ids,axis=0)),axis=1)==1).all()
    top=values(k)[-1]
    u=np.clip(tt/gap,0,1)
    frac=.12*u+.58*smooth((u-.09)/.13)+.19*smooth((u-.39)/.09)+.11*smooth((u-.66)/.18)
    h=top-(top+230)*frac
    for cond,key,shift in [(tt<0,k,s[0]),(tt>gap,k+'Floor',gap)]:
        h[cond]=np.interp(tt[cond]-shift,*prof[key].T)
    assert np.all(np.diff(h)<0) and 0 in tt and gap in tt
    track=np.zeros(x.shape,bool);track[tuple(ids.T)]=True
    zbed=np.zeros_like(x);zbed[tuple(ids.T)]=h
    d,near=nd.distance_transform_edt(~track,sampling=unit,return_indices=True)
    nearbed=zbed[tuple(near)]
    # Diffuse the cross-section reference over a scale proportional
    # to channel distance instead of copying nearest station steps.
    for sig in [1.2,3,7,14]:
        a=smooth(d/(sig*unit))
        nearbed+=a*(nd.gaussian_filter(nearbed,sig)-nearbed)
    width=(2.3+.8*np.tanh(n)+.45*np.tanh(f))*(1+.5*smooth((sd+5)/12))
    side=nearbed+np.maximum(.35,(9*np.sqrt(d)+d*(35+8*n))*smooth((sd+4)/6)+.7*d)
    w=smooth(d/width)
    cross=raw*w+(1-w)*side
    cross=nd.gaussian_filter(cross,1.7)
    cross=np.maximum(cross,nearbed+(2+18*d)*(1-w)-1200*w)
    # Continue the same subgrid channel through the regional sampling
    # interface. Save the corrected boundary explicitly for neighbors.
    taper=smooth(d/2.8)
    boundary=cross*(1-taper)+coarse*taper
    z=boundary+feather*(cross-boundary)
    margin=nd.maximum_filter(np.where(track,zbed,-1e4),3)
    z=np.where(~track,np.maximum(z,margin+.35),z)
    boundary=np.where(~track,np.maximum(boundary,margin+.35),zbed)
    z[tuple(ids.T)]=h
    # Preserve bed, open edges and inlet controls while draining adjacent cells.
    locked=track.copy()
    locked[[0,-1]]=True;locked[:,[0,-1]]=True
    before=z.copy()
    dummy=np.zeros_like(locked)
    upper=condition(z,locked,dummy)
    z=condition(balance(z,upper,locked,dummy),locked,dummy)
    z=np.where(~track,np.maximum(z,margin+.35),z)
    z=condition(z,locked,dummy)
    np.savez_compressed(out/(k+'.npz'),height=z,center=lip,unit_km=unit,path=ids,station=tt,bed=h,base=coarse,interface=boundary)
    assert abs(z[c,c]-top)<1e-7
    render(z,unit*1000).save(out/(k+'.png'))
    summary[k]=dict(raised=float((z-before).max()),cut=float((before-z).max()),samples=len(ids),gap=gap,drop=top+230,lip=float(z[c,c]),edge_error=float(np.max(abs((z-boundary)[feather==0]))),min=float(z.min()),max=float(z.max()))
save('patches.json',summary)

stats={}
for k in sites:
    with np.load(out/(k+'.npz')) as f:
        z=f['height'];p=f['path'];unit=float(f['unit_km']);lip=f['center']
    sc=np.array([dy[lip[0]-Y0],dx[lip[0]-Y0]])
    n=len(z);r=150;size=n+2*r
    y,x=np.indices((size,size))-size//2
    coords=np.array([(lip-box)[0]+y*unit/sc[0],(lip-box)[1]+x*unit/sc[1]])
    parent=nd.map_coordinates(reg,coords,order=1)
    idx=np.s_[r:-r,r:-r]
    a=np.clip(y+n//2,0,n-1);b=np.clip(x+n//2,0,n-1)
    residual=z-parent[idx]
    d=np.hypot(y+n//2-a,x+n//2-b)
    correction=residual[a,b]*(1-smooth(d/r))
    # Striping from prolonging a single edge sample is reduced with distance.
    for sig in (1,3,8,16):
        correction+=smooth(d/(sig*4))*(nd.gaussian_filter(correction,sig)-correction)
    full=parent+correction*(1-smooth((d-r*.7)/(r*.3)))
    full[idx]=z
    # Extend the fixed channel to a lower regional boundary station.
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    fixed=np.zeros_like(full,bool)
    track=p+r
    fixed[tuple(track.T)]=True
    outcell=tuple(track[-1])
    target=full[outcell]
    openmask=d>0
    openmask[outcell]=True
    ii=np.flatnonzero(openmask)
    edges=[]
    for st in (size,1,size+1,size-1):
        a=ii[(ii+st<full.size)]
        if st!=size:a=a[abs((a%size)-((a+st)%size))==1]
        a=a[openmask.flat[a+st]]
        edges.append(np.array([a,a+st]))
    a,b=np.hstack(edges)
    boundary=np.zeros_like(fixed);boundary[[0,-1]]=True;boundary[:,[0,-1]]=True
    outside=boundary.ravel()
    cost=(1+np.abs(full.flat[a]-target)+np.abs(full.flat[b]-target))
    cost*=np.where(((b-a)==size)|((b-a)==1),1.,np.sqrt(2.))
    forward=~outside[a];back=~outside[b]
    G=csr_matrix((np.r_[cost[forward],cost[back]],(np.r_[a[forward],b[back]],np.r_[b[forward],a[back]])),shape=(full.size,full.size))
    dc,pred=dijkstra(G,indices=np.ravel_multi_index(outcell,full.shape),directed=True,return_predecessors=True)
    outer=np.zeros_like(fixed);outer[[0,-1]]=True;outer[:,[0,-1]]=True
    j=np.argmin(np.where((outer&(full<target-.05)).ravel(),dc,np.inf))
    assert np.isfinite(dc[j])
    seq=[j]
    while pred[seq[-1]]>=0:seq.append(pred[seq[-1]])
    seq=np.array(seq[::-1])
    # Boundary nodes must be endpoints, never intermediate stations.
    if outer.flat[seq[1:-1]].any():
        raise ValueError('path crosses open frame early')
    saved=full.copy()
    full.flat[seq]=np.linspace(target,full.flat[seq[-1]],len(seq))
    fixed.flat[seq]=True
    channel=fixed.copy()
    # Ensure the valley holds the water through the overlap.
    bank=nd.maximum_filter(np.where(channel,full,-1e6),3)+.1
    edit=~(outer|channel)
    full[edit]=np.maximum(full[edit],bank[edit])
    fixed[[0,-1]]=True;fixed[:,[0,-1]]=True
    dummy=np.zeros_like(fixed)
    pre=full
    high=condition(pre,fixed,dummy)
    full=condition(balance(pre,high,fixed,dummy),fixed,dummy)
    full[edit]=np.maximum(full[edit],bank[edit])
    full=condition(full,fixed,dummy)
    assert np.array_equal(full[tuple(track.T)],z[tuple(p.T)])
    assert np.all(np.diff(full.flat[seq])<0)
    np.savez_compressed(out/(k+'_joined.npz'),height=full,channel=channel,extension=seq,center=lip,unit_km=unit,origin_yx=box,source_step_km=sc)
    with np.load(out/(k+'_joined.npz')) as f:test=f['height']
    delta0=abs(test[idx]-z)
    outer=np.zeros_like(test,bool);outer[[0,-1]]=True;outer[:,[0,-1]]=True
    gaps=abs(test-parent)
    assert gaps[outer].max()==0
    inside=nd.maximum_filter((d==0).astype(int),3)>0
    delta=[]
    for a1,b1 in [(1,0),(-1,0),(0,1),(0,-1)]:
        touch=(d==0)&(np.roll(d,(a1,b1),(0,1))>0)
        delta.extend(abs(test-np.roll(test,(a1,b1),(0,1)))[touch])
    # Count new lows separately. No masking beyond the actual exterior.
    pits=(test<=nd.minimum_filter(test,3))&~outer&(d>0)
    stats[k]=dict(maximum_raise=float((full-pre).max()),maximum_cut=float((pre-full).max()),inner_edge_lows=int(((test<=nd.minimum_filter(test,3))&(d==0)).sum()),outer_max=float(gaps[outer].max()),bed_exact=True,max_inner_change=float(delta0.max()),extension_steps=len(seq),max_adjust=float(abs(full-saved).max()),step_p99_m=float(np.percentile(delta,99)),step_max_m=float(max(delta)),collar_lows=int(pits.sum()))
save('joins.json',stats)

panel=Image.new('RGB',(1540,740),'#f8f8f3')
draw=ImageDraw.Draw(panel)
def title(x,y,t,size=18,b=False):
    draw.text((x,y),t,fill='#18373d',font=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',size))
title(25,15,'Riftlands    /    Three waterfall approaches',32,True)
title(25,65,'64 km square per view    •    80 m sampling    •    North up    •    Shared lighting    •    Experimental terrain')
result={}
for i,k in enumerate(sites):
    folder=out
    with np.load(folder/(k+'.npz')) as f:
        z=f['height'];p=f['path'];t=f['station'];unit=float(f['unit_km']);boundary=f['interface'];base=f['base']
    with np.load(out/(k+'_joined.npz')) as r:
        z=r['height'];channel=r['channel'];ex=r['extension']
    p=p+150
    art=render(z[150:-150,150:-150],unit*1000)
    art.save(out/(k+'_final.png'))
    h,w=z.shape
    idx=np.arange(z.size).reshape(z.shape)
    edge=np.zeros_like(z,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    q=idx.copy();best=np.zeros_like(z)
    for a in (-1,0,1):
        for b in (-1,0,1):
            if not(a or b):continue
            slope=(z-np.roll(z,(-a,-b),(0,1)))/np.hypot(a,b)
            win=slope>best
            best[win]=slope[win];q[win]=idx[win]+a*w+b
    # Boundary inlets must participate. Disable wrap instead of freezing all edges.
    for y0,x0 in np.argwhere(edge):
        win=(0.,int(idx[y0,x0]))
        for j in range(max(0,y0-1),min(h,y0+2)):
            for l in range(max(0,x0-1),min(w,x0+2)):
                if (j,l)==(y0,x0):continue
                val=(z[y0,x0]-z[j,l])/np.hypot(j-y0,l-x0)
                if val>win[0]:win=(val,int(idx[j,l]))
        q[y0,x0]=win[1]
    pits=int(((q==idx)&~edge).sum())
    seq=idx[tuple(p.T)]
    trace=[seq[0]]
    while not edge.flat[trace[-1]] and len(trace)<len(seq)*2:
        j=q.flat[trace[-1]]
        if j==trace[-1]:break
        trace.append(j)
    zline=z.flat[seq]
    target=values(k)[-1]
    lip=np.flatnonzero(t==0)[0]
    toe=int(np.argmin(abs(t-read(F/"verify_r2/out/checks.json")[k]["gap_km"])))
    d=chain(paths[k]-origin)
    cut=t<=0
    ref=paths[k]-paths[k][-1]
    sc=np.array([dy[paths[k][-1,0]-Y0],dx[paths[k][-1,0]-Y0]])
    off=(p[cut]-w//2)*unit-np.column_stack([np.interp(t[cut],d-d[-1],col) for col in (ref*sc).T])
    result[k]=dict(toe_m=float(zline[toe]),pits=pits,downhill=bool(np.all(np.diff(zline)<0)),crest=float(zline[lip]),drop=float(zline[lip]-zline[toe]),exit=bool(edge.flat[trace[-1]]),last_exit=bool(trace[-1]==ex[-1]),ontrack=bool(channel.flat[trace].all()),hits_lip=bool(seq[lip] in trace),hits_toe=bool(seq[toe] in trace),steps=len(trace),max_offset_km=np.max(abs(off),0).tolist(),height_error=float(abs(zline[lip]-target)))
    result[k]['exit_offset_m']=float(80*np.linalg.norm(np.subtract(np.unravel_index(trace[-1],z.shape),np.unravel_index(ex[-1],z.shape))))
    result[k]['off_steps']=int((~channel.flat[trace]).sum())
    result[k]['bypass_km']=min(np.linalg.norm(np.array(np.unravel_index(trace,z.shape)).T-p[lip],axis=1))*unit
    l=25+505*i
    title(l,115,k,23,True)
    panel.paste(art.resize((480,480),Image.Resampling.LANCZOS),(l,155))
    title(l,653,'Crest %.1f m    /    Total drop %.1f m'%(target,target+230),19,True)
    title(l,688,'Bed descends toward '+read(F/'verify_r2/out/checks.json')[k]['window'])
save('readback.json',result)
panel.save(out/'approaches.png')
