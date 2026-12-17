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

# Merge overlapping reaches before grading. Preserve registered downstream
# nodes, branch points and donor stencils across the whole connected grid.
from collections import Counter
paths0=read(D/'trace_r1/out/paths.json')
assert all(p==trace(legacy,p[0]) for p in paths0)
segments={u:v for p in paths0 for u,v in zip(p,p[1:])}
joins=Counter(segments.values())
channel=set(segments)|set(joins)
firm=watch.copy()
firm.flat[legacy[watch.ravel()]]=True
for u in channel:
    if joins[u]>1:firm.flat[u]=True
clearance=nd.distance_transform_edt(~firm)
moved=before.copy()
guide={u:before.flat[u] for u in channel}
events=[]
def distance(p):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
for line in lines(flags):
    assert all(segments[u]==v for u,v in zip(flat(line),flat(line)[1:]))
    options=[]
    for inset in (1,2,3):
        oldseg=line[inset:-inset]
        normal=np.array([oldseg[0,1]-oldseg[-1,1],oldseg[-1,0]-oldseg[0,0]])
        norm=np.linalg.norm(normal);normal=normal/norm
        if firm[xy(oldseg)].any():continue
        for sign in (-1.,1.,-.65,.65):
            width=sign*max(1.6,min(4.5,.17*norm))
            p=arc(oldseg[0],oldseg[-1],width)
            if p.min()<1 or p.max()>=N-1 or firm[xy(p)].any():continue
            if (set(flat(p))&channel)-set(flat(oldseg)):continue
            options.append((float(before[xy(p)].mean()+inset*.35+12*np.maximum(0,6-clearance[xy(p)]).mean()+.65*(1-abs(sign))),oldseg,p,width,normal))
    if not options:continue
    _,seg,p,width,normal=min(options,key=lambda a:a[0])
    src=flat(seg);dst=flat(p)
    for u in src[:-1]:del segments[u]
    segments.update(zip(dst,dst[1:]))
    d=distance(p);d0=distance(seg)
    guide.update(zip(dst,np.interp(d/d[-1],d0/d0[-1],before.flat[src])))
    lo=np.maximum(seg.min(0)-16,0);hi=np.minimum(seg.max(0)+17,N)
    s=np.s_[lo[0]:hi[0],lo[1]:hi[1]]
    grid=np.stack([Y[s],X[s]])
    rel=grid-seg[0,:,None,None]
    along=np.clip(np.einsum('i,ijk->jk',seg[-1]-seg[0],rel)/d0[-1]**2,0,1)
    side=np.einsum('i,ijk->jk',normal,rel)
    offset=width*np.sin(np.pi*along)**2*np.exp(-.5*(side/5.)**2)
    shift=nd.map_coordinates(before,grid-normal[:,None,None]*offset,order=1,mode='nearest')
    moved[s]=before[s]+np.clip((clearance[s]-1)/5,0,1)*(shift-before[s])
    events.append(dict(start=int(src[0]),end=int(src[-1]),offset_m=width*50))
# Remaining distance and available head to the next immutable level.
# Budget only part of the available grade, so the inherited steep sections
# still carry their own fall. Propagate each upstream ceiling down to water.
routes=[]
for path in paths0:
    seq=[path[0]]
    while seq[-1] in segments:
        seq.append(segments[seq[-1]])
        assert len(seq)<N*N and seq[-1] not in seq[:-1]
    assert seq[-1]==path[-1]
    routes.append(seq)
def length(u,v):return np.hypot(u//N-v//N,u%N-v%N)
rate={}
for seq in routes:
    dist=0.;sink=seq[-1]
    for u,v in reversed(list(zip(seq,seq[1:]))):
        dist+=length(u,v)
        rate[u]=min(.085,.40*(guide[u]-guide[sink])/dist)
        if firm.flat[u]:dist=0.;sink=u
height=guide.copy()
for u in sorted(segments,key=lambda u:-guide[u]):
    v=segments[u]
    assert guide[u]>guide[v] and rate[u]>0
    if not firm.flat[v]:
        height[v]=min(height[v],height[u]-rate[u]*length(u,v))
    assert height[u]>height[v]
bed=np.zeros_like(wet)
ids=np.array(sorted(set(segments)|set(segments.values())))
bed.flat[ids]=True
values=np.array([height[i] for i in ids])
dist,near=nd.distance_transform_edt(~bed,return_indices=True)
incision=np.zeros_like(h)
incision.flat[ids]=np.maximum(0,moved.flat[ids]-values)
# Taper the vertical change across both flanks. Seed the regrade from
# actual channel levels and allow free tributaries to drain continuously.
proposal=moved-incision[tuple(near)]*np.exp(-.5*(dist/4.)**2)
proposal.flat[ids]=values
keep=firm|bed
proposal[(clearance<=1)&~bed]=before[(clearance<=1)&~bed]
proposal[firm]=before[firm]
crest=nd.maximum_filter(np.where(bed,proposal,-np.inf),3)
banks=(~keep)&(clearance>1)
proposal[banks]=np.maximum(proposal[banks],crest[banks]+.08)
# Route over the entire surface, including tributaries that entered the
# old course outside a bend. Use a representable strict fall on flats.
ground=connected_surface(proposal,np.ones_like(wet),keep,np.full_like(h,1.e-12))
q=receiver(ground)
result=check(ground)
result['runs']=runs(ground) if not result['pits'] else None
result['paths']=[dict(start=int(p[0]),end=int(trace(q,p[0])[-1]),expected=int(p[-1]),length=len(trace(q,p[0]))) for p in paths0]
result['pits_at']=np.flatnonzero((q==np.arange(q.size))&~(wet|ex).ravel()).tolist()[:30]
result['moves']=events
result['changed']=int((ground!=before).sum())
result['diverged']=[[int(u),int(v),int(q[u])] for u,v in segments.items() if q[u]!=v]
result['route_misses']=sum(int(q[u]!=v) for u,v in segments.items())
save('build.json',result)
save('planned.json',[[int(i) for i in p] for p in routes])
np.savez_compressed(out/'surface.npz',ground=ground,wet=wet,exits=ex)
save('hash.json',sha(out/'surface.npz'))
