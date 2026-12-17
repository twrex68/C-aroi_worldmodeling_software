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

P=D/'plan_r1/out'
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

from receiving import bind
p0=physical(large)
pterm=endpoints(p0)
phys=within&within[p0]&((ids%384<96)!=(p0%384<96))
extra=phys|(within!=within[p0])
# Keep both sets of receiving heights and quarantine disputed cells.
ports=bind(ids[extra],p0[extra],large.ravel(),pterm)
np.savez_compressed(out/'metric_ports.npz',**ports)
freeze[extra]=True
freeze[p0[extra]]=True
freeze[pterm!=roots]=True


from world_model.evidence.slope64.valley_sides import _constrain,restore
from world_model.evidence.overlap66.relief_limit import limit
# Stress the fixed interfaces with a regional relief proposal, including the divides.
span=nd.maximum_filter(large,5)-nd.minimum_filter(large,5)
residual=large-nd.gaussian_filter(large,1.5)
free=(~freeze).reshape(large.shape)
delta=np.where(free,np.clip(residual*.1,-.05*span,.05*span),0.)
raw=large+delta
before=drainage(raw)
active=np.flatnonzero(nd.maximum_filter(free,3))
changes=_constrain(large.ravel(),down,freeze,delta.ravel(),large.shape[1],active)
proposal=large+changes.reshape(large.shape)
restore(large.ravel(),proposal.ravel(),down,ids==down,large.shape[1])
h,info=limit(large,proposal,down,(ids==down).reshape(large.shape),classes<4,[sl])
check_ports(h,drainage(h),endpoints(drainage(h)))
assert np.array_equal(h.ravel()[freeze],large.ravel()[freeze])
assert np.array_equal(drainage(h),down) and h[sl].min()>0

p1=physical(h)
info=dict(physical_crossings=int(phys.sum()),new_physical_changes=int((p1!=p0).sum()),extra_seam=int((phys&~seam).sum()))

# Preserve both conventions if distances select different steepest neighbors.
for step in range(h.size):
    a=grid(h);b=physical(h)
    bad=(a!=down)|(b!=p0)
    if not bad.any():break
    undo=np.unique(np.concatenate([ids[bad],a[bad],b[bad],down[bad],p0[bad]]))
    assert (h.flat[undo]!=large.flat[undo]).any()
    h.flat[undo]=large.flat[undo]
assert np.array_equal(a,down) and np.array_equal(b,p0)
assert np.array_equal(h.ravel()[freeze],large.ravel()[freeze])
check_ports(h,a,endpoints(a))
from world_model.evidence.overlap66.relief_limit import medians
drift=max(abs(medians(h,classes<4,[sl])/medians(large,classes<4,[sl])-1))
def count(a):return int(np.count_nonzero(a&within))
by=[]
for t in np.unique(roots[within]):
    cells=(roots==t)&within
    changes=(h!=large).ravel()&cells
    west=count(changes&(ids%384<96));east=count(changes&(ids%384>=96))
    assert min(west,east)>0
    by.append([west,east])
assert drift<.01
np.savez_compressed(out/'saved.npz',height=h[sl],physical=p0.reshape(h.shape)[sl])
save('dual.json',dict(**info,restoration_iterations=step,drift=float(drift),changed=by,maximum_m=float(abs(h-large).max()),sha=sha(out/'saved.npz')))
