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
declared.require_inside('lp',[5740,5112,5929,5342],root=R)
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
for p,d in read(D/'inputs.json').items():
    checked(D/p,d)
# Require clearance of the whole test support in both registered observation layers.
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
sight={}
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        yy,xx=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([xx,yy])-M[:,2,None])[::-1].T*2
        margin=np.max(abs(p-[5844,5316])*np.array(read(E/'plain48/build_r3/out/NATIVE.json')['step']),axis=1)
        sight[name]=dict(inside=int((margin<=38025).sum()),clearance_m=float(margin.min()-38025))
save('INK.json',sight)
assert not any(v['inside'] for v in sight.values()),'Potential authored river contact'
ref=E/'sides51/build_r2/out/SURFACE.npz'
with np.load(ref) as f:old=dict(f)
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
net=dict(np.load(T/'network_r2/out/regional.npz'))
yx=net['native_yx'];rec=net['receiver_index'];z=net['ground_m']
ji=int(np.flatnonzero(net['branch']==3)[0])
junction=np.array(read(T/'network_r2/out/join.json')['position'])
ji=int(np.flatnonzero((yx==junction).all(axis=1))[0])
assert int(net['regional_count'][ji])==7417
N=1521;mid=760;cut=np.s_[120:-120,120:-120];view=np.s_[360:-360,360:-360]
def pixel(points):return np.rint((points-center)*step/50).astype(int)+mid
def xy(p):return tuple(p.T)
def ordered(code):
    ids=np.flatnonzero(net['branch']==code)
    path=ids[np.argsort(-z[ids])]
    assert np.array_equal(rec[path[:-1]],path[1:]) and rec[path[-1]]==ji
    return path
from world_model.production_research.channel_network import centreline,connected_surface
source=read(E/'rc21/bind_r1/out/C2.json')['sources']['parent']
cy,cx=center
patch=np.load(checked(R/source['path'],source['sha256']),mmap_mode='r')[cy-18:cy+19,cx-18:cx+19].astype(float)
Y,X=np.indices((N,N))
parent=nd.map_coordinates(patch,18+(np.stack((Y,X))-mid)*50/step[:,None,None],order=3)
inside=np.ones(parent.shape,bool)
wet0=np.zeros_like(inside);wet0[cut]=old['wet']
axis0=old['axis'].astype(int)+120
stage0=old['stage'].astype(float)
# Retain the established relief through the original view, fading into the native interpolant in the outside collar.
dist=np.minimum.reduce((X,Y,N-1-X,N-1-Y))
def smooth(t):
    a=np.clip(t,0.,1.)
    return a*a*(3-2*a)
from world_model.production_research.valley_landscape import fabric
from world_model.production_research.channel_network import forest,tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.tributary_quality import StraightTributary
from world_model.evidence.e024rake47.check import route
basins=np.zeros_like(inside)
with np.load(T/'basin_r1/out/masks.npz') as b:
    basins[cut]=b['primary']|b['comparison']
# Two full Chebyshev neighborhoods preserve every choice of each adjacent donor.
pinned=nd.maximum_filter(basins,size=5)
def path_to(i,j):
    seq=[int(i)]
    while seq[-1]!=j:
        seq.append(int(rec[seq[-1]]))
        assert len(seq)<500
    return np.array(seq)
major=ordered(1);retained=ordered(2)
def predecessor(i):
    ids=np.flatnonzero((rec==i)&(rec!=np.arange(len(rec))))
    return int(ids[np.argmax(net['regional_count'][ids])]) if len(ids) else None
third=[k for k in np.flatnonzero(rec==ji) if k not in [major[-1],retained[-1]]]
assert len(third)==1
minor=[int(third[0])]
while len(minor)<5:
    k=predecessor(minor[0])
    if k is None:break
    minor.insert(0,k)
d=[ji]
while True:
    k=rec[d[-1]]
    if np.any(abs(pixel(yx[k])-mid)>mid-8):break
    d.append(int(k))
assert len(d)>=2 and d[1]==rec[ji]
branch_paths={'main':np.r_[predecessor(major[0]),major,ji],'minor':np.r_[minor,ji],'outflow':np.array(d)}
a,b=[int(np.flatnonzero((yx==p).all(axis=1))[0]) for p in np.array(frame['route'])[[0,-1]]]
branch_paths['upper']=path_to(retained[0],a)
branch_paths['lower']=path_to(b,ji)
def guide(path):
    pt=pixel(yx[path])
    assert (pt>=0).all() and (pt<N).all()
    return pt
