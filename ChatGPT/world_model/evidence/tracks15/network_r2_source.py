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


# Parent graph, stop at first water. Track support reaching the regional crop.
ny,nx=z.shape
v=np.arange(z.size)
iy,ix=np.divmod(v,nx)
land=cls[top:bottom,left:right].ravel()>=4
stops=~land|(coarse==v)
links=np.where(stops,v,coarse)
area,n=count(links,np.ones(z.size,bool),stops)
assert n==z.size and area[stops].sum()==z.size
touch=land&((iy<=1)|(iy>=ny-2)|(ix<=1)|(ix>=nx-2))

seen=touch.copy()
front=v[touch]
while len(front):
    target=np.unique(links[front])
    front=target[~seen[target]]
    seen[front]=True
ly=(iy+top-center[0])*step[0]/50+640
lx=(ix+left-center[1])*step[1]/50+640
inside=(ly>=0)&(ly<=1280)&(lx>=0)&(lx<=1280)
assert inside.sum()==841 and not any(stops[inside])
crossings=np.flatnonzero(inside!=inside[links])
def coord(i):return [float(ly[i]),float(lx[i])]
def chain(i):
    seq=[int(i)]
    while links[i]!=i:
        i=links[i];seq.append(int(i))
    return seq
def border(a,b):
    p=np.array(coord(a));d=np.array(coord(b))-p
    t=min((1280-p[k])/d[k] if d[k]>0 else -p[k]/d[k] for k in range(2) if d[k])
    assert 0<=t<=1
    return (p+d*t).round(4).tolist()
rows=[]
for i in crossings:
    j=links[i];s=chain(i);last=s[-1]
    assert np.all(np.diff(z.ravel()[s])<0)
    rows.append(dict(donor=at(i).tolist(),receiver=at(j).tolist(),direction='out' if inside[i] else 'in',grid=border(i,j) if inside[i] else border(j,i),upstream=int(area[i]),truncated=bool(seen[i]),end=at(last).tolist(),end_class=int(cls[tuple(at(last))]),subsequent_crossings=int(np.count_nonzero(np.diff(inside[s[1:]]))),drop=float(z.flat[i]-z.flat[j])))
incoming=sum(r['upstream'] for r in rows if r['direction']=='in')
outgoing=sum(r['upstream'] for r in rows if r['direction']=='out')
assert incoming+841==outgoing
save('crossings.json',rows)
meta=dict(incoming=incoming,outgoing=outgoing,inside=int(inside.sum()),unbounded=int(sum(r['truncated'] for r in rows)),incoming_ports=sum(r['direction']=='in' for r in rows),outgoing_ports=sum(r['direction']=='out' for r in rows))
# Track which exit each native start takes, including the existing river segment.
def pathinfo(p):
    i=np.ravel_multi_index(tuple(np.array(p)-origin),z.shape)
    s=chain(i)
    return dict(start=p,area=int(area[i]),sequence=[at(k).tolist() for k in s if inside[k]!=inside[links[k]]],end=at(s[-1]).tolist())
meta['axis']=[pathinfo(p) for p in (frame['route'][0],frame['route'][-1])]
meta['axis_errors']=sum(not np.array_equal(at(links[np.ravel_multi_index(tuple(np.array(a)-origin),z.shape)]),b) for a,b in zip(frame['route'],frame['route'][1:]))
meta['wet_perimeter']=int(np.count_nonzero(wet&edge))
meta['native_exit_paths']=[pathinfo(p['path'][0]) for p in ports]
save('balance.json',meta)
# One row of the unchanged parent beyond the saved boundary. No relaxation.
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
reference=read(D/'through_r1/out/crossings.json')
assert reference==rows
gates_in=[r for r in rows if r['direction']=='in']
gates_out=[r for r in rows if r['direction']=='out']
def to_index(yx):return np.ravel_multi_index(tuple(np.array(yx)-origin),z.shape)
def xy(i):return np.array(coord(i))
def route_key(t):return tuple(t['donor'])
exit_map={route_key(t):t for t in gates_out}
def path_exit(start):
    path=chain(to_index(start))
    k=next(k for k,i in enumerate(path) if inside[i] and not inside[links[i]])
    return path[:k+1],exit_map[tuple(at(path[k]))]
