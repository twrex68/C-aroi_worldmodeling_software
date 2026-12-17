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
D=E/'erode86'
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
pilot=np.load(D/'context_r1/out/restored.npy')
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
def ends(r):
    t=np.where(r<0,np.arange(r.size),r)
    for it in range(23):t=t[t]
    return t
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
core=np.s_[80:830,100:960]
refdir=D/'context_r1/out'
with np.load(refdir/'terrain.npz') as data:
    assert np.array_equal(basin,data['mask'])
    baseline=data['height']
    base_rec=data['receiver'].ravel()
    assert np.array_equal(data['control'],locked)
nodes={k:flat(paths[k]) for k in ['upstream','sea']+sites}
lips=[int(nodes[k][-1]) for k in sites]
gates=[split,*lips]
initial,_=route(start_z)
cuts=initial.copy()
cuts[gates]=-1
dest=ends(cuts)
catch=[dest==i for i in gates]
assert all(m.any() for m in catch)
mobile=trunk&~(edge|basin|frame|stop|fixed_other)
for ids in nodes.values():
    mobile.flat[ids[:2]]=False
    mobile.flat[ids[-2:]]=False
for i,j in pair:
    mobile.flat[[i,j]]=False
assert mobile.any()
speck=np.zeros(shape,bool)
speck[tuple((np.array(read(refdir/'specks.json')['sample'])-box).T)]=True
dist=nd.distance_transform_edt(~trunk,sampling=geo)
nearbank=(dist>0)&(dist<=18)&~locked
def trace(first,r):
    seq=[first]
    while r[seq[-1]]>=0:
        seq.append(r[seq[-1]])
        assert len(seq)<=r.size
    return np.array(seq)
def check(z,r):
    assert z.flat[split]>z.flat[west] and r[split]==ocean
    misses={}
    for k,ids in nodes.items():
        ids=ids[1:] if k=='West' else ids
        line=trace(ids[0],r)
        misses[k]=int((~np.isin(ids,line)).sum())
        assert ids[-1] in line,(k,misses)
        if k in sites:assert flat(paths[k+'Floor'][0]) in line
    assert sea.flat[nodes['sea'][-1]]
    return misses

