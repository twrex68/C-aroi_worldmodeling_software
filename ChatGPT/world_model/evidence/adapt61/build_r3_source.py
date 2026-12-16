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

V=E/'valley60'
with np.load(V/'build_r3/out/surface.npz') as f:
    before=f['ground']
    assert np.array_equal(f['wet'],wet) and np.array_equal(f['exits'],ex)
assert np.array_equal(before[floor],base[floor])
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
def smooth(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)
def spread(a):
    return nd.maximum_filter(a,21)-nd.minimum_filter(a,21)
def region(a):
    return nd.uniform_filter(nd.uniform_filter(a,121),91)
def lock_paths(keep,q):
    active=np.flatnonzero(keep)
    while len(active):
        active=np.unique(q[active])
        active=active[~keep.flat[active]&~floor.flat[active]]
        keep.flat[active]=True
    return keep
# Keep source-side donors and the two protected donor stencils draining.
guard=pinned|wet|ex
for i,u in ports.items():
    for k in [u+dy*N+dx for dy in (-1,0,1) for dx in (-1,0,1)]:
        if legacy[k]==u and not floor.flat[k]:guard.flat[k]=True
guard=lock_paths(guard.copy(),legacy)
# Compare relief accumulated in the existing land with regional reference
# relief. Restore the reference's spatial variation, not its D8 directions.
target=np.zeros_like(before)
for name in ('relief50/build_r3','sides51/build_r2'):
    with np.load(E/name/'out/SURFACE.npz') as f:
        target+=.5*np.pad(region(spread(f['ground'])),320,mode='edge')
target=45+(target-45)*smooth((720-r)/150.)
with np.load(V/'build_r3/out/stages.npz') as f:graded=f['graded']
span=region(spread(before))
prior=region(spread(graded))
# Broad dry valleys keep their floors. Reduce upland height where the
# initial relief already meets the local budget. Keep fine weathering.
shelf=nd.gaussian_filter(nd.minimum_filter(before,31),10)
shelf=np.minimum(shelf,before)
amplitude=np.clip((target-span)/np.maximum(span,1),-.56,.32)
# Suppress new uplift more strongly where the graded relief already
# consumes the available local relief, especially in densely cut terrain.
amplitude*=1+.15*np.clip(prior/target,0,1)
fade=smooth(nd.distance_transform_edt(~(guard|floor))/6.)
proposal=before+fade*amplitude*(before-shelf)
proposal[guard|floor]=before[guard|floor]
valid=np.ones_like(guard)
step=np.full_like(before,1.e-10)
from world_model.production_research.valley_landscape import fabric
step+=fade*.19*np.exp(np.clip(fabric(before.shape,50.,np.random.default_rng(601),[(310,.65),(100,.64),(50,.5)]),-2.,1.3))
ground=connected_surface(proposal,valid,guard|floor,step)
save('initial.json',dict(check=check(ground),gain=np.percentile(amplitude,[5,50,95]).tolist(),prior=np.percentile(prior,[5,50,95]).tolist()))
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
# Local receiver tests on both banks. Fully enclose each edit within a
# two-cell collar. A donor outside the patch never observes an edited cell.
from collections import Counter
def local_links(surface):
    n=surface.shape[1]
    y,x=np.divmod(route(np.pad(surface,1,constant_values=np.inf))[1:-1,1:-1],n+2)
    return (y-1)*n+x-1
def straight_length(points):
    delta=np.diff(points,axis=0)
    cuts=np.r_[0,np.flatnonzero(np.any(np.diff(delta,axis=0),axis=1))+1,len(delta)]
    return np.max(np.diff(cuts)*np.linalg.norm(delta[cuts[:-1]],axis=1))*50
