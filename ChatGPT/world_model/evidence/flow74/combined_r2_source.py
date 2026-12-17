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
h1,q1,a1,r1=readback(B,1)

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
s2,_,_=solver.network(q,oldout.reshape(H,W),entry,exits,centers)
area2,bank2,k2=factors(q,s2)
assert np.all(np.isfinite(k)) and np.all(np.isfinite(k2)) and np.any(area!=area2)
# Deliberately block only the widest option on a synthetic cross-slope.
y,x=np.indices((80,80))
z=y.astype(float)*3
line=40*80+np.arange(12,68)
valid=np.ones_like(z,bool)
choices=list(options(line,z,z*0,1000))
assert len(choices)>1
cell=next(c for c in choices[0] if c not in choices[-1] and c not in line)
valid.flat[cell]=False
alternative=propose(line,valid,z,z*0,2.5)
assert alternative is not None and cell not in alternative
assert not admissible(line,np.array([line[0],line[-1]]),valid)
assert propose(line-36*80,valid,z,z*0,2.5) is None
rotation=[]
for dy,dx in [(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]:
    terrain=(dx*y-dy*x)*3./np.hypot(dx,dy)
    for steps in (21,int(np.ceil(1000/(49.8*np.hypot(dx,dy))))):
        path=40*80+40+np.arange(steps+1)*(80*dy+dx)
        alt=propose(path,np.ones_like(valid),terrain,z*0,2.5)
        rotation.append(dict(dy=dy,dx=dx,steps=steps,moved=alt is not None))
save('rotation.json',rotation)
def cells(row):
    y,x,v,w,_=row
    n=max(abs(y-v),abs(x-w))
    return y*W+x+np.arange(n+1)*(((v-y)//n)*W+(w-x)//n)
def axis(row):
    y,x,v,w,_=row
    return 'horizontal' if y==v else 'vertical' if x==w else 'diagonal'
# Read-only replay of first proposed moves. No landscape evolution.

inherited=np.zeros(q.size,bool)
for run in r:
    i=cells(run)
    if (q0[i[:-1]]==i[1:]).all():inherited[i]=True


# Reserve each accepted line before the next. Only the spine is represented.
reserved=spine.copy()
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
    recovered+=int(inherited[line[1:-1]].any())
assert np.array_equal(nextlink[nodes.ravel()],q0[nodes.ravel()])
assert reserved.flat[nextlink[reserved.ravel()]].all()
# The abandoned cells have no defined flow in this graph. Never route the free hillsides.
from regional import join
world=join(phys,within,centers,nextlink,entry,exits,ports)
n=len(q0)
for i,j in zip(ports['source'],ports['receiver']):
    k=world[n+i]
    goal=world[n+j] if within[j] else n+j
    seen=set()
    while k!=goal and k<n:
        assert k not in seen and reserved.flat[k]
        seen.add(k)
        k=world[k]
    assert k==goal
# Trace only reserved donors to exterior exits. Compare every original node.
root=nextlink.copy()
root[~reserved.ravel()]=np.flatnonzero(~reserved.ravel())
end=endpoints(root)
assert np.all(exits.flat[end[reserved.ravel()]]>=0)
assert np.array_equal(end[nodes.ravel()],endpoints(q0)[nodes.ravel()])
assert np.array_equal(nextlink[oldcross],oldq[oldcross])
idx=np.flatnonzero(reserved)
assert np.all(((idx%W<W//2)!=(nextlink[idx]%W<W//2))==oldcross[idx])
assert np.all(oldout[idx]==oldout[nextlink[idx]])
rows=[]
for run in r:
    ii=cells(run)
    if not (q0[ii[:-1]]==ii[1:]).all():continue
    kept=bool(reserved.flat[ii].all() and (nextlink[ii[:-1]]==ii[1:]).all())
    rows.append(dict(start=run[:2],present=kept,on_initial_spine=bool(spine.flat[ii].all())))
save('directed.json',rows)
save('combined.json',dict(tried=tried,moved=moved,recovered=recovered,ports=len(ports['source']),seam=int(oldcross.sum()),nodes=int(nodes.sum()),topology_only=True))
from upstream import check
prior,current=read(B/'compare_r3/out/comparison.json')[1:]
audit=E/'origin73/trace_r1/out'
delta=read(audit/'sections.json')['stable_all']['paired_change']
lineage=read(audit/'trace.json')['all']
wide=read(D/'hydro_r2/out/regional.json')
coverage=[wide['baseline'],wide['diagnostic']]
def review(cov):
    return check(prior,current,matched_depth_change=delta,ancestry={'inherited':lineage['same68']},coverage=cov,protected=False,holdout=False)
flags=review(coverage)
assert {x['topic'] for x in flags}=={'detail','form','erosion','inheritance','controls','transfer'}
assert 'regional' in {x['topic'] for x in review([dict(coverage[0],unknown=1)])}
save('upstream.json',flags)
