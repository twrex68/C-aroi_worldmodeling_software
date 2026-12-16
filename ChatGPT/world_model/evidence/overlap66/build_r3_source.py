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

from world_model.evidence.e024rake47.check import route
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

from relief_limit import limit,medians,apply_gain
A0=E/'transfer65/build_r1/out'
ref=dict(np.load(checked(A0/'surface.npz','9e997eaa6a9399dcde4b1f2d8787d0a86760c0cb7aeb9e2bcf3392844c6d8480')))
assert read(A0/'controls.json')==read(out/'controls.json')
MARGIN=160
core=np.s_[:,MARGIN:]
assert valid[y-20:y+21,x-24:x+21].all()
distances={k:float(np.max(abs(pts-(site['center']-np.array([0,4000])/step))-[32000/step[0],36000/step[1]],axis=1).min()) for k,pts in cloud.items()}
save('extended_clearance.json',distances)
assert min(distances.values())>30
def graph(z,term):
    q=route(z).ravel()
    q[term.ravel()]=np.flatnonzero(term)
    area,n=count(q,np.ones(z.size,bool),term.ravel())
    assert n==z.size
    return q,area
west=np.s_[:,:801];east=np.s_[:,640:]
view=np.s_[240:-240,400:1201]
windows=[view,west,east,np.s_[:,:]]

from world_model.production_research.channel_network import forest,connected_surface,tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.valley_landscape import landscape,fabric
from world_model.production_research.tributary_quality import StraightTributary
def matched(seed):
    outer=np.random.default_rng(seed)
    def field(size,pitch,rng,scales):
        original=fabric((1281,1281),pitch,rng,scales)
        extension=fabric(size,pitch,outer,scales)
        t=np.clip((MARGIN-np.arange(size[1]))*pitch/2800,0,1)
        w=t*t*(3-2*t)
        return np.pad(original,((0,0),(MARGIN,0)),mode='reflect')*(1-w)+extension*w
    return field
old=ref['parent'];fixed=ref['wet']|ref['edge']
oldq,_=graph(old,fixed)
control_h,stats=limit(old,ref['ground'],oldq,fixed,ref['wet'],[np.s_[240:-240,240:-240]])
assert np.array_equal(graph(control_h,fixed)[0],oldq)
save('limiter_control.json',stats)
grid=np.indices((1281,1441))
native=nd.map_coordinates(z,np.array([y,x])[:,None,None]+(grid-np.array([640,800])[:,None,None])*50/step[:,None,None],order=3)
assert np.array_equal(native[core],ref['native'])
inside=np.ones_like(native,bool)
axis=ref['axis']+[0,MARGIN];along=ref['along'];stage=ref['stage']
idx=np.zeros_like(native,int)
idx[tuple(axis.T)]=np.arange(1,len(axis)+1)
distance,nearest=nd.distance_transform_edt(idx==0,return_indices=True)
st=idx[tuple(nearest)]-1
rng=np.random.default_rng(15012)
radius=50.+15*np.tanh(nd.gaussian_filter1d(rng.normal(size=len(axis)),13)*6)
river=distance*50<=radius[st]
st[core]=ref['station']
assert np.array_equal(river[core],ref['wet']) and not river[:,:MARGIN].any()
level=stage[st]
rock=native-nd.gaussian_filter(native,32)
valley,_=landscape(axis,radius,stage,1.6+radius*.008,st,rock,50.,15012,noise_field=matched(71001))
weight=np.exp(-(distance/46.)**2)
ground=weight*valley+(1.-weight)*native
ground[river]=level[river]
edge=np.zeros_like(river)
edge[[0,-1]]=True
edge[:,[0,-1]]=True
seeds=edge|river
# Keep every retained external sample as a boundary condition on the wider solve.
retained=edge[core]
ground[core][retained]=ref['ground'][retained]
z0=connected_surface(ground,inside,seeds,np.full_like(ground,.001))
links,_,_=forest(z0,inside,seeds)
h,_,_=sculpt(z0,river,links.reshape(z0.shape),np.zeros_like(idx),np.s_[:,:],~seeds,50.,15012,noise_field=matched(71002))
try:
    parent,info=tributaries(h,h,inside,seeds,~seeds,np.zeros_like(seeds),50.)
    save('channels.json',info)
except StraightTributary as err:
    save('held.json',err.runs)
    parent=err.diagnostic_surface
q=route(parent).ravel()
q[seeds.ravel()]=np.flatnonzero(seeds)
tot,n=count(q,np.ones(q.size,bool),seeds.ravel())
assert n==q.size

proposal=shape(parent,q,tot,seeds,50.)
result,info=limit(parent,proposal,q,seeds,river,windows)
save('limiter.json',info)
np.savez_compressed(out/'surface.npz',ground=result,parent=parent,stage=stage,axis=axis,along=along,wet=river,station=st,edge=edge,native=native)
save('hash.json',sha(out/'surface.npz'))
assert np.array_equal(result[core][retained],ref['ground'][retained])
