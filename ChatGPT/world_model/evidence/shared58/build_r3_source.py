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
declared.require_inside('lp',[5740,5112,5929,5342],root=R)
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
for p,d in read(D/'inputs.json').items():
    checked(D/p,d)
# Require clearance of the whole test support in both registered observation layers.
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
sight={}
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        yy,xx=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([xx,yy])-M[:,2,None])[::-1].T*2
        margin=np.max(abs(p-[5844,5316])*np.array(read(E/'plain48/build_r3/out/NATIVE.json')['step']),axis=1)
        sight[name]=dict(inside=int((margin<=48025).sum()),clearance_m=float(margin.min()-48025))
save('INK.json',sight)
assert not any(v['inside'] for v in sight.values()),'Potential authored river contact'
from world_model.evidence.e024rake47.survey import drainage
from world_model.evidence.e024rake47.check import route
from world_model.production_research.channel_network import connected_surface,forest
from world_model.evidence.e024rake47.trace_network import count
g=dict(np.load(E/'basin57/build_r3/out/SURFACE.npz'))
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
cy,cx=center
box=np.s_[cy-24:cy+25,cx-24:cx+25]
z=np.load(source('parent'),mmap_mode='r')[box].astype(float)
assert (np.load(source('partition'))['cls'][box]>=4).all()
N=1921;mid=960
old=np.s_[200:-200,200:-200];cut=np.s_[320:-320,320:-320]
wet=np.pad(g['wet'],200)
ref=np.pad(g['ground'],200,mode='reflect')
Y,X=np.indices(ref.shape)
r=np.maximum(abs(Y-mid),abs(X-mid))
mask=np.zeros_like(wet)
masks=dict(np.load(T/'basin_r1/out/masks.npz'))
for b in masks.values():mask[cut]|=b
pinned=nd.maximum_filter(mask,5)
points=(np.indices(z.shape).reshape(2,-1).T-24)*step/50+mid
radius=np.abs(points-mid).max(1)
rec=drainage(z)
def edges(rad):return np.flatnonzero((radius<=rad)!=(radius[rec]<=rad))
def xy(p):return tuple(p.T)
def line(i):
    j=rec[i]
    a,b=np.rint(points[[i,j]]).astype(int)
    t=np.linspace(0.,1.,max(abs(a-b))+1)
    return np.rint(a+(b-a)*t[:,None]).astype(int),z.flat[i]+(z.flat[j]-z.flat[i])*t

from world_model.production_research.valley_landscape import fabric
def smooth(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)
def course(i):
    p,v=line(i)
    a,b=points[[i,rec[i]]]
    t=np.linspace(0.,1.,len(p))
    # Keep a common station where the native segment meets the shared face.
    for rad in (760,960):
        if (radius[i]<=rad)==(radius[rec[i]]<=rad):continue
        q=p[np.abs(p-mid).max(1)==rad][0]
        k=np.argmax(abs(q-mid))
        u=(q[k]-a[k])/(b[k]-a[k])
        m=int(np.flatnonzero((p==q).all(1))[0])
        t=np.interp(t,[0,t[m],1],[0,u,1])
        v=z.flat[i]+(z.flat[rec[i]]-z.flat[i])*t
    # Short irregular bends on native links. Keep both junctions and faces.
    axis=int(np.argmin(abs(p[-1]-p[0])))
    rng=np.random.default_rng(i+581)
    wave=3*np.sin(2*np.pi*t+rng.uniform(0,6.28))+.95*np.sin(4*np.pi*t)
    d=abs(np.abs(p-mid).max(1)[:,None]-[760,960]).min(1)
    p[:,axis]+=np.rint(wave*np.sin(np.pi*t)*smooth(d/12)).astype(int)
    # Fill any diagonal gaps without reversing chainage.
    dist=np.r_[0,np.cumsum(abs(np.diff(p,axis=0)).max(1))]
    q=np.arange(dist[-1]+1)
    return np.rint(np.stack([np.interp(q,dist,c) for c in p.T],1)).astype(int),np.interp(q,dist,v)
paths=read(D/'scan_r1/out/ports.json')
ids=set(i for path in paths if not path['hit'] or not path['inward'] or len(path['path'])<=2 for i in path['path'])
feeds={path['id'] for path in paths if path['hit'] and path['inward'] and len(path['path'])>2 and max(radius[path['path'][1:]])<760}
ids.update(feeds)
starts=[]
# Preserve all other links, including paths leaving and returning to this panel.
for path in paths:
    if path['id'] not in feeds:ids.update(path['path'])
label=np.zeros_like(wet,dtype=np.int8)
for side,names in enumerate([('upper','old','lower'),('main','outflow','minor')],1):
    for key in names:label[xy(g[key+'_axis']+200)]=side