# Support window on the boundary per parent link. Evaluate all inward and outward faces, not a single rounded station.
edge_yx=np.argwhere(edge)
assert len(edge_yx)==5120
face_len=step.min()/100
station=cKDTree(edge_yx)
cy,cx=center-origin
patch=z[cy-18:cy+19,cx-18:cx+19]
gy,gx=np.indices((1283,1283))
outer=(gy==0)|(gx==0)|(gy==1282)|(gx==1282)
pad=np.pad(h,1,mode='edge')
pad[outer]=map_coordinates(patch,18+(np.stack([gy[outer],gx[outer]])-641)*50/step[:,None],order=3)
nxt=route(pad).ravel()
mask=outer.copy();mask[1:-1,1:-1]|=wet
nxt[mask.ravel()]=np.flatnonzero(mask)
inside_ids=np.arange(pad.size).reshape(pad.shape)[1:-1,1:-1]
assert np.array_equal(nxt[inside_ids[dry]],inside_ids.ravel()[rec[dry.ravel()]])
def endpoints(nodes):
    result=nodes.copy()
    for _ in range(nxt.size):
        u=nxt[result]
        if np.array_equal(u,result):return result
        result=u
    raise ValueError('loop')
# Keep each distinct regional branch. No snapping or edits to foreground geometry.
major=max(gates_in,key=lambda r:r['upstream'])
main_path,goal=path_exit(major['receiver'])
river_cells=set(to_index(p) for p in frame['route'])
upper=to_index(frame['route'][0])
while True:
    uy,ux=divmod(upper,nx)
    nb=(uy+np.arange(-1,2)[:,None])*nx+ux+np.arange(-1,2)
    prev=nb[(links[nb]==upper)&(nb!=upper)]
    if not len(prev) or not inside[upper]:break
    upper=prev[np.argmax(area[prev])]
if not inside[upper]:upper=links[upper]
secondary,goal2=path_exit(at(upper))
assert river_cells.issubset(set(secondary))
both=chain(main_path[0]);common=set(chain(secondary[0]))
join=next(i for i in both if i in common)
assert not inside[join]
assert not set(main_path)&set(secondary)
wet_dist=distance_transform_edt(~wet)
def summarize(path,gate):
    p=np.array([coord(i) for i in path])
    approx=np.rint(p).astype(int).T
    Z=z.ravel()[path]
    assert (np.diff(Z)<0).all()
    return dict(exit=gate['grid'],donor=gate['donor'],flow_cells=gate['upstream'],covered=int(np.count_nonzero(wet[tuple(approx)])),closest_to_wet_m=float(wet_dist[tuple(approx)].min()*50),native_yx=[at(i).tolist() for i in path],grid_yx=p.round(3).tolist(),height_m=Z.tolist(),upstream=area[path].tolist())
save('routes.json',dict(main=summarize(main_path,goal),retained=summarize(secondary,goal2),first_common=at(join).tolist(),end=at(both[-1]).tolist(),inlet=major))


# Extract the full native upstream closure of every intersection, continuing to first water.
# Keep boundary re-entries as real links, not a count of unique contributing cells.
targets=v[inside]
up=inside.copy()
frontier=targets
order=np.argsort(links,kind='stable')
ptr=np.searchsorted(links[order],np.arange(z.size+1))
while len(frontier):
    a=ptr[frontier];b=ptr[frontier+1]
    children=order[np.repeat(a-np.r_[0,np.cumsum(b-a)[:-1]],b-a)+np.arange(int((b-a).sum()))]
    frontier=children[~up[children]]
    up[frontier]=True
assert not (up&touch).any()
closure=up.copy()
frontier=targets
while len(frontier):
    v2=np.unique(links[frontier])
    frontier=v2[~closure[v2]]
    closure[frontier]=True
