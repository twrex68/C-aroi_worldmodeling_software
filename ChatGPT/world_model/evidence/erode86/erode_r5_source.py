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
pilot=np.load(D/'divide_r2/out/restored.npy')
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