def trial(name,moving,factors):
    supply=cell.copy()
    for mask,factor in zip(catch,factors):supply[mask]*=factor
    pins=locked&~mobile if moving else locked
    rate=K.copy()
    rate[~pins&mobile]=(7.5*rock)[~pins&mobile]
    rate[nd.binary_dilation(edge,hood)]=0
    z=start_z.copy()
    logs=[]
    for step in range(11):
        rec,l=route(z)
        assert np.array_equal(z[pins],start_z[pins])
        assert not ((rec<0)&~stop.ravel()).any()
        assert np.all(z.ravel()[rec>=0]>z.ravel()[rec[rec>=0]])
        misses=check(z,rec)
        order=np.argsort(z.ravel())
        acc=supply.copy()
        transport(order,rec,acc,split,west,fraction)
        err=acc[rec<0].sum()-supply.sum()
        assert abs(err)<.001 and acc.min()>0
        row=dict(step=step,misses=misses,water_error=float(err),gates=acc[gates].tolist(),
                 arms=[float(acc[split]*v) for v in (fraction,1-fraction)])
        logs.append(row)
        save(name+'_steps.json',logs)
        if step==10:break
        prior=z.copy()
        incise_implicit(order,rec,z.ravel(),acc,l,pins.ravel(),rate.ravel(),.45,1.)
        # Preserve downhill flow even on constrained margins. Recompute
        # the bank limit from the evolving bed after the first step.
        bound=lower
        if moving:
            bank=nd.maximum_filter(np.where(trunk,prior,-1e6),3)
            bound=np.where(basin,-279.9,np.maximum(.001,bank+.15))
            bound[mobile]=.001
        np.maximum(z,bound,out=z,where=~pins)
        uphold(order,rec,z.ravel(),prior.ravel())
        np.minimum(z,prior,out=z)
        eroded=(prior-z).ravel()*cell
        flux=eroded.copy()
        dep=sediment(order,rec,z.ravel(),flux,cell,l,deplock.ravel(),acc,split,west,fraction)
        loss=eroded.sum()-dep-flux[rec<0].sum()
        assert flux.min()>=0 and abs(loss)<1e-4
        row.update(cut=float(eroded.sum()),deposition=float(dep),sediment_error=float(loss))
    raw=reroute(z)
    q=raw.copy()
    for i,j in pair:q[i]=j
    q[split]=ocean
    assert np.array_equal(q,rec)
    cross=(~basin.ravel())&(q>=0)&basin.ravel()[q]
    c=q.copy()
    c[cross]=-1
    leak=int(((~basin&~edge&~speck).ravel()&(cross&~trunk.ravel())[ends(c)]).sum())
    assert leak==0
    sinks={np.ravel_multi_index(v,shape):k for k,v in windows.items()}
    routes=[trace(flat(paths[k+'Floor'][0]),q) for k in sites]
    floor_counts=np.unique(ends(q)[basin.ravel()],return_counts=True)
    counts={sinks[i]:int(n) for i,n in zip(*floor_counts)}
    assert sum(counts.values())==97892
    stats=metrics(z[core])
    stats.update(straight([np.array(np.unravel_index(p,shape)).T for p in routes]))
    stats.update(name=name,forcing=factors,targets=[sinks[p[-1]] for p in routes],floor=counts,
                 leakage=leak,overrides=int((raw!=q).sum()),changed=int((rec!=initial).sum()),
                 incised=int((z[mobile]<start_z[mobile]).sum()),max_bed_cut=float((start_z-z)[mobile].max()),
                 med_bed_cut=float(np.median((start_z-z)[mobile])),bank=float(np.mean((start_z-z)[nearbank])),
                 floor_cut=float(np.mean((start_z-z)[basin])),mouth_supply=logs[-1]['gates'])
    if name=='fixed_mid':
        assert np.array_equal(z,baseline) and np.array_equal(rec,base_rec)
    if moving:
        fixed_z=np.load(reference/('free_'+name.split('_')[1]+'.npy'))
        diff=np.abs(z-fixed_z)
        stats.update(off_bed_1m=int(((diff>1)&~trunk).sum()),floor_1m=int((diff[basin]>1).sum()))
    np.save(out/(name+'.npy'),z)
    shaded(z[core]).save(out/(name+'.png'))
    return stats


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

# Alternate floor. No accumulated distance to a sink in the prior relief.
# Use the existing substrate at three scales and a broad sag below the rim.
reference=out.parents[1]/'trial_r1/out'
ordinary=basin&~(toe|sil)
sag=nd.distance_transform_edt(basin,sampling=geo)
field=nd.gaussian_filter(geology,5)+.75*nd.gaussian_filter(geology,16)
field=field/field[ordinary].std()
proposal=start_z.copy()
proposal[ordinary]=(-251+12*np.exp(-sag/110)+13*np.tanh(field*.65)+2*np.tanh(geology))[ordinary]
# All toe neighbors must be below the pickup, at the rim as elsewhere.
proposal[ordinary]=np.minimum(-231.,proposal[ordinary])
seeds=~ordinary
upper=condition(proposal,seeds,basin)
adjusted=balance(proposal,upper,seeds,basin)
start_z=condition(adjusted,seeds,basin)
assert np.array_equal(start_z[seeds],pilot[seeds])
assert start_z[ordinary].min()>-280 and start_z[ordinary].max()<-220
change=(start_z-proposal)[ordinary]
save('formation.json',dict(peak_raise=float(change.max()),peak_lower=float(change.min()),above1=int((abs(change)>1).sum()),span=[float(start_z[ordinary].min()),float(start_z[ordinary].max())]))
np.save(out/'start.npy',start_z)
results=[]
for label,scales in [('mid',[1.]*4),('dry',[.25]*4),('wet',[4.]*4),('mixed',[4.,1.,.25,2.])]:
    name='relief_'+label
    results.append(trial(name,True,scales))
    save('results.json',results)


