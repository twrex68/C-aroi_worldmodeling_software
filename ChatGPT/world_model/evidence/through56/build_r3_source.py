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
declared.require_inside('lp',[5826,5298,5863,5335],root=R)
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
land=parent.copy()
land[cut]=old['ground']
pinned=np.zeros_like(inside)
with np.load(T/'basin_r1/out/masks.npz') as b:
    pinned[cut]=b['primary']|b['comparison']
basins=pinned.copy()
pinned=nd.binary_dilation(pinned,iterations=3)
# Carry regional roughness into the collar. Join only outside the former window.
from world_model.production_research.valley_landscape import fabric
context=fabric(parent.shape,50.,np.random.default_rng(15012),[(1550,12.),(580,6.),(230,3.),(90,.92)])
overlap=smooth((dist-120)/40)
context=parent+np.maximum(0.,17.+context)
land=land*overlap+context*(1-overlap)
land[wet0|pinned]=np.pad(old['ground'],120)[wet0|pinned]

assert not np.any(wet0&pinned & (land!=np.pad(old['ground'],120)))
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
# Dampen inherited short-scale ridges at river level. Keep the two control catchments intact.
keep=nd.distance_transform_edt(~(pinned|wet0))*50
fade=smooth(keep/450.)
detail=land-nd.gaussian_filter(land,8)
bank=np.maximum(side,0)
apron=level+1.2+2.8*(1-np.exp(-bank/120))+bank*.008
belt=(1-smooth(bank/(850+radius*9)))*fade
# Retain broader slope variation along valley margins and taper its influence to zero at the bank.
shoulders=land-nd.gaussian_filter(land,14)
proposal=land+(apron+smooth(bank/440)*shoulders-land)*belt
proposal=np.maximum(proposal,level+(1.5+.004*bank)*belt-110*(1-belt))
proposal[pinned]=land[pinned]
wet=wet0|newwet
proposal[newwet]=level[newwet]
proposal[wet0]=land[wet0]
border=dist==0
# Outer edge is not a blanket sink. Require lower ground in the next parent row.
yy,xx=np.where(border)
ext=np.stack([yy,xx]);ext+=np.sign(ext-mid)*(abs(ext-mid)==mid)
outside=nd.map_coordinates(patch,18+(ext-mid)*50/step[:,None],order=3)
exits=np.zeros_like(wet);exits[yy,xx]=outside<proposal[yy,xx]
# The two independently verified dry subtrees already drain to preserved wet cells.
assert not np.any(basins&wet)
ground=connected_surface(proposal,inside,wet|exits|basins,np.full_like(parent,.001))
assert np.array_equal(ground[basins],land[basins])
assert np.isfinite(ground).all()
np.savez_compressed(out/'SURFACE.npz',ground=ground,wet=wet,original=wet0,exits=exits,old_axis=axis0,stage=stage0,**nodes)
save('BUILD.json',dict(surface=sha(out/'SURFACE.npz'),lifted=int((ground>proposal).sum()),max_lift=float((ground-proposal).max()),paths={k:len(v[0]) for k,v in curves.items()},fixed_changes=int(np.count_nonzero((ground!=land)&pinned)),new_wet_in_controls=int(np.count_nonzero(newwet&pinned))))

