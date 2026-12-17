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

save('all.json',[[i//192,i%192,int(rec[i]//192),int(area[i])] for i in range(z.size) if {i%192,rec[i]%192}=={95,96} and area[i]>1])
options=[]
for i in range(z.size):
    j=int(rec[i])
    if {i%192,j%192}!={95,96} or area[i]<2:continue
    cy=int(i//192)
    if not 22<=cy<74 or not valid[cy-20:cy+21,70:122].all():continue
    a,b=tr.latlon(cy+top,left+96);c,d=tr.latlon(cy+top+1,left+97)
    step=np.array([a-c,(d-b)*np.cos(np.deg2rad(a))])*183470.2327001203
    line=[i,j]
    def inside(u):return np.max(abs(np.array(divmod(u,192))-[cy,95.5])*step)<40000
    while inside(line[-1]) and rec[line[-1]]!=line[-1]:line.append(int(rec[line[-1]]))
    if inside(line[-1]):continue
    while inside(line[0]):
        up=np.flatnonzero((rec==line[0])&(rec!=np.arange(rec.size)))
        if not len(up):break
        line.insert(0,int(up[area[up].argmax()]))
    if not valid.ravel()[line].all() or np.count_nonzero(np.diff((np.array(line)%192>=96).astype(int)))!=1:continue
    margin={k:float(np.max(abs(pts-[top+cy,left+95.5])-np.ceil(40000/step)-2,axis=1).min()) for k,pts in cloud.items()}
    if min(margin.values())<=30:continue
    options.append(dict(margin=margin,y=(cy+j//192)/2,source=i,target=j,count=int(area[i]),line=line,step=step.tolist(),span=float(np.ptp(z[cy-18:cy+19,78:114]))))
options.sort(key=lambda t:(abs(t['count']-150),t['source']))
save('options.json',options)
save('locked.json',options[0] if options else None)

big=[3552,5472,4128,5856]
declared.require_inside('lp',big,root=R)
large=np.load(source('parent'),mmap_mode='r')[3552:4128,5472:5856].astype(float)
down=drainage(large)
def terminal(y,x):
    i=(y-3552)*384+x-5472
    trail=[]
    while True:
        a,b=divmod(i,384)
        trail.append([int(a+3552),int(b+5472),float(large[a,b])])
        if down[i]==i:break
        i=down[i]
    return dict(last=trail[-1],clipped=bool(a in [0,575] or b in [0,383]),trail=trail)
save('terminal.json',terminal(3647,5597))
