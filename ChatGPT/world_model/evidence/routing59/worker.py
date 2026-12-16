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

S=E/'shared58';Q=S/'verify_r3/out'
rows={d['id']:d for d in read(Q/'crossings.json')}
assert set(rows)==set(edges(760)) and len(rows)==103
ports={i:d['row']*N+d['col'] for i,d in rows.items()}
lookup={u:i for i,u in ports.items()}
tail=read(Q/'continuation.json')
first=next(j for j in tail if j in lookup)
prefix=tail[:tail.index(first)]
H=dict(np.load(S/'build_r1/out/surface.npz'))
h=H['ground']
assert np.array_equal(wet,H['wet']) and np.array_equal(h[wet|pinned],ref[wet|pinned])
def goal(d):
    order=d['expected_order']
    return ports[order[1]] if len(order)>1 else d['end'][0]*N+d['end'][1]

from collections import Counter
folder=D/'route_r4/out'
for k,digest in read(folder/'identity.json').items():checked(folder/k,digest)
net={int(i):path for i,path in read(folder/'links.json').items()}
with np.load(folder/'profiles.npz') as f:level=dict(zip(f['cell'].tolist(),f['level'].tolist()))
assert set(net)==set(ports)
for u in prefix:level[u]=float(h.flat[u])
flow=dict(zip(prefix,prefix[1:]+[first]))
for i,path in net.items():
    for u,v in zip(path,path[1:]):assert flow.setdefault(u,v)==v
support=dict(level)
support.update((int(j),float(ref.flat[j])) for j in np.flatnonzero(wet|pinned))
def best(u):
    y,x=divmod(u,N)
    slope=0.;dst=u
    for a in (-1,0,1):
        for b in (-1,0,1):
            if not (a or b) or not (0<=y+a<N and 0<=x+b<N):continue
            v=u+a*N+b
            s=(support[u]-support.get(v,np.inf))/(2**.5 if a and b else 1.)
            if s>slope:dst=v;slope=s
    return dst
assert all(best(u)==v for u,v in flow.items())
# Reverse membership cannot change via any proposed step into a protected set.
assert not any(mask.flat[v] for v in flow.values())
incoming=Counter(flow.values())
runs=[]
for u,v in flow.items():
    d=v-u
    if flow.get(u-d)==u:continue
    last=u;n=0
    while flow.get(last)==last+d:last+=d;n+=1
    length=50*np.hypot(last//N-u//N,last%N-u%N)
    if length>=1000:runs.append(dict(start=u,end=last,meters=float(length),steps=n))
save('straight.json',sorted(runs,key=lambda d:-d['meters']))
def shifts(lv):
    change=np.array([z-ref.flat[u] for u,z in lv.items() if r.flat[u]<=760 and not wet.flat[u]])
    return dict(samples=len(change),min_m=float(change.min()),median_m=float(np.median(change)),max_m=float(change.max()),cut_gt50=int(sum(change<-50)),cut_gt100=int(sum(change<-100)))
oldlink={}
for p in net.values():
    for u in p:oldlink[u]=float(h.flat[u])
save('stress.json',dict(confirmed=len(flow),junctions=sum(n>=2 for n in incoming.values()),unique_runs=len(runs),longest_m=max(t['meters'] for t in runs),profile_minus_C057=shifts(level),C058_at_same_cells_minus_C057=shifts(oldlink),note='Required height differences only. No terrain generated.'))
