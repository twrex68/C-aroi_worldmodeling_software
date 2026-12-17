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
declared.require_inside('lp',[3744,2112,3840,2208],root=R)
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
box=[3744,2112,3840,2208]
top,left,bottom,right=box
sl=np.s_[top:bottom,left:right]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
with np.load(source('blocks')) as f: district=int(f['instance'][39,22])
assert district==19
row=next(r for r in read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows'] if r[:2]==[39,22])
assert row[2:4]==['LP-E019','D09'] and row[20]=='A1 rolling' and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
level,_=AcceptedPlains().window(box)
z=np.load(source('parent'),mmap_mode='r')[sl].astype(float)
with np.load(source('partition')) as f:land=f['cls'][sl]
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:ranges=f['range_id'][sl]
valid=(land>=4)&(z>0)&(ranges==0)
for m in level.values():valid&=~m
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
cloud={}
with np.load(A/'observations.npz') as obs:
    for key in ('source_mask','source_unfiltered'):
        y,x=np.where(obs[key])
        cloud[key]=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
cloud['D112']=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(np.subtract(b,a)))) for e in doc['edges'] for a,b in zip(e['native_yx'],e['native_yx'][1:])])
dist={}
for k,pts in cloud.items():
    local=pts-box[:2]
    dist[k]=float(np.max(abs(local-47.5),axis=1).min()-47.5)
    for y,x in np.rint(local[np.max(abs(local-47.5),axis=1)<79]).astype(int):
        valid[max(0,y-30):y+31,max(0,x-30):x+31]=False
save('clearance.json',dict(district=district,eligible=int(valid.sum()),classes=np.unique(land).tolist(),distance_to_block=dist))
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=drainage(z)
area,_=paths(z,rec,valid)

from world_model.evidence.e024rake47.check import route as raw_route
from world_model.evidence.e024rake47.trace_network import count
from world_model.evidence.slope64.valley_sides import shape
checked(E/'slope64/valley_sides.py','a4a6ad7ff1f77c08880fbbd777bce46d9ce0bb966b6da61c6f2b763484d61170')
checked(E/'grade62/build_r2/out/surface.npz','86a95d06ae2fcf31c0aff162b624b7f724dd0dab0e54fc4c74131e44a3f17ae8')
control=read(checked(E/'transfer65/inventory_r1/out/locked.json','e1fb669148dfb31d24bd1b545768bee5b57ad75450a1c9cbf0abac1bcf458d88'))
assert control['box']==box
site=control['site']; line=np.array(site['line'])
y,x=np.array(site['center'])-box[:2]
assert valid[y-20:y+21,x-20:x+21].all() and np.array_equal(rec[line[:-1]],line[1:])
step=np.array(site['step'])
nodes=np.array(np.divmod(line,96)).T
pos=(nodes-[y,x])*step
levels=z.ravel()[line].copy()
assert np.all(np.diff(levels)<0)
k=np.argmax(abs(pos[-1]))
frac=(np.sign(pos[-1,k])*32000-pos[-2,k])/(pos[-1,k]-pos[-2,k])
assert 0<frac<=1
pos[-1]=pos[-2]+frac*(pos[-1]-pos[-2])
levels[-1]=levels[-2]+frac*(levels[-1]-levels[-2])
guide=np.rint(pos/50.).astype(int)+640
chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))*50.]
save('controls.json',dict(native=(nodes+box[:2]).tolist(),native_m=z.ravel()[line].tolist(),station_m=levels.tolist(),guide=guide.tolist(),chain_m=chain.tolist(),fraction=float(frac),clearance_px={k:float(np.max(abs(pts-site['center'])-32000/step,axis=1).min()) for k,pts in cloud.items()}))

B=E/'transfer65/build_r1/out'
surface=checked(B/'surface.npz',read(B/'hash.json'))
f=dict(np.load(surface))
h=f['ground'];parent=f['parent'];wet=f['wet'];edge=f['edge']
axis=f['axis'];stage=f['stage'];st=f['station'];along=f['along']
term=wet|edge

assert min(read(out/'controls.json')['clearance_px'].values())>30
assert np.array_equal(h[wet],stage[st[wet]]) and np.array_equal(h[term],parent[term])
sys.path.insert(0,str(E/'flow74'))
from supported import propose
from regional import accumulate
from selective import carve,choose
from world_model.evidence.erosion71.incision import condition,fabric
from world_model.evidence.e024rake47.check import ends
H,W=h.shape
n=h.size
h0=h
grid=np.arange(n).reshape(h.shape)
edges=[]
for i,j in [(0,1),(1,0),(1,1),(1,-1)]:
    u=np.s_[0:H-i,max(0,-j):W-max(j,0)]
    v=np.s_[i:H,max(0,j):W-max(-j,0)]
    edges.append((u,v,.05*np.hypot(i,j)))
q0=raw_route(h).ravel().astype(np.int64)
q0[term.ravel()]=np.flatnonzero(term)
assert np.array_equal(q0,choose(h,edges,term,q0))
assert np.all(term.flat[ends(q0)])
weights=np.full(n,.0025)
area,_=accumulate(q0,weights,np.zeros(n,bool))
area=area.reshape(h.shape)
spine=(area>=1.)|term
# Mirror the primary divide treatment. Keep distinct receiving stations separate.
labels=ends(q0).reshape(h.shape)
boundary=nd.maximum_filter(labels,3)!=nd.minimum_filter(labels,3)
protected=nd.maximum_filter(boundary,3)|term
spine|=protected
front=np.flatnonzero(spine)
while front.size:
    nxt=q0[front]
    front=nxt[~spine.flat[nxt]]
    spine.flat[front]=True