nearest=label[tuple(nd.distance_transform_edt(label==0,return_distances=False,return_indices=True))]
target={p['id']:nearest[tuple(p['hit'][1:3])] for p in paths if p['hit']}
# Follow C-057's last stage along its native successor across both interfaces.
i=int(np.argmin(np.linalg.norm(points-g['outflow_axis'][-1]-200,axis=1)))
assert z.flat[i]==g['outflow_levels'][-1]
ext=[]
while radius[i]<=960:
    ids.add(i);ext.append(i);i=int(rec[i])
ids.update(int(i) for i in edges(960) if radius[i]<=960)
skeleton=np.full_like(ref,np.inf)
ex=np.zeros_like(wet)
stations={}
for i in sorted(ids):
    p,v=course(i)
    rad=abs(p-mid).max(1)
    if i in edges(760):
        k=np.flatnonzero(rad==760)[0]
        stations[i]=[p[k].tolist(),float(v[k])]
    if radius[rec[i]]>960:
        k=np.flatnonzero(rad==960)[0]
        assert v[k+1]<v[k]
        ex[tuple(p[k])]=True
    ok=rad<=960
    if i in feeds:
        assert radius[i]>760
        k=min(len(p)-1,np.flatnonzero(rad==760)[0]+3)
        ok[k+1:]=False
        starts.append((float(v[k]),int(p[k,0]*N+p[k,1]),target[i]))
    np.minimum.at(skeleton,xy(p[ok]),v[ok])
save('stations.json',stations)
assert len(stations)==len(paths)
fixed=pinned|wet
skeleton[fixed]=np.inf
parent=nd.map_coordinates(z,24+(np.stack([Y,X])-mid)*50/step[:,None,None],order=3)
rng=np.random.default_rng(58)
rock=fabric(r.shape,50.,rng,[(1650,10.),(650,5.),(180,2.9),(75,1.1)])
blend=smooth((r-700)/115)
base=ref+(parent+39+rock-ref)*blend
# Share downstream valleys using travel costs on C-057. Stages are
# immutable. Exclude the protected donor neighborhoods and other port beds.
from numba import njit
from heapq import heappop,heappush
@njit
def travel(cost,heads):
    d=np.full(cost.size,np.inf)
    dest=np.full(cost.size,-1,np.int64)
    queue=[(0.,np.int64(-1))]
    heappop(queue)
    for a in heads:
        d[a]=0.;dest[a]=a
        heappush(queue,(0.,a))
    while queue:
        value,u=heappop(queue)
        if d[u]<value:continue
        for delta in (-N-1,-N,-N+1,-1,1,N-1,N,N+1):
            j=u+delta
            t=value+cost[j]*(1 if abs(delta)==1 or abs(delta)==N else 1.41421356237)
            if t<d[j]:
                d[j]=t;dest[j]=u;heappush(queue,(t,j))
    return dest,d
cost=np.exp(np.clip((base-parent)/26+rock/13,-2,4))
cost[(r>=759)|pinned|wet|np.isfinite(skeleton)]=np.inf
for side in (1,2):
    mouths=sorted((s,u) for s,u,t in starts if t==side)
    if not mouths:continue
    allowed=wet&(nearest==side)&(ref<min(s for s,_ in mouths))
    dest,_=travel(cost.ravel(),np.flatnonzero(allowed))
    for stage,u in mouths:
        path=[u]
        while True:
            u=dest[u]
            if u<0:break
            if wet.flat[u] or np.isfinite(skeleton.flat[u]):break
            path.append(u)
        if u<0:continue
        end=ref.flat[u] if wet.flat[u] else skeleton.flat[u]
        if end>=stage:continue
        skeleton.flat[path]=np.linspace(stage,end,len(path)+1)[:-1]
    cost[np.isfinite(skeleton)]=np.inf
# Grade a valley envelope to the existing or shared floor.
dist,near=nd.distance_transform_edt(~np.isfinite(skeleton),return_indices=True)
floor=skeleton[tuple(near)]
weight=smooth(dist/np.clip(17+rock*.42,9,32))
proposal=np.minimum(base,floor+dist*(1.0+.43*np.tanh(rock/7))+(base-floor)*weight)
proposal[np.isfinite(skeleton)]=skeleton[np.isfinite(skeleton)]
proposal[fixed]=ref[fixed]
grade=np.where((r>760)|(proposal<base-.01),.13*np.exp(np.clip(fabric(r.shape,50.,rng,[(350,.58),(130,.55),(55,.43)]),-2,1)),1e-10)
grade[np.isfinite(skeleton)]=1e-10
ground=connected_surface(proposal,np.ones_like(wet),wet|ex|pinned,grade)
assert np.array_equal(ground[fixed],ref[fixed])
save('summary.json',dict(exits=int(ex.sum()),extension=ext,missing=int(np.count_nonzero(np.isfinite(skeleton)&(ground>skeleton))),offsets={k:float(ground[tuple(p)]-a) for k,(p,a) in stations.items() if ground[tuple(p)]!=a}))
np.savez_compressed(out/'surface.npz',ground=ground,exits=ex,wet=wet,profile=skeleton)
save('hash.json',sha(out/'surface.npz'))
