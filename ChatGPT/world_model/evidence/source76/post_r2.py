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
declared.require_inside('lp',[3456,5472,4128,5856],root=R)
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

from world_model.evidence.e024rake47.survey import drainage,paths
from world_model.lp_level_plain_bindings import AcceptedPlains
from cearoi_native_geom_v1 import NativeTransform
box=[3648,5472,3744,5664]
top,left,bottom,right=box
sl=np.s_[top:bottom,left:right]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])

sys.path.insert(0,str(E/'basin68'))
from catchments import endpoints
from world_model.evidence.e024rake47.check import route
large=np.load(source('parent'),mmap_mode='r')[3456:4128,5472:5856].astype(float)
down=drainage(large)
roots=endpoints(down)
with np.load(source('partition')) as f:classes=f['cls'][3456:4128,5472:5856]
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
cloud={}
with np.load(A/'observations.npz') as obs:
    for key in ('source_mask','source_unfiltered'):
        y,x=np.where(obs[key])
        cloud[key]=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
cloud['D112']=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(np.subtract(b,a)))) for e in doc['edges'] for a,b in zip(e['native_yx'],e['native_yx'][1:])])

from scipy.spatial import cKDTree
pts=np.moveaxis(np.indices((384,192)),0,-1)+[3456,5472]
dist=np.min([cKDTree(p).query(pts,p=np.inf)[0] for p in cloud.values()],axis=0)

box=[3755,5544,3803,5592]
declared.require_inside('lp',box,root=R)
sl=np.s_[299:347,72:120]
assert dist[sl].min()>30 and np.all(classes[sl]>=4) and large[sl].min()>0
with np.load(source('blocks')) as f: assert f['instance'][39,57:59].tolist()==[24,23]
blocks=read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows']
for col,owner in [(57,24),(58,23)]:
    row=next(r for r in blocks if r[:2]==[39,col])
    assert row[2:4]==[f'LP-E{owner:03d}','D09'] and row[20]=='A1 rolling' and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
assert not any(m.any() for m in AcceptedPlains().window(box)[0].values())
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:assert not f['range_id'][3755:3803,5544:5592].any()
inside=np.zeros_like(large,bool);inside[sl]=True
ids=np.arange(large.size)
within=inside.ravel()
seam=within&within[down]&((ids%384<96)!=(down%384<96))
outward=within&~within[down]
inward=~within&within[down]

P=E/'ports69/plan_r1/out'
doc=read(checked(P/'binding.json','a821e15480c49e9399a9dd8fe56a482e0d27c41f1b249cc083eef4dfa6bc1a31'))
def load(name):
    key=name+'.npz'
    return dict(np.load(checked(P/key,doc['hashes'][key])))
plan=load('plan')
freeze=plan['freeze']
assert np.array_equal(large,plan['original']) and np.array_equal(roots,plan['terminal']) and np.array_equal(down,plan['down'])
def check_ports(h,q,t):
    for name,mask in [('seam',seam),('outward',outward),('inward',inward)]:
        edge=load(name)
        a,b=edge['source'],edge['receiver']
        assert np.array_equal(np.flatnonzero(mask),a)
        assert np.array_equal(q[a],b) and np.array_equal(t[a],edge['outlet'])
        assert np.array_equal(h.flat[a],edge['source_m']) and np.array_equal(h.flat[b],edge['receiver_m'])
        assert (h.flat[a]>h.flat[b]).all() and freeze[a].all() and freeze[b].all()
check_ports(large,down,roots)

import cearoi_metric_v1 as metric
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
yy,xx=np.indices(large.shape)
la,lo=tr.latlon(yy+3456,xx+5472)
def physical(h):
    nxt=ids.reshape(h.shape).copy()
    best=np.zeros_like(h)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy==dx==0:continue
            shift=lambda a:np.roll(a,(-dy,-dx),axis=(0,1))
            rate=(h-shift(h))/metric.gc_km(la,lo,shift(la),shift(lo))
            hit=rate>best
            best[hit]=rate[hit]
            nxt[hit]=(ids.reshape(h.shape)+dy*h.shape[1]+dx)[hit]
    nxt[[0,-1]]=ids.reshape(h.shape)[[0,-1]]
    nxt[:,[0,-1]]=ids.reshape(h.shape)[:,[0,-1]]
    return nxt.ravel()
def grid(h):return route(h).ravel()

