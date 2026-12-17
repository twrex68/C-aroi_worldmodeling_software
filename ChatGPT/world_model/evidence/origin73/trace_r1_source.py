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
spine,nodes,guard=solver.network(q0,oldout.reshape(H,W),entry,exits,centers)
pins=guard|(entry>=0)|(exits>=0)
pins.flat[centers]=True
junction=nodes&~pins
def cells(row):
    y,x,v,w,_=row
    n=max(abs(y-v),abs(x-w))
    return y*W+x+np.arange(n+1)*(((v-y)//n)*W+(w-x)//n)
def axis(row):
    y,x,v,w,_=row
    return 'horizontal' if y==v else 'vertical' if x==w else 'diagonal'
# Read-only replay of first proposed moves. No landscape evolution.
tried=np.zeros(h.size,bool);accepted=tried.copy()
bend=solver.bend
def observe(line,*args):
    alt=bend(line,*args)
    tried[line[1:-1]]=True
    if alt is not None and len(alt)>=3 and not np.array_equal(alt,line):accepted[line[1:-1]]=True
    return alt
solver.bend=observe
strata=solver.fabric(h.shape,50.,np.random.default_rng(16122026),[(570.,.8),(175.,.45),(75.,.18)])
_,stats=solver.relocate(h0,q0,spine,nodes,h0,strata,a0)
assert stats['changed']==read(B/'build_r3/out/evolution.json')[0]['changed']
solver.bend=bend
# Separate local and external flow. Stop outside flow at first entry, excluding returning interior cells.
src=ports['source'][entry[entry>=0]]
assert np.array_equal(np.sort(src),np.flatnonzero(~within&within[phys]))
ext,n=solver.count(phys,~within,(phys==ids)|within[phys])
assert n==int((~within).sum())
@njit
def propagate(q,z,extra,wet):
    for i in np.argsort(z)[::-1]:
        if not wet[i]:extra[q[i]]+=extra[i]
    return extra
extra=np.zeros(q.size,np.int64)
extra[entry.ravel()>=0]=ext[src]*ny*nx
added=int(extra.sum())
extra=propagate(q,h.ravel(),extra,exits.ravel()>=0)
assert extra[exits.ravel()>=0].sum()==added
save('flow.json',dict(entries=len(src),exterior_cells=int(ext[src].sum()),largest=int(ext[src].max()),local=H*W,added=added,affected=int((extra>0).sum()),over_threshold=int(((extra>0)&(a<400)).sum()),channel=int((a>=400).sum()),double=int(((a>=400)&(extra>=a)).sum())))
rows=[]
for run in r:
    path=cells(run);i=path[:-1];j=path[1:]
    assert np.array_equal(q[i],j)
    rows.append(dict(start=run[:2],direction=axis(run),length=run[-1],same67=bool((oldq[i]==j).all()),same68=bool((q0[i]==j).all()),same_trial=bool((q1[i]==j).all()),external=bool(extra[path].any()),junction=bool(junction.flat[path].any()),pin=bool(pins.flat[path].any()),spine=bool(spine.flat[path].all()),tried=bool(tried[path].any()),accepted=bool(accepted[path].any()),fall=float(h.flat[path[0]]-h.flat[path[-1]])))
save('rows.json',rows)
summary={}
for name,subset in [('all',rows),('inherited',[v for v in rows if v['same68']]),('new',[v for v in rows if not v['same68']])]:
    summary[name]=dict(n=len(subset),direction=Counter(z['direction'] for z in subset),**{k:sum(z[k] for z in subset) for k in list(rows[0])[3:-1]})
summary['directions']=[Counter(axis(z) for z in read(K/'verify_r3/out/runs.json')),Counter(axis(z) for z in r0),Counter(axis(z) for z in r1)]
summary['all_eligible']=int(tried.sum())
summary['moved_segments_cells']=int(accepted.sum())
summary['native_internal']=int((within&within[phys]&((ids%384<96)==(phys%384<96))).sum())
summary['junctions']=int(junction.sum())
save('trace.json',summary)
# Compare the exact same sections and normal orientation. Use original 68 definitions.
def sections(area,links):
    idx=np.flatnonzero((area>=400)&(area<4000))
    y,x=np.divmod(idx,W)
    idx=idx[(x>8)&(x<W-9)&(y>8)&(y<H-9)]
    target=idx
    for _ in range(5):target=links[target]
    mid=np.array(np.divmod(idx,W))
    dy,dx=np.array(np.divmod(target,W))-mid
    norm=np.array([-dx,dy])/np.maximum(1.,np.hypot(dy,dx))
    def depth(z):
        side=lambda d:nd.map_coordinates(z,mid+d*norm,order=1)
        return (side(-4)+side(4))/2-z.flat[idx]
    return idx,depth
idx,dep=sections(a0,q0)
d0,d1,d=map(dep,[h0,h1,h])
same=(a[idx]>=400)&(q[idx]==q0[idx])
result={}
for name,mask in [('retained',same),('retained_locked',same&spine.flat[idx]),('lost',a[idx]<400),('stable_all',same&(q1[idx]==q0[idx])&(a1[idx]>=400)&(h.flat[idx]==h0.flat[idx])&(h1.flat[idx]==h0.flat[idx]))]:
    result[name]=dict(n=int(mask.sum()),depths=[float(np.median(z[mask])) for z in (d0,d1,d)],paired_change=float(np.median((d-d0)[mask])),bed_change=float(np.median((h.flat[idx]-h0.flat[idx])[mask])))
ix,f=sections(a1,q1)
result['first_median']=float(np.median(f(h1)))
save('sections.json',result)
