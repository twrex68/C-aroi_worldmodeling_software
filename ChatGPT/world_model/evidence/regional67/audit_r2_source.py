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
declared.require_inside('lp',[3552,5472,3648,5664],root=R)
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
box=[3552,5472,3648,5664]
top,left,bottom,right=box
sl=np.s_[top:bottom,left:right]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
with np.load(source('blocks')) as f: district=f['instance'][37,57:59].tolist()
assert district==[24,23]
for col,owner in enumerate(district,57):
    row=next(r for r in read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows'] if r[:2]==[37,col])
    assert row[2:4]==[f'LP-E{owner:03d}','D09'] and row[20]=='A1 rolling' and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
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
site=read(checked(D/'pair_r1/out/locked.json','359d6872f4056540fd5eea44fa285c67daf78ad4448bd2a5faF7cf9b07dd123d'.lower()))
y=site['y'];x=95.5
assert valid.all()
line=np.array(site['line'])
assert np.array_equal(rec[line[:-1]],line[1:])
step=np.array(site['step'])
nodes=np.array(np.divmod(line,192)).T
pos=(nodes-[y,x])*step
levels=z.ravel()[line].copy()
assert np.all(np.diff(levels)<0)
for i,j in ((0,1),(-1,-2)):
    if np.max(abs(pos[i]))<32000:continue
    k=np.argmax(abs(pos[i]))
    t=(np.sign(pos[i,k])*32000-pos[j,k])/(pos[i,k]-pos[j,k])
    assert 0<t<=1
    pos[i]=pos[j]+t*(pos[i]-pos[j])
    levels[i]=levels[j]+t*(levels[i]-levels[j])
mid=line.tolist().index(site['target'])
assert line[mid-1]==site['source'] and np.array_equal(nodes[mid-1:mid+1],[[y,95],[y,96]])
pos=np.insert(pos,mid,[0.,0.],axis=0)
seam_level=float(levels[mid-1:mid+1].mean())
levels=np.insert(levels,mid,seam_level)
guide=np.rint(pos/50.).astype(int)+640
chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))*50.]
save('controls.json',dict(native=(nodes+box[:2]).tolist(),native_m=z.ravel()[line].tolist(),station_m=levels.tolist(),guide=guide.tolist(),chain_m=chain.tolist(),clearance_px=dist,midpoint_m=seam_level))
view=np.s_[240:-240,240:-240]
windows=[view,np.s_[:,:640],np.s_[:,640:],np.s_[:,:]]
def seam_locks(q,term):
    u=np.arange(q.size)
    donors=np.flatnonzero(((u%1281<640)!=(q%1281<640))&~term.ravel())
    lock=term.copy()
    lock.flat[donors]=True
    lock.flat[q[donors]]=True
    return donors,lock

import csv
B=D/'build_r1/out';V=D/'verify_r1/out'
f=dict(np.load(checked(B/'surface.npz',read(V/'VERIFY.json')['surface_sha256'])))
h=f['ground'];q=route(h).ravel()
term=f['edge']|f['wet']
q[term.ravel()]=np.flatnonzero(term)
donors,_=seam_locks(q,term)
dest=q[donors]
area,n=count(q,np.ones(q.size,bool),term.ravel())
assert n==h.size
def emit(name,cols,rows):
    with (out/name).open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(cols);w.writerows(rows)
emit('fine.csv',['source_row','source_col','receiver_row','receiver_col','source_m','receiver_m','area_km2'],[(*divmod(int(i),1281),*divmod(int(j),1281),h.flat[i],h.flat[j],area[i]*.0025) for i,j in zip(donors,dest)])
# Compare native intersections and eligible fine channels using their actual
# physical intersection with the seam. This is a screen, not a port binding.
cross=np.flatnonzero(((np.arange(rec.size)%192<96)!=(rec%192<96)))
fy=(donors//1281+dest//1281)/2
east=donors%1281<640
rows=[]
for i in cross:
    j=rec[i]
    row=(i//192+j//192)/2
    offset=(row-y)*step[0]
    if abs(offset)>32000:continue
    target=float((z.flat[i]+z.flat[j])/2)
    within=(east==(i%192<96))&(area[donors]>=400)
    dist=np.abs((fy-640)*50-offset)
    nearest=float(np.min(dist[within])) if within.any() else None
    trunk=i==site['source'] and j==site['target']
    rows.append([int(i//192+top),int(i%192+left),int(j//192+top),int(j%192+left),offset,target,bool(trunk),nearest])
emit('native.csv',['source_y','source_x','receiver_y','receiver_x','offset_from_center_m','native_midpoint_m','anchored_trunk','nearest_same_direction_dry_channel_m'],rows)
assert sum(r[6] for r in rows)==1
save('coverage.json',dict(native=len(rows),trunk=1,additional=len(rows)-1,westbound=sum(r[1]>r[3] for r in rows),dry=len(donors),large=int((area[donors]>=400).sum()),unmatched_1km=sum(not r[6] and (r[7] is None or r[7]>1000) for r in rows)))