up=np.bincount(q0[(spine&~term).ravel()],minlength=n).reshape(h.shape)
nodes=protected|(spine&(up!=1))
strata=fabric(h.shape,50.,np.random.default_rng(16122026),[(570.,.8),(175.,.45),(75.,.18)])
def distances(q):
    run=.05*np.hypot(*(np.array(np.divmod(q,W))-np.array(np.divmod(np.arange(n),W))))
    run[term.ravel()]=.05
    return run
def test(z,q,mask):
    routed,_=accumulate(q,weights,np.zeros(n,bool))
    free=mask&~nodes&(routed.reshape(h.shape)>=1.)
    lab=ends(q).reshape(h.shape)
    fence=nd.minimum_filter(lab,3)!=nd.maximum_filter(lab,3)
    required=mask|fence|protected
    result,total,request,cut,after=carve(z,q,edges,term,free,weights,np.zeros(n),distances(q),strata,required)
    assert np.array_equal(ends(q),ends(after))
    assert np.array_equal(q[required.ravel()],after[required.ravel()])
    assert np.array_equal(choose(result,edges,term,q),after)
    info=dict(eligible=int(free.sum()),incised=int((cut>0).sum()),max_m=float(cut.max()),mean_m=float(cut[free.ravel()].mean()),changed_local=int((after!=q).sum()))
    def measures(z,links):
        area,_=accumulate(links,weights,np.zeros(n,bool))
        idx=np.flatnonzero((area>=1.)&(area<10.)&~nd.maximum_filter(term,19).ravel())
        nxt=idx
        for _ in range(5):nxt=links[nxt]
        mid=np.array(np.divmod(idx,W))
        dy,dx=np.array(np.divmod(nxt,W))-mid
        norm=np.array([-dx,dy])/np.maximum(1.,np.hypot(dy,dx))
        def at(image,d):return nd.map_coordinates(image,mid+d*norm,order=1)
        sys.path.insert(0,str(E.parents[0]/'loop/canyon_references'))
        from measure import paint
        b=np.array(paint(z)).mean(axis=2)
        return dict(stations=len(idx),depth_m=float(np.median(.5*(at(z,4)+at(z,-4))-z.flat[idx])),brightness=float(abs(at(b,-2.5)-at(b,2.5)).mean()))
    info.update(before=measures(z,q),after=measures(result,after))
    updated,_=accumulate(after,weights,np.zeros(n,bool))
    matched=np.flatnonzero(free.ravel()&(routed<10)&~nd.maximum_filter(term,19).ravel())
    p=matched
    for _ in range(5):p=q[p]
    mid=np.array(np.divmod(matched,W))
    dy,dx=np.array(np.divmod(p,W))-mid
    normal=np.array([-dx,dy])/np.maximum(1.,np.hypot(dy,dx))
    def depth(ground):
        return .5*(nd.map_coordinates(ground,mid-4*normal,order=1)+nd.map_coordinates(ground,mid+4*normal,order=1))-ground.flat[matched]
    info.update(matched=len(matched),paired_depth=float(np.median(depth(result)-depth(z))),threshold_changes=int(((updated>=1.)!=(routed>=1.)).sum()),p99_m=float(np.percentile(cut[free.ravel()],99)),above5=int((cut>5.).sum()))
    assert np.array_equal(ends(after),ends(q0))
    q=after
    assert np.array_equal(result[term],h0[term]) and np.array_equal(result[nodes],h0[nodes])
    assert np.array_equal(choose(result,edges,term,q),q)
    raw=raw_route(result).ravel()
    raw[term.ravel()]=np.flatnonzero(term)
    info.update(raw_differences=int((raw!=q).sum()),raw_changed_terminal=int((ends(raw)!=ends(q)).sum()),sealed=int(term.sum()),wet=int(wet.sum()),dry=int((~term).sum()))
    assert info['raw_changed_terminal']==0
    return info
save('stationary.json',test(h0,q0,spine))
# Reserve each accepted line before the next. Only the spine is represented.
reserved=spine.copy()
bed0=np.where(spine,h0,np.nan)
bed=bed0.copy()
destination=np.arange(h0.size)
offset=np.zeros((2,H,W))
fraction=np.zeros(h0.size)
interior=np.zeros(h0.size,bool)
def stations(line):
    return np.r_[0.,np.cumsum(.05*np.hypot(*np.diff(np.array(np.divmod(line,W)),axis=1)))]

clear=np.zeros_like(spine)
nextlink=q0.copy()
moved=recovered=tried=0
for first in np.flatnonzero(nodes):
    route=[first,int(q0[first])]
    while not nodes.flat[route[-1]]:route.append(int(q0[route[-1]]))
    if len(route)<11 or area.flat[route[2]]<1.:continue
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

assert np.array_equal(bed[nodes],h0[nodes])
z=condition(transported(),bed,.14*np.exp(.6*np.clip(strata,-2,2)))
q=choose(z,edges,term,q0)
delta=ends(q)!=ends(q0)
info=dict(guard=int(protected.sum()),moved=moved,tried=tried,changed_exact_terminal=int(delta.sum()),changed_wet_vs_edge=int((wet.flat[ends(q)]!=wet.flat[ends(q0)]).sum()),missed_spine=int((q[reserved.ravel()]!=nextlink[reserved.ravel()]).sum()),changed_stage=int((z[term]!=h0[term]).sum()))
save('movement.json',info)
if not any([delta.any(),info['missed_spine'],info['changed_stage']]):save('mobile.json',test(z,q,reserved))
