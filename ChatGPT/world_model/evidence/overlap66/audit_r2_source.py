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

B=D/'build_r3/out';V=D/'verify_r2/out'
f=dict(np.load(checked(B/'surface.npz',read(V/'VERIFY.json')['surface_sha256'])))
h=f['ground'];wet=f['wet'];term=wet|f['edge']
q,area=graph(h,term)
parts=[dict(np.load(V/(name+'.npz'))) for name in ('west','east')]
for order in [parts,parts[::-1]]:
    joined=np.full_like(h,np.nan);links=np.full(h.shape,-1,np.int64)
    for panel in order:
        start=int(panel['start'])
        cols=slice(start,start+panel['height'].shape[1])
        joined[:,cols]=panel['height']
        links[:,cols]=panel['receiver']
    assert np.array_equal(joined,h) and np.array_equal(links.ravel(),q)
    assert np.array_equal(graph(joined,term)[0],q)
oldterm=ref['wet']|ref['edge']
oldq,_=graph(ref['ground'],oldterm)
def ends(q):
    for _ in range(24):q=q[q]
    return q
def old_xy(a):
    y,x=np.divmod(a.reshape(h.shape)[core],h.shape[1])
    return y*1281+x-MARGIN
def same(a,b):
    y,x=np.divmod(b.reshape(h.shape)[core],h.shape[1])
    return (x>=MARGIN)&(a.reshape(oldterm.shape)==y*1281+x-MARGIN)
inside=~oldterm
oldend=ends(oldq)
newend=ends(q)
original_wet=ref['wet'].ravel()[oldend].reshape(oldterm.shape)
new_wet=wet.ravel()[newend].reshape(h.shape)[core]
delta=~same(oldq,q)&inside
changed=~same(oldend,newend)&inside
exterior=ref['edge']&~ref['wet']
stable=exterior.copy();stable[1:-1,0]=False
diff=h[core]-ref['ground']
faces=[]
for x0 in (160,640,720,800):
    y0=np.arange(1,h.shape[0]-1)
    indices=y0*h.shape[1]+x0
    across=(q[indices]%h.shape[1])!=x0
    faces.append(dict(column=x0,flow_across=int(across.sum()),km2_channels=int((across&(area[indices]>=400)).sum())))
save('audit.json',dict(reverse_exact=True,faces=faces,common_dry=int(inside.sum()),changed_local=int(delta.sum()),changed_terminal=int(changed.sum()),changed_wet_contact=int((changed&original_wet&new_wet&inside).sum()),wet_to_border=int((original_wet&~new_wet&inside).sum()),border_to_wet=int((new_wet&~original_wet&inside).sum()),other_outer_changed=int((stable&(diff!=0)).sum()),water_height_changes=int((ref['wet']&(diff!=0)).sum())))
