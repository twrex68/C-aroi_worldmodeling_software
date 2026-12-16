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
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
from scipy import ndimage as nd
import hashlib
files=[('relief50/build_r3','c37892e38b33683e8386c0c8be942546923e3a43939a46002c7b3f2e00c6d31a'),('sides51/build_r2','c7979d0b232aa4bbee028a9c6e7b45307637241af888126647296f05e8cb16b2'),('profiles53/build_r2','f4779a79c2ad0e31ff8dcb10c84314e7d763bc4b021c79345572f469d5c5147e')]

p=D.parent/files[2][0]/'out/SURFACE.npz'
assert hashlib.sha256(p.read_bytes()).hexdigest()==files[2][1]
with np.load(p) as f:
    h=f['ground'];q=f['proposal'];wet=f['wet'];edge=f['edge'];donors=f['donors'];receivers=f['receivers']
assert np.isfinite(q).all()
dry=~(wet|edge)
ids=np.arange(h.size,dtype=np.int32)
y,x=np.indices(h.shape)
def trace(z):
    rec=route(z).ravel()
    rec[~dry.ravel()]=ids[~dry.ravel()]
    end=rec.copy()
    for _ in range(24):
        nxt=end[end]
        if np.array_equal(end,nxt):break
        end=nxt
    assert np.array_equal(end,rec[end])
    return rec,end
rec,end=trace(h)
test,dest=trace(q)
assert not np.any(dry.ravel()[end])
assert np.array_equal(rec[donors],receivers)
base=read(D/'basin_r1/out/basins.json')
assert np.count_nonzero(dry.ravel()&wet.ravel()[end])==base['wet_bound']
with np.load(D/'basin_r1/out/masks.npz') as f:
    primary=f['primary'];reserved=f['comparison']
from scipy.ndimage import distance_transform_edt
omit=distance_transform_edt(~reserved)<=40
assert not (primary&omit).any()
view=(y>=240)&(x>=240)&(y<=1040)&(x<=1040)
se=(y>640)&(x>640)
stats={}
for name,region in [('panel',dry),('view',view),('southeast',se&view),('primary',primary),('outer_southeast',se&view&~primary)]:
    a=np.flatnonzero(region&dry)
    w=wet.ravel()[end[a]]
    side=end[a[~w]]
    row,col=np.divmod(side,h.shape[1])
    b=dict(dry=len(a),river=int(w.sum()),edge=len(side),river_pct=round(100*w.mean(),2),edge_exits=int(len(np.unique(side))),interior_edge=int(np.count_nonzero((row>0)&(row<1280)&(col>0)&(col<1280))))
    assert b['dry']==b['river']+b['edge']
    stats[name]=b
from world_model.evidence.e024rake47.survey import drainage
from scipy.ndimage import map_coordinates
E=D.parent
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):
    path=R/src[k]['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==src[k]['sha256']
    return path
top,left,bottom,right=4896,4800,6432,6144
z=np.load(source('parent'),mmap_mode='r')[top:bottom,left:right].astype(float)
blocks=np.load(source('blocks'))['instance']
cls=np.load(source('partition'))['cls']
coarse=drainage(z)
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
assert center.tolist()==[5844,5316]
origin=np.array([top,left])
shape=np.array(z.shape)
def native(yx):return center+(np.array(yx)-640)*50/step
def at(i):return np.array(divmod(int(i),z.shape[1]))+origin
def follow(yx):
    p=np.rint(yx).astype(int)
    i=np.ravel_multi_index(tuple(p-origin),z.shape)
    path=[]
    while True:
        a,b=map(int,at(i))
        path.append([a,b])
        if cls[a,b]<4:status='mapped_water';break
        if blocks[a//96,b//96]!=31:status='district_boundary';break
        if coarse[i]==i:
            status='native_window_edge' if a in (top,bottom-1) or b in (left,right-1) else 'dry_terminal'
            break
        assert z.flat[coarse[i]]<z.flat[i]
        i=coarse[i]
    return dict(path=path,status=status,water_class=int(cls[a,b]),last_district=int(blocks[a//96,b//96]))
def grid(i):return list(map(int,divmod(int(i),h.shape[1])))
def identify(i):
    u=native(grid(i))
    anchor=np.rint(u).astype(int)
    start=anchor-origin
    target=at(coarse[np.ravel_multi_index(tuple(start),z.shape)])
    offsets=target-center
    fine=(offsets*step)/50+640
    return dict(grid=grid(i),native_yx=u.tolist(),terminal_height=float(h.flat[i]),parent_interpolated=float(map_coordinates(z,(u-origin)[:,None],order=3)[0]),nearest_native_step=target.tolist(),first_step_in_panel=bool(((fine>=0)&(fine<=1280)).all()),**follow(u))
sel=dry&view&se
river=wet.ravel()[end]
outlets,counts=np.unique(end[sel.ravel()&~river],return_counts=True)
assert len(outlets)==3 and counts.sum()==138580
ports=[]
for j,k in zip(outlets,counts):
    info=identify(j)
    info.update(dry_in_se=int(k),dry_in_panel=int(np.sum((end==j)&dry.ravel())))
    ports.append(info)
terminal_set=np.unique(end[(dry&view).ravel()&~river])
assert len(terminal_set)==15
save('ports.json',dict(ports=ports,view_outlets=list(map(grid,terminal_set)),step=step.tolist(),note='Nearest coarse path is a diagnostic. Grid sizes differ. No downstream link is bound.'))