curves={}
for n,(name,ids0) in enumerate(branch_paths.items()):
    g=guide(ids0)
    levels=z[ids0].astype(float)
    if name=='upper':g[-1]=axis0[0];levels[-1]=stage0[0]
    if name=='lower':g[0]=axis0[-1];levels[0]=stage0[-1]
    if len(g)==2:
        g=np.vstack([g[0],np.rint(g.mean(0)).astype(int),g[1]])
        levels=np.array([levels[0],levels.mean(),levels[1]])
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))*50]
    p,s=centreline(g,length,inside,parent,50.,15012+n)
    lev=np.interp(s,length,levels)
    assert (np.diff(lev)<0).all(),name
    curves[name]=(p,lev)
# One shared node and a prescribed downstream continuation, with the old course kept intact.
new=np.zeros_like(inside);surface=np.zeros_like(parent)
station_radius=np.zeros_like(parent)
nodes={}
for n,(name,(p,lev)) in enumerate(curves.items()):
    ii=xy(p)
    new[ii]=True;surface[ii]=lev
    rng=np.random.default_rng(310+n)
    radius={'main':105,'upper':48,'lower':63,'minor':23,'outflow':115}[name]
    station_radius[ii]=radius*(1+.27*np.tanh(7*nd.gaussian_filter1d(rng.normal(size=len(p)),14)))
    nodes[name+'_axis']=p;nodes[name+'_levels']=lev
distance,nearest=nd.distance_transform_edt(~new,return_indices=True)
radius=station_radius[tuple(nearest)]
level=surface[tuple(nearest)]
side=distance*50-radius
newwet=side<=0
# All three valley axes are laid down before any intervening ground.
wet=wet0|newwet
assert not (pinned&wet&~wet0).any(), 'New water in protected divide'
assert not (basins&wet).any()
reference=np.pad(old['ground'],120,mode='reflect')
surface[wet0]=reference[wet0]
surface[newwet&~wet0]=level[newwet&~wet0]
assert np.array_equal(surface[xy(axis0)],stage0)
# Construct a relief frame from the contributing graph. Use all native links with
# several upstream sources to guide swales, never hard-carve a coarse D8 ray.
skeleton=np.zeros_like(inside)
mass=net['regional_count']
for i in np.flatnonzero((mass>=4)&(np.arange(len(rec))!=rec)):
    a,b=pixel(yx[[i,rec[i]]])
    if (np.maximum(a,b)<0).any() or (np.minimum(a,b)>=N).any():continue
    span=int(abs(a-b).max())
    samples=np.rint(np.linspace(a,b,span+1)).astype(int)
    samples=samples[((samples>=0)&(samples<N)).all(1)]
    skeleton[xy(samples)]=True
rng=np.random.default_rng(15012)
def noise(*scales):return fabric(parent.shape,50.,rng,scales)
warp=np.stack([Y,X]).astype(float)
for c in warp:c+=noise((1150,310.),(390,90.),(130,21.))/50
def bend(z):return nd.map_coordinates(z,warp,order=1,mode='reflect')
spine=nd.distance_transform_edt(~(skeleton|wet))*50.
swale=bend(nd.gaussian_filter(spine,4))
# Continuous interfluves between major valleys and irregular secondary depressions.
crests=1-np.exp(-swale/1150.)
large=noise((2120,10.),(960,5.))
grain=noise((700,3.),(310,2.),(130,1.))
backbone=parent+18+crests*(33+large)+.5*large+grain
# Variable bank response is coupled to the same rock and minor-drainage signals.
distance,ix=nd.distance_transform_edt(~wet,return_indices=True)
bank=distance*50.
bed=surface[tuple(ix)]
rugged=np.tanh(large/11.+grain/4.)
apron=bed+2.0+(8.+3*rugged)*(1-np.exp(-bank/210.))+.005*bank+grain*smooth(bank/220)
fan=smooth(bank/(2050.+580*rugged))
proposal=np.maximum(apron+(backbone-apron)*fan,bed+1.-smooth(bank/1400)*50)
# Use terrain-distance to the immutable structures, never the old crop boundary,
# to limit displacement. Protect existing donor stencils before spill grading.
protected=pinned|wet0
clear=nd.distance_transform_edt(~protected)*50
blend=smooth(clear/2300.)
proposal=reference+(proposal-reference)*blend
proposal[protected]=reference[protected]
proposal[wet]=surface[wet]
# Preserve the established wet reach and its exact sides within the divide collar.
border=dist==0
yy,xx=np.where(border)
ext=np.stack([yy,xx]);ext+=np.sign(ext-mid)*(abs(ext-mid)==mid)
outside=nd.map_coordinates(patch,18+(ext-mid)*50/step[:,None],order=3)
exits=np.zeros_like(wet);exits[yy,xx]=outside<proposal[yy,xx]
seeds=wet|exits
grade=.28*np.exp(np.clip(noise((240,.71),(105,.45),(50,.26)),-2,1))
grade[clear<250]=1e-10
first=connected_surface(proposal,inside,seeds|pinned,grade)
# A fixed exterior donor may have lost its only downhill neighbor.
stuck=pinned&~seeds&(nd.minimum_filter(first,3)==first)
if stuck.any():
    high=proposal.max()+10000.
    escape=connected_surface(np.where(pinned&~wet,high,proposal),inside,seeds,grade)
    direction=forest(escape,inside,seeds)[0].ravel()
    paths=[]
    for i in np.flatnonzero(stuck):
        v=min((i+dy*N+dx for dy in (-1,0,1) for dx in (-1,0,1)),key=lambda j:escape.flat[j])
        last=first.flat[i]
        trail=[]
        while escape.flat[v]>=last-.001:
            assert not (pinned.flat[v] or seeds.flat[v]) and escape.flat[v]<high
            last-=.001
            proposal.flat[v]=min(proposal.flat[v],last)
            grade.flat[v]=1.e-10
            trail.append(int(v))
            v=direction[v]
        paths.append([int(i),trail])
    save('ESCAPE.json',paths)
    first=connected_surface(proposal,inside,seeds|pinned,grade)
