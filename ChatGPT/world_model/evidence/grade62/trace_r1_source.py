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

A=E/'routing59/route_r4/out'
assert read(E/'routing59/verify_r4/out/audit.json')['readback_differences']==0
paths={int(i):p for i,p in read(A/'links.json').items()}
assert set(paths)==set(ports)
with np.load(A/'profiles.npz') as f:cells=f['cell'];levels=f['level']
ex=H['exits']
floor=wet|ex
base=np.full_like(h,-np.inf)
base[floor]=h[floor]
base.flat[cells]=levels
base.flat[prefix]=h.flat[prefix]
floor=np.isfinite(base)
overlap=pinned&floor
save("contact.json",dict(shared=int(overlap.sum()),dry=int((overlap&~wet).sum()),inside=int((mask&floor).sum()),differences=int((base[overlap]!=ref[overlap]).sum())))
assert not (mask&floor).any() and not (overlap&~wet).any() and np.array_equal(base[overlap],ref[overlap])
assert np.array_equal(base[wet],ref[wet]) and np.array_equal(h[ex],base[ex])
assert all(base.flat[u]==rows[i]['target_m'] for i,u in ports.items())

V=E/'adapt61'
with np.load(V/'build_r3/out/surface.npz') as f:
    before=f['ground']
    assert np.array_equal(f['wet'],wet) and np.array_equal(f['exits'],ex)
assert np.array_equal(before[wet|pinned],ref[wet|pinned])
def receiver(a):
    y,x=np.divmod(route(np.pad(a,1,constant_values=np.inf))[1:-1,1:-1],N+2)
    q=((y-1)*N+x-1).ravel()
    q[(wet|ex).ravel()]=np.flatnonzero(wet|ex)
    return q
legacy=receiver(before)
def trace(q,u):
    p=[int(u)]
    while q[p[-1]]!=p[-1]:
        p.append(int(q[p[-1]]))
        if len(p)>20000:raise ValueError('unbound path')
    return p
def check(a):
    q=receiver(a)
    pits=np.flatnonzero((q==np.arange(q.size))&~(wet|ex).ravel())
    faults={}
    for i,u in ports.items():
        p=trace(q,u);d=rows[i]
        sign=1 if d['inward'] else -1
        incoming=[u+dy*N+dx for dy in (-1,0,1) for dx in (-1,0,1) if q[u+dy*N+dx]==u and (r.flat[u+dy*N+dx]-760)*sign>0]
        if (a.flat[u]!=d['target_m'] or not incoming or len(p)<2 or (r.flat[p[1]]-760)*sign>=0 or
            [lookup[k] for k in p if k in lookup]!=d['expected_order'] or list(divmod(p[-1],N))!=d['end']):
            faults[i]=list(divmod(p[-1],N))
    assert np.array_equal(a[wet|pinned|ex],before[wet|pinned|ex])
    return dict(pits=len(pits),controls=faults,continuation=trace(q,prefix[0])[-1]==tail[-1])

from world_model.evidence.wide49.analysis_grid import inspect
def runs(h):
    return inspect(np.pad(h,1,constant_values=h.max()+1),np.pad(wet,1),np.pad(ex,1,constant_values=True),561)[1]
def arc(a,b,offset):
    t=np.linspace(0,1,8*int(max(abs(b-a)))+1)
    tangent=b-a
    side=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
    coords=a+t[:,None]*tangent+offset*(np.sin(np.pi*t)**2)[:,None]*side
    p=[]
    for y,x in np.rint(coords).astype(int):
        if p and p[-1]==(y,x):continue
        while len(p)>1 and max(abs(p[-2][0]-y),abs(p[-2][1]-x))<=1:p.pop()
        p.append((y,x))
    return np.array(p)

flags=read(V/'verify_r3/out/runs.json')
def lines(flags):
    for item in flags:
        a=np.array(item['start'])+560;b=np.array(item['end'])+560
        yield np.rint(np.linspace(a,b,1+int(max(abs(a-b))))).astype(int)
def protected(q):
    watch=pinned|wet|ex
    watch.flat[prefix]=True
    for i,u in ports.items():
        watch.flat[trace(q,u)]=True
        for j in [u+a*N+b for a in (-1,0,1) for b in (-1,0,1)]:
            if q[j]==u:watch.flat[j]=True
    return watch
watch=protected(legacy)
def flat(a):return a[:,0]*N+a[:,1]
assert runs(before)==flags
from collections import Counter
records=[];tails=[]
ar,_=count(legacy,np.ones(h.size,bool),(wet|ex).ravel())
for line in lines(flags):
    p=flat(line);path=trace(legacy,p[0]);tails.append(path)
    assert np.array_equal(path[:len(p)],p)
    z0=before.flat[path]
    records.append(dict(start=int(p[0]),stop=int(p[-1]),steps=len(p)-1,tail=len(path),end=path[-1],wet=bool(wet.flat[path[-1]]),protected=int(watch.flat[p].sum()),first_fixed=next(i for i,j in enumerate(path) if watch.flat[j]),profiles=z0[:len(p)+3].tolist(),outlet=float(z0[-1]),area=ar[p].tolist()))
save('traces.json',records)
save('paths.json',tails)
save('joins.json',[[len(set(a)&set(b)) for a in tails] for b in tails])