def try_bend(line,land,watch,barrier,major,fail):
    # Use alternative sides and lengths along a single continuous reach.
    lo=np.maximum(line.min(0)-17,0);hi=np.minimum(line.max(0)+18,N)
    s=np.s_[lo[0]:hi[0],lo[1]:hi[1]]
    source=land[s].copy()
    y,x=np.indices(source.shape)
    edge=np.minimum.reduce([y,x,len(y)-1-y,y.shape[1]-1-x])<2
    dry=~(wet[s]|ex[s])
    original=local_links(source)
    critical=watch[s].copy()
    fixed=barrier[s]|edge
    local=line-lo
    m=len(line)-1
    locked=fixed[xy(local)]
    spans=[]
    for l in range(m-4):
        for u in range(l+5,m+1):
            if locked[l+1:u].any():break
            if l>=m*.78 or u<=m*.22:continue
            if any(critical[xy(local[l+1:u])]) and not critical[xy(local[l:u+1])].all():continue
            spans.append((u-l-.7*abs(l+u-m),l,u))
    spans.sort(reverse=True)
    if not spans:fail['no span']+=1
    for _,l,u in spans[:32]:
        seg=local[l:u+1]
        vec=seg[-1]-seg[0];norm=np.linalg.norm(vec)
        side=np.array([-vec[1],vec[0]])/norm
        rel=np.stack([y,x])-seg[0,:,None,None]
        along=np.clip(np.einsum('i,ijk->jk',vec,rel)/norm**2,0,1)
        lateral=np.einsum('i,ijk->jk',side,rel)
        free=~(fixed|critical|major[s])
        free[xy(seg[1:-1])]=True
        other=critical.copy()
        other[xy(seg[:-1])]=False
        inherited=critical[xy(seg)].all()
        bed=source[xy(seg)]
        if not (np.diff(bed)<0).all():continue
        options=[]
        for size in (min(4.5,norm*.19),1.65,1.05):
            for sign in (-1,1):
                p=arc(seg[0],seg[-1],sign*size)
                if p.min()<0 or (p>=source.shape).any():continue
                if not free[xy(p[1:-1])].all():continue
                if len(set(map(tuple,p))-set(map(tuple,seg)))<2:continue
                if straight_length(np.vstack([local[:l],p,local[u+1:]]))>=1000:continue
                options.append((float(source[xy(p)].mean())-size*2.,p,sign*size))
        for _,p,offset in sorted(options,key=lambda item:item[0]):
            shift=offset*np.sin(np.pi*along)**2*np.exp(-.5*(lateral/6)**2)
            moved=nd.map_coordinates(source,np.stack([y,x])-side[:,None,None]*shift,order=1,mode='nearest')
            t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            heights=np.interp(t/t[-1],np.linspace(0,1,len(bed)),bed)
            lock=~free
            lock[xy(p)]=True
            proposal=np.where(lock,source,moved)
            proposal[xy(p)]=heights
            # Restore positive crossfall along the transported bed and the
            # unchanged neighboring network without grading across mouths.
            support=np.where(critical&lock,proposal,-np.inf)
            support[xy(p[:-1])]=heights[:-1]
            low=nd.maximum_filter(support,3)+.04
            proposal[~lock]=np.maximum(proposal[~lock],low[~lock])
            adjusted=connected_surface(proposal,np.ones_like(lock),lock,np.full_like(source,1.e-10))
            rec=local_links(adjusted)
            if ((rec==np.arange(source.size).reshape(source.shape))&dry&~edge).any():
                fail['pit']+=1;continue
            if np.any((rec!=original)&other&dry):
                fail['capture']+=1;continue
            idx=p[:,0]*source.shape[1]+p[:,1]
            if not np.array_equal(rec.flat[idx[:-1]],idx[1:]):
                fail['off route']+=1;continue
            if rec.flat[idx[-1]]!=original.flat[idx[-1]]:
                fail['tail']+=1;continue
            land[s]=adjusted
            if inherited:
                watch[s][xy(seg[1:-1])]=False
                watch[s][xy(p)]=True
            return [line[l].tolist(),line[u].tolist(),bool(inherited),float(offset)]
    return None

events=[]
for iteration in range(4):
    current=runs(ground)
    if not current:break
    q=receiver(ground)
    watch=pinned|wet|ex
    watch.flat[prefix]=True
    guard_nodes=pinned|wet|ex
    guard_nodes.flat[list(ports.values())+prefix]=True
    for i,u in ports.items():
        path=trace(q,u)
        watch.flat[path]=True
        guard_nodes.flat[path[-1]]=True
        guard_nodes.flat[path[1]]=True
        for v in [u+dy*N+dx for dy in [-1,0,1] for dx in [-1,0,1]]:
            if q[v]==u:watch.flat[v]=guard_nodes.flat[v]=True
    area,n=count(q,np.ones(q.size,bool),(wet|ex).ravel())
    mapped=np.flatnonzero((area>=400)&(q!=np.arange(q.size)))
    major=np.zeros_like(wet);major.flat[mapped]=True
    joins=np.bincount(q[mapped],minlength=q.size)>1
    guard_nodes.flat[joins]=True
    guard_nodes|=(r==760)
    moves=[];fail=Counter();candidate=ground.copy()
    for d in current:
        a=np.array(d['start'])+560;b=np.array(d['end'])+560
        line=np.rint(np.linspace(a,b,int(max(abs(b-a)))+1)).astype(int)
        event=try_bend(line,candidate,watch,guard_nodes,major,fail)
        if event:moves.append(event)
    verdict=check(candidate)
    accepted=not verdict['pits'] and not verdict['controls'] and verdict['continuation']
    after=len(runs(candidate)) if accepted else None
    events.append(dict(count=len(current),after=after,moves=moves,verdict=verdict,rejected_trials=dict(fail)))
    if not accepted or after>=len(current):break
    ground=candidate
save('events.json',events)
save('build.json',dict(check=check(ground),runs=len(runs(ground))))
np.savez_compressed(out/'surface.npz',ground=ground,wet=wet,exits=ex)
np.savez_compressed(out/'stages.npz',proposal=proposal,target=target)
save('hash.json',sha(out/'surface.npz'))