def audit(h,label):
    rp=route(np.pad(h,1,constant_values=np.inf))[1:-1,1:-1]
    y,x=np.divmod(rp,N+2)
    rr=(y-1)*N+x-1
    rr[seeds]=np.flatnonzero(seeds)
    stop=(rr==np.arange(h.size).reshape(h.shape))&~seeds
    save(label+'.json',dict(pits=int(stop.sum()),internal_pits=int((stop&pinned).sum()),
        outside_donors=int((~basins&basins.ravel()[rr]).sum()),changes=int(np.count_nonzero(h[pinned]!=reference[pinned]))))
    assert not stop.any(), 'Disconnected dry cell'
    assert np.array_equal(h[pinned],reference[pinned]) and not (~basins&basins.ravel()[rr]).any()
audit(first,'INITIAL')
links,_,_=forest(first,inside,seeds)
mobile=~(seeds|pinned)
# Carve hillslopes from the re-routed contributing areas, not the previous tile.
sculpted,_,info=sculpt(first,wet,links.reshape(first.shape),np.zeros_like(X),np.s_[:,:],mobile,50.,15012)
audit(sculpted,'STRUCTURE')
from world_model.production_research.channel_network import _tributaries
from world_model.production_research.flow_form import finish_channels
ground=sculpted
try:
    # Hold the full downstream continuation of every fixed dry cell, so no
    # external grading can back water into its original descent.
    rr=forest(sculpted,inside,seeds)[0].ravel()
    keep=pinned.copy()
    active=np.flatnonzero(keep)
    while active.size:
        active=np.unique(rr[active])
        active=active[~keep.flat[active]]
        keep.flat[active]=True
    mobile=~(seeds|keep)
    candidate,report=_tributaries(sculpted,sculpted,inside,seeds|keep,mobile,np.zeros_like(inside),50.,crossfall=True)
    assert np.array_equal(candidate[~mobile],sculpted[~mobile])
    audit(candidate,'JOINED')
    ground=candidate
    try:
        finished=finish_channels(candidate,inside,wet,seeds,mobile,50.,0)
    except StraightTributary as err:
        save('HELD.json',err.runs)
        finished=getattr(err,'diagnostic_surface',None)
    if finished is not None:
        assert np.array_equal(finished[~mobile],sculpted[~mobile])
        audit(finished,'FINISH')
        ground=finished
except (ValueError,AssertionError) as err:
    save('PROCESS_HOLD.json',dict(message=traceback.format_exc(),kept='structure' if ground is sculpted else 'joined'))
audit(ground,'FINAL')
np.savez_compressed(out/'SURFACE.npz',ground=ground,wet=wet,original=wet0,exits=exits,old_axis=axis0,stage=stage0,**nodes)
np.savez_compressed(out/'STEPS.npz',proposal=proposal,first=first,sculpted=sculpted)
save('BUILD.json',dict(surface=sha(out/'SURFACE.npz'),lifted=int((first>proposal).sum()),max_lift=float((first-proposal).max()),
    paths={k:len(v[0]) for k,v in curves.items()},guard_size=int(pinned.sum()),new_wet_in_controls=int(np.count_nonzero(newwet&pinned))))
