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
declared.require_inside('lp',[3648,5472,3744,5664],root=R)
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
with np.load(source('blocks')) as f: district=f['instance'][38,57:59].tolist()
assert district==[24,23]
for col,owner in enumerate(district,57):
    row=next(r for r in read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows'] if r[:2]==[38,col])
    assert row[2:4]==[f'LP-E{owner:03d}','D09'] and row[20]==('A1 rolling' if col==57 else 'A2 lowland') and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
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
    dist[k]=float(np.max(abs(local-[47.5,95.5])-[47.5,95.5],axis=1).min())
    for y,x in np.rint(local[np.max(abs(local-[47.5,95.5]),axis=1)<128]).astype(int):
        if -30<=y<126 and -30<=x<222:valid[max(0,y-30):y+31,max(0,x-30):x+31]=False
save('clearance.json',dict(district=district,eligible=int(valid.sum()),classes=np.unique(land).tolist(),distance_to_block=dist))
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=drainage(z)
area,_=paths(z,rec,valid)

from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
from world_model.evidence.slope64.valley_sides import shape
from world_model.evidence.overlap66.relief_limit import medians,limit,apply_gain
checked(E/'slope64/valley_sides.py','a4a6ad7ff1f77c08880fbbd777bce46d9ce0bb966b6da61c6f2b763484d61170')
checked(E/'grade62/build_r2/out/surface.npz','86a95d06ae2fcf31c0aff162b624b7f724dd0dab0e54fc4c74131e44a3f17ae8')
options=read(checked(D/'choice_r1/out/options.json','e4d7ab352e5f441f5efa42cbf4c2b54c3043f6629d26c676e79dac126b290c33'))
site=max(options,key=lambda item:item['count'])
y=site['y'];x=95.5
dist={k:float(np.max(abs(pts-[top+y,left+x])-np.ceil(40000/np.array(site['step']))-2,axis=1).min()) for k,pts in cloud.items()}
assert min(dist.values())>30 and valid[int(y)-21:int(y)+22,70:122].all()
line=np.array(site['line'])
assert np.array_equal(rec[line[:-1]],line[1:])
step=np.array(site['step'])
nodes=np.array(np.divmod(line,192)).T
pos=(nodes-[y,x])*step
levels=z.ravel()[line].copy()
assert np.all(np.diff(levels)<0)
for i,j in ((0,1),(-1,-2)):
    if np.max(abs(pos[i]))<40000:continue
    k=np.argmax(abs(pos[i]))
    t=(np.sign(pos[i,k])*40000-pos[j,k])/(pos[i,k]-pos[j,k])
    assert 0<t<=1
    pos[i]=pos[j]+t*(pos[i]-pos[j])
    levels[i]=levels[j]+t*(levels[i]-levels[j])
mid=line.tolist().index(site['target'])
assert line[mid-1]==site['source'] and np.array_equal(nodes[mid-1:mid+1].mean(axis=0),[y,x])
pos=np.insert(pos,mid,[0.,0.],axis=0)
seam_level=float(levels[mid-1:mid+1].mean())
levels=np.insert(levels,mid,seam_level)
guide=np.rint(pos/50.).astype(int)+800
chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))*50.]
save('controls.json',dict(native=(nodes+box[:2]).tolist(),native_m=z.ravel()[line].tolist(),station_m=levels.tolist(),guide=guide.tolist(),chain_m=chain.tolist(),clearance_px=dist,midpoint_m=seam_level))
view=np.s_[400:-400,400:-400]
windows=[view,np.s_[:,:800],np.s_[:,800:],np.s_[:,:]]
def seam_locks(q,term):
    u=np.arange(q.size)
    donors=np.flatnonzero(((u%1601<800)!=(q%1601<800))&~term.ravel())
    lock=term.copy()
    lock.flat[donors]=True
    lock.flat[q[donors]]=True
    return donors,lock

from world_model.production_research.channel_network import centreline,forest,connected_surface,tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.valley_landscape import landscape
from world_model.production_research.tributary_quality import StraightTributary
grid=np.indices((1601,1601))
native=nd.map_coordinates(z,np.array([y,x])[:,None,None]+(grid-800)*50/step[:,None,None],order=3)
inside=np.ones_like(native,bool)
west=grid[1]<800;east=grid[1]>800
a,s=centreline(guide[:mid+1],chain[:mid+1],west,native,50.,15012)
b,t=centreline(guide[mid:],chain[mid:]-chain[mid],east,native,50.,15013)
axis=np.vstack((a,b[1:]))
along=np.r_[s,chain[mid]+t[1:]]
stage=np.interp(along,chain,levels)
assert stage[len(a)-1]==seam_level and np.all(np.diff(stage)<0)
idx=np.zeros_like(native,int)
idx[tuple(axis.T)]=np.arange(1,len(axis)+1)
distance,nearest=nd.distance_transform_edt(idx==0,return_indices=True)
st=idx[tuple(nearest)]-1
rng=np.random.default_rng(15012)
radius=50.+15*np.tanh(nd.gaussian_filter1d(rng.normal(size=len(axis)),13)*6)
river=distance*50<=radius[st]
level=stage[st]
rock=native-nd.gaussian_filter(native,32)
valley,_=landscape(axis,radius,stage,1.6+radius*.008,st,rock,50.,15012)
weight=np.exp(-(distance/46.)**2)
ground=weight*valley+(1.-weight)*native
ground[river]=level[river]
edge=np.zeros_like(river)
edge[[0,-1]]=True
edge[:,[0,-1]]=True
seeds=edge|river
z0=connected_surface(ground,inside,seeds,np.full_like(ground,.001))
links,_,_=forest(z0,inside,seeds)
h,_,_=sculpt(z0,river,links.reshape(z0.shape),np.zeros_like(idx),np.s_[:,:],~seeds,50.,15012)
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

donors,lock=seam_locks(q,seeds)
np.savez_compressed(out/'regional.npz',receiver=q,contributors=tot,donors=donors,links=q[donors],source_m=parent.flat[donors],receiver_m=parent.flat[q[donors]])
proposal=shape(parent,q,tot,lock,50.)
result,info=limit(parent,proposal,q,seeds,river,windows)
save('limiter.json',info)
np.savez_compressed(out/'surface.npz',ground=result,parent=parent,stage=stage,axis=axis,along=along,wet=river,station=st,edge=edge,native=native)
save('hash.json',sha(out/'surface.npz'))