assert not (closure&touch).any()
assert not ((~up)&up[links]).any()
assert closure[links[closure]].all()
sel=np.flatnonzero(closure)
assert (closure&stops).sum()==1
terminal=int(np.flatnonzero(closure&stops)[0])
assert at(terminal).tolist()==[5758,5112]
local=np.searchsorted(sel,links[sel])
assert np.array_equal(sel[local],links[sel])
yx=np.column_stack([iy[sel]+top,ix[sel]+left])
native_class=cls[tuple(yx.T)]
district=blocks[tuple((yx//96).T)]
p_in=inside[sel]
tag=np.zeros(len(sel),np.uint8)
for code,path in [(1,main_path),(2,secondary)]:
    tag[np.searchsorted(sel,path)]=code
tag[np.searchsorted(sel,chain(join))]=3
z0=z.ravel()[sel]
assert (z0[~stops[sel]]>z0[local[~stops[sel]]]).all()
def bounds(p):
    return [*map(int,p.min(0)),*map(int,p.max(0)+1)]
def pathkeys(i):
    track=chain(i)
    return [int(k) for k in track if inside[k]!=inside[links[k]]]
crossid={int(i):k for k,i in enumerate(crossings)}
mapping=[]
for i in crossings:
    seq=pathkeys(i)
    mapping.append(dict(from_index=int(np.searchsorted(sel,i)),to_index=int(np.searchsorted(sel,links[i])),successors=[crossid[k] for k in seq[1:]]))
def within(i):
    take=np.zeros(len(sel),bool);take[np.searchsorted(sel,i)]=True
    for _ in range(len(sel)):
        more=take|take[local]
        if np.array_equal(more,take):return take
        take=more
    raise ValueError()
mainup=within(to_index(major['donor']))
assert mainup.sum()==major['upstream']
bothup=within(join)
join_inputs=v[(links==join)&(v!=join)]
included=join_inputs[closure[join_inputs]]
assert to_index(goal['donor']) in included and to_index(goal2['donor']) in included
local_area,done=count(local,np.ones(len(sel),bool),stops[sel])
assert done==len(sel)
ji=int(np.searchsorted(sel,join))
assert int(bothup.sum())==int(local_area[ji])==1+int(local_area[np.searchsorted(sel,included)].sum())
assert int(area[join])==1+int(area[join_inputs].sum())
assert np.array_equal(area[sel[up[sel]]],local_area[up[sel]])
save('join.json',dict(position=at(join).tolist(),own_cell=1,local_total=int(local_area[ji]),regional_total=int(area[join]),inputs=[dict(position=at(i).tolist(),regional=int(area[i]),included=bool(closure[i])) for i in join_inputs]))


np.savez_compressed(out/'regional.npz',native_yx=yx,receiver_index=local,ground_m=z0,regional_count=area[sel],inside=p_in,upstream=up[sel],main_inlet_upstream=mainup,branch=tag,district=district,native_class=native_class)
save('index.json',dict(closure=len(sel),upstream=int(up.sum()),upstream_box=bounds(yx[up[sel]]),main_box=bounds(yx[mainup]),closure_box=bounds(yx),join_sources=int(bothup.sum()),districts={str(k):int((district==k).sum()) for k in np.unique(district)},downstream_cells=len(chain(join)),terminal=at(terminal).tolist(),terminal_index=int(np.searchsorted(sel,terminal)),crossing_links=mapping))



with np.load(out/'regional.npz') as data:
    coords=data['native_yx'];idx=data['receiver_index']
    assert np.array_equal(coords[idx],np.column_stack(np.divmod(links[sel],nx))+origin)
    assert np.array_equal(data['ground_m'],z[tuple((coords-origin).T)])
    assert np.all(np.max(abs(coords[idx]-coords),axis=1)<=1)
    for row,m in zip(rows,read(out/'index.json')['crossing_links'],strict=True):
        assert coords[m['from_index']].tolist()==row['donor'] and coords[m['to_index']].tolist()==row['receiver']
        assert idx[m['from_index']]==m['to_index']
