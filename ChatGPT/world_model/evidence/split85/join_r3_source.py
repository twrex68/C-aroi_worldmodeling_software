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
box=np.array([1410,3300])
shape=(750,860)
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

from PIL import ImageDraw,ImageFont
from scipy.spatial import cKDTree

with np.load(D/'grade_r2/out/terrain.npz') as f:reg=f['elevation']
# Choose a shared finite overlap extending 12 km beyond each inset.
# Use the measured boundary residual as a Dirichlet correction.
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
stats={}
for k in sites:
    with np.load(D/'patch_r3/out'/(k+'.npz')) as f:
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
    np.savez_compressed(out/(k+'.npz'),height=full,channel=channel,extension=seq,center=lip,unit_km=unit,origin_yx=box,source_step_km=sc)
    with np.load(out/(k+'.npz')) as f:test=f['height']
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
