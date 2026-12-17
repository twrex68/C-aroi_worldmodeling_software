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

from world_model.production_research.valley_landscape import fabric
rng=np.random.default_rng(15059)
def field(*spec):return fabric(r.shape,50.,rng,spec)
def smooth(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)
def blur(a,s):return nd.gaussian_filter(a,s,mode='reflect')
def lower(a,b,s):return np.minimum(a,b)-.25*s*np.maximum(0.,1-abs(a-b)/s)**2
parent=nd.map_coordinates(z,24+(np.stack([Y,X])-mid)*50/step[:,None,None],order=3)
allcells=np.ones_like(wet)
# Smooth variations in resistance change the drainage distance to a divide.
# Propagate up from all channel elevations simultaneously. Do not superpose
# independently constructed banks or use an old upland as a cut surface.
rock=field((1700,.36),(650,.49),(260,.54),(115,.34))
wrinkles=field((320,3.3),(160,1.9),(75,.65))
structure=field((2500,14.),(900,11.),(440,6.))
drydist=nd.distance_transform_edt(~floor)
waterdist=nd.distance_transform_edt(~wet)
width=(2.8+4.4*np.exp(-waterdist/12))*np.exp(.36*np.tanh(rock))
grade=(.46+2.95*smooth((drydist-.45)/width))*np.exp(np.clip(rock,-1.45,.85))
# Include inherited controls in the slope calculation rather than piercing
# the completed divide with a narrow outlet.
anchors=floor|pinned
seed_height=np.where(pinned,ref,base)
rise=connected_surface(np.where(anchors,seed_height,-1000.),allcells,anchors,grade)
# Keep crest elevation variable where the nearest valley is far away.
ceiling=parent+65+.57*structure+6*np.tanh(rock)
upland=lower(blur(rise,1.6),ceiling,22.)
ramp=smooth((drydist-1)/6)
raw=rise+(upland-rise)*ramp+wrinkles*ramp
# Blend by distance to protected sample stencils rather than by district edge.
dist=nd.distance_transform_edt(~pinned)
mix=smooth(dist/np.maximum(1,np.minimum(16.,dist+drydist)))
raw=ref+(raw-ref)*mix
bank=nd.maximum_filter(base,3)
raw=np.maximum(raw,bank+.32)
raw[floor]=base[floor]
raw[pinned]=ref[pinned]
# Preserve an approach from the opposite side of each crossing. A shared
# arrival through another registered leg takes precedence over an extra donor.
incoming={p[-1] for p in paths.values()}|{first}
for i,u in ports.items():
    if u in incoming:continue
    dy=1 if rows[i]['inward'] else -1
    ys=[u+v*N+w for v in [-1,0,1] for w in [-1,0,1] if (r.flat[u+v*N+w]-760)*dy>0 and not floor.flat[u+v*N+w]]
    if ys:
        k=min(ys,key=lambda j:(bank.flat[j],raw.flat[j]))
        raw.flat[k]=max(bank.flat[k]+.04,base.flat[u]+.04)
# Every editable sample must descend on actual terrain. Restrict the flood
# to genuine controls. No district or review edge is a seed.
grade2=.21*np.exp(np.clip(field((425,.52),(150,.65),(65,.56)),-2,1.35))
grade2[(dist<10)|(drydist<2)]=1.e-10
locked=floor|pinned
ground=connected_surface(raw,allcells,locked,grade2)
def inspect_ground(a):
    y,x=np.divmod(route(np.pad(a,1,constant_values=np.inf))[1:-1,1:-1],N+2)
    rec=((y-1)*N+x-1).ravel()
    stuck=np.flatnonzero((rec==np.arange(a.size))&~(wet|ex).ravel())
    changes=[(int(u),int(v),int(rec[u])) for p in list(paths.values())+[prefix+[first]] for u,v in zip(p,p[1:]) if rec[u]!=v]
    return stuck,changes
stuck,changes=inspect_ground(ground)
if len(stuck):
    # Trace existing descending tails past protected approaches up to the first
    # lower level with an independent escape. Intersect neither new floors nor wet cells.
    save('fringe.json',stuck.tolist())
    oy,ox=np.divmod(route(g['ground']),1521)
    prev=np.arange(h.size).reshape(h.shape)
    prev[old]=(oy+200)*N+ox+200
    untouched=raw.copy()
    for u in stuck:
        assert pinned.flat[u] and not mask.flat[u]
        last=ground.flat[u]
        while True:
            j=prev.flat[u]
            if j==u or floor.flat[j] or pinned.flat[j]:break
            last=min(last-.001,ref.flat[j])
            raw.flat[j]=min(raw.flat[j],last)
            grade2.flat[j]=1e-10
            u=j
    # Extend low shoulders away from the actual fixed tails using the
    # same site resistance as the valley sides. Never lower a control.
    tails=raw<untouched
    if tails.any():
        bank_grade=(1.25+2.1*smooth(drydist/9))*np.exp(np.clip(rock*.42,-.7,.62))
        cap=connected_surface(np.where(tails,raw,-1000.),allcells,tails,bank_grade)
        shoulders=np.maximum(bank+.32,lower(raw,cap,4))
        mobile=~(locked|tails)
        raw[mobile]=shoulders[mobile]
    ground=connected_surface(raw,allcells,locked,grade2)
    stuck,changes=inspect_ground(ground)
pre=ground.copy()
if not len(stuck) and not changes:
    from world_model.production_research.rolling_divides import sculpt
    # Hold the existing descending continuation of every protected sample.
    # These local seeds are removed for readback on the whole domain.
    links=forest(pre,allcells,floor)[0].ravel()
    keep=locked.copy()
    active=np.flatnonzero(pinned)
    while active.size:
        active=np.unique(links[active])
        active=active[~keep.flat[active]]
        keep.flat[active]=True
    local=links.copy()
    local[keep.ravel()]=np.flatnonzero(keep)
    try:
        detailed,_,report=sculpt(pre,keep,local.reshape(r.shape),np.zeros_like(Y),np.s_[:,:],~keep,50.,15059)
        trial,diverted=inspect_ground(detailed)
        assert not len(trial) and not diverted and np.array_equal(detailed[keep],pre[keep])
        ground=detailed
        save('uplands.json',report)
    except (AssertionError,ValueError):
        save('hold.json',dict(reason=traceback.format_exc(),retained='pre'))
save('build.json',dict(pits=stuck.tolist(),diversions=changes,edges=int(ex.sum()),fixed=int(locked.sum()),
    raised=int((pre>raw).sum()),max_raise=float((pre-raw).max()),lift95=float(np.percentile(pre-raw,95)),pinned_changed=int((ground[pinned]!=ref[pinned]).sum())))
assert np.array_equal(ground[locked],raw[locked])
np.savez_compressed(out/'surface.npz',ground=ground,wet=wet,exits=ex)
np.savez_compressed(out/'stages.npz',proposal=raw,growth=rise,graded=pre)
save('hash.json',sha(out/'surface.npz'))
