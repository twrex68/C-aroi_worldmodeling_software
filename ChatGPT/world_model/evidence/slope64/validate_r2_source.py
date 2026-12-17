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
declared.require_inside('lp',[4048,3744,4113,3764],root=R)
for p,d in read(D/'inputs.json').items():
    checked(D/p,d)
# Require clearance of the whole test support in both registered observation layers.
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
sight={}; extra=np.zeros((65,20),bool)
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        yy,xx=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([xx,yy])-M[:,2,None])[::-1].T*2
        close=p[np.all((p>=[4044,3740])&(p<[4117,3768]),axis=1)]
        for y0,x0 in np.floor(close).astype(int):
            extra[max(0,y0-4048-4):y0-4048+5,max(0,x0-3744-4):x0-3744+5]=True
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

V=E/'grade62'
with np.load(V/'build_r2/out/surface.npz') as f:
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
from valley_sides import shape,restore
from world_model.evidence.e024rake47.trace_network import count
from world_model.evidence.e024rake47.check import route
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def links(z):
    w=z.shape[1]
    y,x=np.divmod(route(np.pad(z,1,constant_values=np.inf))[1:-1,1:-1],w+2)
    return ((y-1)*w+x-1).ravel()
def graph(z,term):
    q=links(z)
    q[term.ravel()]=np.flatnonzero(term)
    area,n=count(q,np.ones(z.size,bool),term.ravel())
    assert n==z.size and area[term.ravel()].sum()==z.size
    return q,area
save('module.json',sha(D/'valley_sides.py'))

assert sha(D/'valley_sides.py')==read(D/'synthetic_r1/out/module.json')
sys.path.insert(0,str(W/'loop/canyon_references'))
from measure import paint
def run(name,parent,term,locks,water,region,prior_links=None):
    q,area=graph(parent,term)
    if prior_links is not None:assert np.array_equal(q,prior_links)
    base=parent.copy()
    h=shape(base,q,area,locks,50.)
    assert np.array_equal(parent,base)
    view=np.zeros_like(water)
    view[region]=True
    sample=nd.minimum_filter(view,21,mode="constant",cval=0)&~water
    sample[:10]=sample[-10:]=False
    sample[:,:10]=sample[:,-10:]=False
    def relief(a):
        span=nd.maximum_filter(a,21)-nd.minimum_filter(a,21)
        y,x=np.indices(a.shape)
        cy,cx=np.mean(np.nonzero(view),axis=1)
        return np.array([np.median(span[s]) for s in (sample,sample&(y<cy)&(x<cx),sample&(y>cy)&(x>cx))])
    original=relief(parent)
    drift=np.max(abs(relief(h)/original-1))
    factor=min(1.,.008/max(drift,1e-12))
    if factor<1:
        h=parent+factor*(h-parent)
        restore(parent.ravel(),h.ravel(),q,term.ravel(),parent.shape[1])
    final=relief(h)
    recalc=links(h)
    recalc[term.ravel()]=np.flatnonzero(term)
    assert np.array_equal(recalc,q) and np.array_equal(h[locks],parent[locks])
    assert np.all(h.ravel()[~term.ravel()]>h.ravel()[q[~term.ravel()]])
    N=parent.shape[1]
    sample=view&~water
    centers=np.flatnonzero((area>=400)&(area<4000)&~nd.maximum_filter(water,11).ravel()&sample.ravel())
    legacy=q
    ahead=centers.copy()
    for _ in range(5):ahead=legacy[ahead]
    yx=np.array(np.divmod(centers,N))
    dy,dx=np.array(np.divmod(ahead,N))-yx
    v=np.array([-dx,dy])/np.maximum(1,np.hypot(dx,dy))
    def section(z,img):
        def sides(field,d):
            return [nd.map_coordinates(field,yx+sign*d*v,order=1) for sign in (1,-1)]
        light=img.astype(float).mean(axis=2)
        a,b=np.mean([sides(light,d) for d in (1.5,2.5,3.5)],axis=0)
        return np.abs(a-b),np.mean(sides(z,4),axis=0)-z.flat[centers]
    
    a,b=section(parent,np.array(paint(parent)))
    c,e=section(h,np.array(paint(h)))
    result=dict(cells=parent.size,changed=int((h!=parent).sum()),max_m=float(abs(h-parent).max()),locked=int(locks.sum()),flow_changes=int((q!=recalc).sum()),strength=float(factor),relief=[original.tolist(),final.tolist()],drift=float(np.max(abs(final/original-1))),stations=len(a),contrast=[float(a.mean()),float(c.mean())],depth=[float(np.median(b)),float(np.median(e))],stronger=int((c>a).sum()),weaker=int((c<a).sum()))
    save(name+'.json',result)
    assert np.any(h!=parent) and result['drift']<.01
    assert np.isfinite(h).all() and result['contrast'][1]>result['contrast'][0] and result['depth'][1]>result['depth'][0]
    if name=='E031':
        official=read(V/'verify_r1/out/results.json')['metrics']
        assert np.array_equal(original,[official[key]['median_m'] for key in ('all','northwest','southeast')])
        sys.path.insert(0,str(E/'wide49'))
        from world_model.evidence.reach55.readback import relief as reference_relief
        observed=reference_relief(h[region],water[region])
        assert np.array_equal(final,[observed[key]['median_m'] for key in ('all','northwest','southeast')])
        saved=read(E/'basin57/verify_r1/out/results.json')['stats']
        save('historical.json',dict(metrics=observed,texture=observed['southeast']['fine_m'][0]<=1.02*saved['C051']['southeast']['fine_m'][0],relief=all(abs(observed[k]['median_m']/saved[t][k]['median_m']-1)<.05 for k in observed for t in ('C050','C051'))))
    return h