V=E/'ports69/union_r2/out'
with np.load(checked(V/'saved.npz','39b349199b528f5da60aaecd24c624fda94beb5507b9cfd2236c20aebf55f975')) as f:
    parent=large.copy();parent[sl]=f['height']
    phys=physical(parent)
    assert np.array_equal(phys.reshape(large.shape)[sl],f['physical'])
assert np.array_equal(drainage(parent),down) and np.array_equal(physical(large),phys)
pterm=endpoints(phys)
disputed=within&(pterm!=roots)
assert disputed.sum()==14 and np.array_equal(parent.flat[disputed],large.flat[disputed])
with np.load(V/'metric_ports.npz') as f:
    assert np.array_equal(phys[f['source']],f['receiver'])
    assert np.array_equal(parent.flat[f['receiver']],f['receiver_m'])
    assert np.array_equal(parent.flat[f['source']],f['source_m'])
# Sample the existing planetary transform at subcell centres.
ny,nx=45,37
H,W=48*ny,48*nx
srcids=ids[within]
def center(i):
    y,x=np.divmod(i,384)
    return np.column_stack(((y-299)*ny+ny//2,(x-72)*nx+nx//2))
C=center(srcids)
def endpoint(i):
    return (int(i//384)+3456,int(i%384)+5472)

from world_model.evidence.fine70.graded_reaches import receivers
F=E/'fine70/plan_r1/out'
ports=dict(np.load(checked(F/'ports.npz',read(F/'plan.json')['hash'])))
ys=np.arange(H)[:,None]/ny+3755-(ny//2)/ny
xs=np.arange(W)[None,:]/nx+5544-(nx//2)/nx
start,finish=center(ports['source']),center(ports['receiver'])

K=E/'fine70'
orig=np.load(checked(K/'build_r3/out/surface.npy','807ba5fd7d24f9a828583e294b0ff1d3d9b8231d45d50248166889db3b9286c1'))
with np.load(checked(K/'verify_r3/out/network.npz','6dbff1f9c9620b31422d56d04bd28e797412b0fb5cfa98956d2120fcdfa520f5')) as f:
    oldq=f['receiver'];oldout=f['terminal'];oldarea=f['area']
with np.load(checked(K/'build_r3/out/controls.npz','bcd5cc3bcb47b2e555bddce8764f633b01167d847b1b5b2556c35da7502c98c8')) as f:
    exits=f['exits'];entry=f['entry']
centers=C[:,0]*W+C[:,1]
oldcross=(np.arange(orig.size)%W<W//2)!=(oldq%W<W//2)

from world_model.evidence.migrate72 import bounded as solver
from numba import njit
from collections import Counter
A=E/'erosion71'
B=E/'migrate72'
def readback(folder,n=3):
    b=folder/f'build_r{n}/out'
    v=folder/f'verify_r{n}/out'
    h=np.load(checked(b/'surface.npy',read(b/'hash.json')))
    with np.load(v/'network.npz') as f:
        assert np.array_equal(f['terminal'],oldout)
        return h,f['receiver'],f['area'],read(v/'runs.json')
h0,q0,a0,r0=readback(A)
h,q,a,r=readback(B)


sys.path.insert(0,str(E/'flow74'))
from regional import areas,accumulate,join,regional
# Verify a path which leaves and enters again, including incoming uncertainty.
mass,u=accumulate(np.array([3,2,2,1]),np.array([2.,3.,4.,1.]),np.array([1,0,0,0]))
assert mass.tolist()==[2,6,10,3] and u.all()
try:accumulate(np.array([1,0]),np.ones(2),np.zeros(2))
except ValueError:pass
else:raise AssertionError('cycle not detected')
coarse=areas(tr,metric.RADIUS_KM,np.arange(673)+3455.5,np.arange(385)+5471.5)
fine=areas(tr,metric.RADIUS_KM,np.arange(H+1)/ny+3754.5,np.arange(W+1)/nx+5543.5)
edge=np.zeros(large.shape,bool)
edge[[0,-1]]=True
edge[:,[0,-1]]=True
from regional import uncertain_sources
edge=uncertain_sources(parent,np.ones(parent.shape,bool))
def strip(up):
    z=np.zeros((13,11))
    z[:,5]=np.arange(13,0,-1) if up else np.arange(13)
    domain=np.ones(z.shape,bool)
    seed=uncertain_sources(z,domain).reshape(z.shape)
    assert bool(seed[1,5])==up
    assert not seed[6,5]
    return seed
strip(True);strip(False)

# Independent exterior inputs, stopped on first ingress. Compare fine-only propagation.
src=ports['source'][entry[entry>=0]]
stop=phys.copy()
stop[within|within[phys]]=ids[within|within[phys]]
outside,unknown=accumulate(stop,coarse*(~within),edge)

from approach import admissible,options
from supported import propose
from drivers import drivers
spine,nodes,guard=solver.network(q0,oldout.reshape(H,W),entry,exits,centers)
strata=solver.fabric(h.shape,50.,np.random.default_rng(16122026),[(570.,.8),(175.,.45),(75.,.18)])
lat,lon=tr.latlon(ys,xs)
def factors(q,mask):
    step=metric.gc_km(lat,lon,lat.flat[q].reshape(h.shape),lon.flat[q].reshape(h.shape))*1000
    step[exits>=0]=50.
    return drivers(phys,within,centers,q,entry,exits,ports,coarse,fine,edge,mask,guard,strata,step)
area,bank,k=factors(q0,spine)
# Reserve each accepted line before the next. Only the spine is represented.
reserved=spine.copy()
bed0=np.where(spine,h0,np.nan)
bed=bed0.copy()
destination=np.arange(h0.size)
offset=np.zeros((2,H,W))
fraction=np.zeros(h0.size)
interior=np.zeros(h0.size,bool)
def stations(line):
    return np.r_[0.,np.cumsum(metric.gc_km(lat.flat[line[:-1]],lon.flat[line[:-1]],lat.flat[line[1:]],lon.flat[line[1:]]))]

clear=np.zeros_like(spine)
nextlink=q0.copy()
moved=recovered=tried=0
for first in np.flatnonzero(nodes):
    route=[first,int(q0[first])]
    while not nodes.flat[route[-1]]:route.append(int(q0[route[-1]]))
    if len(route)<11:continue
    line=np.array(route[2:-2])
    y,x=np.divmod(line,W)
    top=max(1,y.min()-10);bottom=min(H-1,y.max()+11)
    left=max(1,x.min()-10);right=min(W-1,x.max()+11)
    if not (top<=y.min() and y.max()<bottom and left<=x.min() and x.max()<right):continue
    tried+=1
    crop=np.s_[top:bottom,left:right]
    reserved.flat[line]=False
    clear[crop]=~nd.maximum_filter(reserved[top-1:bottom+1,left-1:right+1],3)[1:-1,1:-1]
    clear.flat[line[[0,-1]]]=True
    path=propose(line,clear,h0,strata,area.flat[line[0]])
    clear[crop]=False
    if path is None:
        reserved.flat[line]=True
        continue
    assert not nodes.flat[path].any()
    assert not reserved.flat[path].any()
    reserved.flat[path]=True
    nextlink[path[:-1]]=path[1:]
    moved+=1
    s,t=stations(line),stations(path)
    # Transport the original descending longitudinal profile at normalized distance.
    s/=s[-1]
    t/=t[-1]
    bed.flat[line]=np.nan
    bed.flat[path]=np.interp(t,s,h0.flat[line])
    assert (np.diff(bed.flat[path])<0).all()
    for component,(srcxy,dstxy) in enumerate(zip(np.divmod(line,W),np.divmod(path,W))):
        offset[component].flat[path]=np.interp(t,s,srcxy)-dstxy
    u=np.interp(s,t,np.arange(len(t)))
    fraction[line]=u-np.floor(u)
    interior[line[6:-6]]=True
    destination[line]=path[np.floor(u).astype(int)]

assert moved==2786 and np.array_equal(reserved,np.isfinite(bed))
assert np.array_equal(bed[nodes],bed0[nodes])
sys.path.insert(0,str(D.parents[1]/'loop/canyon_references'))
from measure import paint
from upstream import check
from world_model.evidence.erosion71.incision import incision,condition
resistance=.14*np.exp(.6*np.clip(strata,-2,2))
uplift=.95*np.minimum(1.,nd.distance_transform_edt(~guard)/15.)
dry=exits.ravel()<0
n=h0.size
inds=np.arange(n)
# Precompute undirected lengths once. Compare saved C-068 receivers before treatment.
grid=inds.reshape(h0.shape)
edges=[]
for i,j in [(0,1),(1,0),(1,1),(1,-1)]:
    u=np.s_[0:H-i,max(0,-j):W-max(j,0)]
    v=np.s_[i:H,max(0,j):W-max(-j,0)]
    edges.append((u,v,metric.gc_km(lat[u],lon[u],lat[v],lon[v])))
from selective import choose,carve
def route_grid(z):return choose(z,edges,exits>=0,q0)
assert np.array_equal(route_grid(h0),q0)
def controls(z,links):
    flags={}
    flags['sinks']=int((z.ravel()[dry]<=z.flat[links[dry]]).sum())
    flags['height']=int((z[nodes]!=h0[nodes]).sum())
    cross=(inds%W<W//2)!=(links%W<W//2)
    flags['seam']=int(((oldcross!=cross)|(oldcross&(links!=oldq))).sum())
    flags['labels']=int((oldout!=oldout[links]).sum())
    if flags['sinks']:return flags
    world=join(phys,within,centers,links,entry,exits,ports)
    e=endpoints(world)
    flags['outlet']=int((e[:n]-n!=oldout).sum()+(e[n:]-n!=pterm).sum())
    missed=0
    for i,j in zip(ports['source'],ports['receiver']):
        k=world[n+i]
        goal=world[n+j] if within[j] else n+j
        while k!=goal and k<n:k=world[k]
        missed+=int(k!=goal)
    flags['missed']=missed
    return flags

def inputs(links,mask,regional_area):
    if regional_area:return factors(links,mask)
    local,_=accumulate(links,fine,np.zeros(n,bool))
    local=local.reshape(h0.shape)
    step=metric.gc_km(lat,lon,lat.flat[links].reshape(h.shape),lon.flat[links].reshape(h.shape))*1000
    step[exits>=0]=50.
    k=5.*np.sqrt(local)*50./step*np.exp(-.35*np.clip(strata,-2.,2.))
    k[exits>=0]=0
    return local,mask&~guard&(local>=1.),k
local0,_,_=inputs(q0,spine,False)
idx=np.flatnonzero(spine.ravel()&(area.ravel()>=1.)&(area.ravel()<10.)&~guard.ravel())
y,x=np.divmod(idx,W)
idx=idx[(x>12)&(x<W-13)&(y>12)&(y<H-13)]
groups=dict(all=np.ones(len(idx),bool),moving=destination[idx]!=idx,stationary=destination[idx]==idx,imported=(area.flat[idx]-local0.flat[idx])>1.e-6)
def section(where,links):
    target=where
    for _ in range(5):target=links[target]
    mid=np.array(np.divmod(where,W))
    dy,dx=np.array(np.divmod(target,W))-mid
    norm=np.array([-dx,dy])/np.maximum(1.,np.hypot(dy,dx))
    def sample(z,offset):
        return nd.map_coordinates(z,mid+offset*norm,order=1)
    def measure(z,light=False):
        depth=(sample(z,-4)+sample(z,4))*.5-z.flat[where]
        if not light:return depth
        luminance=np.asarray(paint(z)).mean(axis=2)
        return depth,abs(sample(luminance,-2.5)-sample(luminance,2.5))
    return measure
original=section(idx,q0)
following=section(destination[idx],nextlink)
d0,l0=original(h0,True)
def stats(values):
    return {key:dict(median=float(np.median(values[g])),mean=float(np.mean(values[g]))) for key,g in groups.items() if g.any()}
save('base.json',dict(counts={k:int(g.sum()) for k,g in groups.items()},depth=stats(d0),contrast=stats(l0)))
def bank_term(surface,wet,level):
    support=nd.gaussian_filter(wet.astype(float),2.5)
    mean=nd.gaussian_filter(np.where(wet,level,0.),2.5)/np.maximum(support,.001)
    return np.minimum(.27,1.6*support)*np.maximum(surface-mean,0.)*(support>.001)


# Compare true physical support to local accumulation on the same graph.
def inspect(z,active,planned):
    links=route_grid(z)
    safety=controls(z,links)
    reg,wet,k=inputs(links,active,True)
    local,wet0,k0=inputs(links,active,False)
    imported=reg-local>1e-6
    world=join(phys,within,centers,links,entry,exits,ports)
    full,_=regional(world,within,coarse,fine,edge)
    weights=fine.copy()
    weights[entry.ravel()>=0]+=full[n+src]
    test,_=accumulate(links,weights,np.zeros(n,bool))
    diff=float(abs(test-reg.ravel()).max())
    assert diff<1.e-7
    mismatched=(links!=planned)&active.ravel()
    result=dict(checks=safety,imported=int(imported.sum()),unlocked=int((imported&~active).sum()),unlocked_k=int(((abs(k-k0)>1.e-10)&~active).sum()),bank_changes=int((wet!=wet0).sum()),route_mismatches=int(mismatched.sum()),reentry_error=diff)
    return result,links

def transported():
    # Inverse displacement of adjacent slopes. Average competing influences,
    # preserve exact bed elevations and taper outside local support.
    weight=nd.gaussian_filter(reserved.astype(float),3.)
    field=np.indices(h0.shape,dtype=float)
    for j in range(2):
        shift=nd.gaussian_filter(offset[j],3.)/np.maximum(weight,.025)
        field[j]+=shift
    # Integrate the inverse displacement as a stationary velocity. Reject any
    # sampled grid with an inverted or near-degenerate footprint.
    grid0=np.indices(h0.shape,dtype=float)
    velocity=field-grid0
    def triangles(p):
        a=p[:,:-1,:-1]; b=p[:,1:,:-1]; c=p[:,1:,1:]; d=p[:,:-1,1:]
        def det(x,y):return x[0]*y[1]-x[1]*y[0]
        return min(float(det(b-a,c-a).min()),float(det(c-a,d-a).min()),
                   float(det(b-a,d-a).min()),float(det(c-b,d-b).min()))
    for scale in (1.,.75,.5,.25):
        field=grid0+velocity*(scale/16.)
        for _ in range(4):
            field=np.stack([nd.map_coordinates(component,field,order=1,mode='nearest') for component in field])
        minimum=triangles(field)
        if minimum>.05:break
    else:raise ValueError('Unsafe deformation')
    yy1,yx=np.gradient(field[0])
    xy,xx1=np.gradient(field[1])
    determinant=yy1*xx1-yx*xy
    save('distortion.json',dict(scale=scale,minimum_triangle=minimum,folds=int((determinant<=0).sum()),minimum=float(determinant.min()),compressed=int((determinant<.5).sum())))
    return nd.map_coordinates(h0,field,order=1,mode='nearest')
# Continuous arc-length correspondence. Use a tangent over a ~250-350 m baseline.
def physical_section(starts,frac,network):
    pos=np.array(np.divmod(starts,W))
    mid=pos+frac*(np.array(np.divmod(network[starts],W))-pos)
    j=starts
    for _ in range(5):j=network[j]
    vec=np.array(np.divmod(j,W))-mid
    def sample(field):return nd.map_coordinates(field,mid,order=1)
    step_y=sample(np.pad(edges[1][2],((0,1),(0,0)),mode='edge'))*1000
    step_x=sample(np.pad(edges[0][2],((0,0),(0,1)),mode='edge'))*1000
    dy,dx=vec*[step_y,step_x]
    normal=np.array([-dx/step_y,dy/step_x])*200/np.maximum(1.,np.hypot(dy,dx))
    def section(z):
        return np.array([nd.map_coordinates(z,mid+sign*normal,order=1)-sample(z) for sign in (-1,1)])
    return section

srcview=physical_section(idx,np.zeros(len(idx)),q0)
dstview=physical_section(destination[idx],fraction[idx],nextlink)
reference=srcview(h0)
clean=interior[idx]&groups['moving']
j=destination[idx].copy()
for _ in range(6):
    clean&=~nodes.flat[j]
    j=nextlink[j]
def compare(view,z):
    d=view(z)-reference
    return dict(left=float(np.mean(d[0,clean])),right=float(np.mean(d[1,clean])),median=float(np.median(d[:,clean].mean(axis=0))),mae=float(abs(d[:,clean]).mean()))
save('sampling.json',dict(total=len(idx),unique=len(np.unique(destination[idx])),clean=int(clean.sum()),sampling_only=compare(dstview,h0)))

def inspect_form(z,links,view):
    # Keep historical 400 local-cell definition for direct comparison only.
    counts,n1=solver.count(links,np.ones(n,bool),~dry)
    assert n1==n
    ch=dict(zip(*[b.tolist() for b in (np.flatnonzero((counts>=400)&dry),links[(counts>=400)&dry])]))
    runs=[]
    for i,j in ch.items():
        step=j-i
        if ch.get(i-step)==i:continue
        u=i
        while ch.get(u)==u+step:u+=step
        if abs(u-i)<13*abs(step):continue
        length=float(metric.gc_km(lat.flat[i],lon.flat[i],lat.flat[u],lon.flat[u])*1000)
        if length>=1000:runs.append(length)
    image=np.asarray(paint(z)).mean(axis=2)
    l,r=view(image)
    return dict(brightness=float(abs(l-r)[clean].mean()),depth_m=float(np.median(view(z).mean(axis=0)[clean])),straight=len(runs),longest_m=max(runs,default=0))
prior=inspect_form(h0,q0,srcview)
coverage=read(E/'flow74/hydro_r2/out/regional.json')
summary={'prior':prior}
save('locks.json',dict(imported=int((area-local0>1e-6).sum()),algorithm_only=int(((area-local0>1e-6)&spine&~nodes).sum()),at_nodes=int(((area-local0>1e-6)&nodes).sum())))
for name in ['profile']:
    if name=='identity':
        source=nd.map_coordinates(h0,np.indices(h0.shape),order=1)
        mask,level,planned,view=spine,bed0,q0,srcview
    else:
        source=transported() if name=='profile' else np.where(spine&~reserved,nd.gaussian_filter(h0,2.),h0)
        mask,level,planned,view=reserved,bed,nextlink,dstview
    placed=np.where(mask,level,source)
    z=condition(placed,level,resistance)
    result,links=inspect(z,mask,planned)
    result.update(placed=compare(view,placed),conditioned=compare(view,z),condition_max=float(abs(placed-z).max()))
    save(name+'.json',result)
    if any(result['checks'].values()):continue
    _,_,strength=inputs(links,mask,True)
    target=incision(z,links,strength.ravel(),uplift.ravel(),mask.ravel())
    smoothed=target+.28*(nd.gaussian_filter(z,1.25)-z)
    final=condition(smoothed,level,resistance)
    final_checks,last=inspect(final,mask,planned)
    assert not any(final_checks['checks'].values())

    assert np.array_equal(choose(final,edges[::-1],exits>=0,q0),last)
    assert np.array_equal(last[mask.ravel()],planned[mask.ravel()])
    full,unknown=regional(join(phys,within,centers,last,entry,exits,ports),within,coarse,fine,edge)
    assert not unknown[:n].any()
    incoming=np.zeros(n)
    incoming[entry.ravel()>=0]=full[n+src]
    run=metric.gc_km(lat.ravel(),lon.ravel(),lat.flat[last],lon.flat[last])
    run[~dry]=.05
    free=mask&~nodes
    save('locked.json',dict(controls=final_checks,form=inspect_form(final,last,view),prior=prior))
    local,local_area,local_info=carve(final,last,edges,exits>=0,free,fine,np.zeros(n),run,strata)
    trial,total,info=carve(final,last,edges,exits>=0,free,fine,incoming,run,strata)
    assert np.allclose(total,full[:n],atol=1.e-9,rtol=1.e-12)
    assert not any(controls(trial,last).values())
    # Independent forward physical routing. Prefer the reference only on exact ties.
    alt=receivers(trial,tr,metric.gc_km,ys,xs,exits)
    diff=np.flatnonzero(alt!=last)
    def rate(j):
        return (trial.flat[diff]-trial.flat[j])/metric.gc_km(lat.flat[diff],lon.flat[diff],lat.flat[j],lon.flat[j])
    assert np.array_equal(rate(alt[diff]),rate(last[diff]))
    refraw=receivers(final,tr,metric.gc_km,ys,xs,exits)
    save('raw.json',dict(before=controls(final,refraw),after=controls(trial,alt),before_exit=int((endpoints(refraw)!=endpoints(last)).sum()),after_exit=int((endpoints(alt)!=endpoints(last)).sum()),changed_raw=int((refraw!=alt).sum())))
    alt[diff]=last[diff]
    assert np.array_equal(alt,last)
    assert np.array_equal(trial[nodes],h0[nodes])
    form=inspect_form(trial,last,view)
    imported=(total-local_area>1.e-7)&free.ravel()
    info.update(local=local_info,imported_free=int(imported.sum()),imported_responding=int(((final.ravel()>trial.ravel())&imported).sum()),area_sensitivity=int((abs(trial-local)>1.e-10).sum()),supply_max_km2=float(total.max()),controls=controls(trial,last),ties=len(diff),form=form,paired=compare(view,trial),checks=check(prior,form,matched_depth_change=compare(view,trial)['median'],ancestry={'inherited':sum(all(last[i]==i+step for i in range(y*W+x,v*W+w,step)) for y,x,v,w,_ in r0 for step in [(v*W+w-y*W-x)//max(abs(v-y),abs(w-x))])},coverage=[coverage['baseline'],coverage['diagnostic']],protected=False,holdout=False))
    save('main.json',info)

    # Restrict erosion to the 1 km2 diagnostic network. Compare identical masks.
    # Hold any donor that could cross to a different exit or cross the district seam.
    catch=endpoints(last).reshape(h.shape)
    fence=nd.maximum_filter(catch,3)!=nd.minimum_filter(catch,3)
    required=mask|fence|guard
    channel_free=free&(total.reshape(h.shape)>=1.)
    for mode,hold in [('selective',required)]:
        def solve(supply):
            return carve(final,last,edges,exits>=0,channel_free,fine,supply,run,strata,hold)
        reduced,_,base_request,base_cut,_=solve(np.zeros(n))
        adjusted,_,request,cut,later=solve(incoming)
        protection=controls(adjusted,later)
        # Check independent slope choices before matching exact ties.
        raw=receivers(adjusted,tr,metric.gc_km,ys,xs,exits)
        ix=np.flatnonzero(raw!=later)
        def slope(j):
            return (adjusted.flat[ix]-adjusted.flat[j])/metric.gc_km(lat.flat[ix],lon.flat[ix],lat.flat[j],lon.flat[j])
        assert np.array_equal(slope(raw[ix]),slope(later[ix]))
        assert np.array_equal(choose(adjusted,edges,exits>=0,last),later)
        imp=channel_free.ravel()&imported
        report=dict(eligible=int(channel_free.sum()),changed=int((cut>0).sum()),new_links=int((later!=last).sum()),different_exits=int((endpoints(later)!=endpoints(last)).sum()),controls=protection,raw_controls=controls(adjusted,raw),raw_changed_exit=int((endpoints(raw)!=endpoints(last)).sum()),ties=len(ix),imported=int(imp.sum()),area_effect=int((abs(cut-base_cut)>1e-10).sum()),requested_mean=float(request[imp].mean()),cut_mean=float(cut[imp].mean()),max_cut=float(cut.max()),form=inspect_form(adjusted,later,view))
        assert not any(report['raw_controls'].values()) and not report['raw_changed_exit']
        new_world=join(phys,within,centers,later,entry,exits,ports)
        fresh,missing=regional(new_world,within,coarse,fine,edge)
        assert not missing[:n].any()
        newin=np.zeros(n)
        newin[entry.ravel()>=0]=fresh[n+src]
        check_area,_=accumulate(later,fine+newin,np.zeros(n,bool))
        assert np.allclose(check_area,fresh[:n],atol=1.e-9,rtol=1.e-12)
        assert np.allclose(fresh[n+src],incoming[entry.ravel()>=0])
        crossing=(check_area>=1.)!=(total>=1.)
        inherited=sum(all(later[i]==i+step for i in range(y*W+x,v*W+w,step)) for y,x,v,w,_ in r0 for step in [(v*W+w-y*W-x)//max(abs(v-y),abs(w-x))])
        report['inherited']=inherited
        after=report['form']
        report.update(changed_area=int((abs(check_area-total)>1.e-9).sum()),threshold_changes=int(crossing.sum()),eligible_change=int((crossing&free.ravel()).sum()),recomputed_max=float(check_area.max()),unchanged_ingress=True,flags=check(prior,after,matched_depth_change=compare(view,adjusted)['median'],ancestry={'inherited':inherited},coverage=[coverage['baseline'],coverage['diagnostic']],protected=False,holdout=False))
        save(mode+'.json',report)
        assert not any(protection.values()) and not report['different_exits']
    # Two sources converge before reaching the terminal, with unequal sources.
    received,_=accumulate(np.array([2,2,3,3]),np.array([3.,5.,1.,2.]),np.zeros(4,bool))
    assert received.tolist()==[3.,5.,9.,11.]
    z=np.array([[1.,2.,1.]])
    tt=np.array([[True,False,True]])
    fork=[(np.s_[:,:-1],np.s_[:,1:],1.)]
    pref=np.array([0,2,2])
    assert choose(z,fork,tt,pref)[1]==2
    z[0,2]=np.nextafter(1.,2.)
    assert choose(z,fork,tt,pref)[1]==0
    save('fixtures.json',dict(merge=received.tolist(),tie_and_ulp=True))