lock=wet|ex|pinned
lock.flat[prefix]=True
for u in ports.values():lock.flat[trace(legacy,u)]=True
result=run('E031',before,wet|ex,lock,wet,np.s_[560:-560,560:-560],legacy)
checks=read(V/'verify_r1/out/crossings.json')
for d in checks:
    u=ports[d['id']]
    path=trace(legacy,u)
    assert result.flat[u]==d['target_m'] and list(divmod(path[-1],N))==d['end']
    assert np.array_equal(result.flat[path],before.flat[path])
assert len(checks)==103
save('protected.json',dict(crossings=len(checks),exact_wet=int(wet.sum()),masks=list(masks),extra_excluded_native=int(extra.sum())))
source=R/'ChatGPT/world_model/evidence/jn21/candidate_r1/out/PLAIN.npy'
plain=np.load(checked(source,read(E/'jn21/candidate_r1/out/GENERATION.json')['plain_sha256']))
with np.load(E/'e024rake47/build_r2/out/SURFACE.npz') as f:
    for name in ('rolling','level'):
        d={k[len(name)+1:]:f[k] for k in f if k.startswith(name+'_')}
        y0,x0=d['origin']
        region=np.s_[y0:y0+641,x0:x0+641]
        model=plain.copy()
        water=np.zeros_like(model,bool)
        water[region]=d['wet']
        model[region]=np.where(d['wet'],d['stage'][d['station']],d['ground'])
        original_q=route(model).ravel()
        term=(original_q==np.arange(model.size)).reshape(model.shape)
        lock=np.ones_like(water)
        lock[region]=~d['mobile']|~d['editable']|d['wet']
        lock[region][tuple(d['axis'].T)]=True
        lock|=term|extra.repeat(45,0).repeat(39,1)
        trial=run(name,model,term,lock,water,region,original_q)
        assert np.array_equal(route(trial).ravel(),original_q)
for p,d in read(D/'inputs.json').items():checked(D/p,d)
save('complete.json',dict(inputs_exact=True,flows_exact=True))
