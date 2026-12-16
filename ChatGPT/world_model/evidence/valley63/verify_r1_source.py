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
        sight[name]=dict(inside=int((margin<=48025).sum()),clearance_m=float(margin.min()-48025))
save('INK.json',sight)
assert not any(v['inside'] for v in sight.values()),'Potential authored river contact'
from world_model.evidence.e024rake47.survey import drainage
from world_model.evidence.e024rake47.check import route
from world_model.production_research.channel_network import connected_surface,forest
from world_model.evidence.e024rake47.trace_network import count
g=dict(np.load(E/'basin57/build_r3/out/SURFACE.npz'))
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
cy,cx=center
box=np.s_[cy-24:cy+25,cx-24:cx+25]
z=np.load(source('parent'),mmap_mode='r')[box].astype(float)
assert (np.load(source('partition'))['cls'][box]>=4).all()
N=1921;mid=960
old=np.s_[200:-200,200:-200];cut=np.s_[320:-320,320:-320]
wet=np.pad(g['wet'],200)
ref=np.pad(g['ground'],200,mode='reflect')
Y,X=np.indices(ref.shape)
r=np.maximum(abs(Y-mid),abs(X-mid))
mask=np.zeros_like(wet)
masks=dict(np.load(T/'basin_r1/out/masks.npz'))
for b in masks.values():mask[cut]|=b
pinned=nd.maximum_filter(mask,5)
points=(np.indices(z.shape).reshape(2,-1).T-24)*step/50+mid
radius=np.abs(points-mid).max(1)
rec=drainage(z)
def edges(rad):return np.flatnonzero((radius<=rad)!=(radius[rec]<=rad))
def xy(p):return tuple(p.T)

S=E/'shared58';Q=S/'verify_r3/out'
rows={d['id']:d for d in read(Q/'crossings.json')}
assert set(rows)==set(edges(760)) and len(rows)==103
ports={i:d['row']*N+d['col'] for i,d in rows.items()}
lookup={u:i for i,u in ports.items()}
tail=read(Q/'continuation.json')
first=next(j for j in tail if j in lookup)
prefix=tail[:tail.index(first)]
H=dict(np.load(S/'build_r1/out/surface.npz'))
h=H['ground']
assert np.array_equal(wet,H['wet']) and np.array_equal(h[wet|pinned],ref[wet|pinned])
def goal(d):
    order=d['expected_order']
    return ports[order[1]] if len(order)>1 else d['end'][0]*N+d['end'][1]

A=E/'routing59/route_r4/out'
assert read(E/'routing59/verify_r4/out/audit.json')['readback_differences']==0
paths={int(i):p for i,p in read(A/'links.json').items()}
assert set(paths)==set(ports)
with np.load(A/'profiles.npz') as f:cells=f['cell'];levels=f['level']
ex=H['exits']
floor=wet|ex
base=np.full_like(h,-np.inf)
base[floor]=h[floor]
base.flat[cells]=levels
base.flat[prefix]=h.flat[prefix]
floor=np.isfinite(base)
overlap=pinned&floor
save("contact.json",dict(shared=int(overlap.sum()),dry=int((overlap&~wet).sum()),inside=int((mask&floor).sum()),differences=int((base[overlap]!=ref[overlap]).sum())))
assert not (mask&floor).any() and not (overlap&~wet).any() and np.array_equal(base[overlap],ref[overlap])
assert np.array_equal(base[wet],ref[wet]) and np.array_equal(h[ex],base[ex])
assert all(base.flat[u]==rows[i]['target_m'] for i,u in ports.items())

V=E/'grade62'
with np.load(V/'build_r2/out/surface.npz') as f:
    before=f['ground']
    assert np.array_equal(f['wet'],wet) and np.array_equal(f['exits'],ex)
assert np.array_equal(before[wet|pinned],ref[wet|pinned])
def receiver(a):
    y,x=np.divmod(route(np.pad(a,1,constant_values=np.inf))[1:-1,1:-1],N+2)
    q=((y-1)*N+x-1).ravel()
    q[(wet|ex).ravel()]=np.flatnonzero(wet|ex)
    return q
legacy=receiver(before)
def trace(q,u):
    p=[int(u)]
    while q[p[-1]]!=p[-1]:
        p.append(int(q[p[-1]]))
        if len(p)>20000:raise ValueError('unbound path')
    return p
parent=before;parent_ex=ex;prior_trace=trace
saved=rows;lookup_old=lookup
folder=D/'build_r2/out'
data=dict(np.load(checked(folder/'surface.npz',read(folder/'hash.json'))))
h=data['ground'];ex=data['exits'];fixed=wet|ex
tests={}
def test(name,condition):tests[name]=bool(condition)
test('water',np.array_equal(wet,data['wet']) and np.array_equal(h[wet],ref[wet]))
test('ink',all(k['inside']==0 for k in sight.values()))
test('finite',np.isfinite(h).all())
def links(h):
    a,b=np.divmod(route(np.pad(h,1,constant_values=np.inf))[1:-1,1:-1],h.shape[1]+2)
    return (a-1)*h.shape[1]+b-1
rr=links(h)
raw=rr.copy()
rr[fixed]=np.flatnonzero(fixed)
dry=~fixed
test('all_ports',all(h.flat[u]==saved[i]['target_m'] for i,u in ports.items()))
test('halo_exact',np.array_equal(h[pinned],ref[pinned]))
proof=dict(zip(prefix,prefix[1:]+[first]))
for p in paths.values():
    for u,v in zip(p,p[1:]):assert proof.setdefault(u,v)==v
test('exit_mask',np.array_equal(parent_ex,ex))
test('original_prefix',all(rr.flat[u]==proof[u] for u in prefix))
proof={u:int(legacy[u]) for u in proof}
lost={int(u):[int(v),int(rr.flat[u])] for u,v in proof.items() if rr.flat[u]!=v}
save('proof.json',dict(total=len(proof),changed=lost))
test('initial_register',len(proof)==33160)
test('prefix',all(rr.flat[u]==proof[u] for u in prefix))
test('descent',(h[dry]>h.ravel()[rr[dry]]).all())
end=rr.ravel().copy()
for _ in range(24):
    t=end[end]
    if np.array_equal(t,end):break
    end=t
test('all_bound',fixed.flat[end].all())
oy,ox=np.divmod(links(g['ground']),1521)
baseline=(oy+200)*N+ox+200
for k,b in masks.items():
    m=np.zeros_like(wet);m[cut]=b
    test(k,np.array_equal(h[m],ref[m]) and np.array_equal(rr[m],baseline[m[old]]) and not (m.flat[rr]&~m).any() and wet.flat[end[m.ravel()]].all())
# Compare four overlapping terrain tiles using raw heights and local D8 choices.
seams=[]
for axis in (0,1):
    for face in (200,1720):
        tile=np.s_[face-60:face+61,100:1821] if axis==0 else np.s_[100:1821,face-60:face+61]
        y,x=np.divmod(links(h[tile]),h[tile].shape[1])
        local=(y+tile[0].start)*N+x+tile[1].start
        check=(r[tile]==760)&((Y if axis==0 else X)[tile]==face)
        seams.append(int(np.count_nonzero(local[check]!=raw[tile][check])))
        np.savez_compressed(out/('neighbor%d_%d.npz'%(axis,face)),height=h[tile],receiver=local,origin=[tile[0].start,tile[1].start])
test('tile_links',not any(seams))
save('source.json',dict(folder=str(folder.relative_to(D)),sha256=sha(folder/'surface.npz')))
def point(i,rad):
    a,b=points[[i,rec[i]]]
    for k in (0,1):
        if a[k]==b[k]:continue
        for v in (mid-rad,mid+rad):
            t=(v-a[k])/(b[k]-a[k])
            if 0<t<1 and abs((a+t*(b-a))[1-k]-mid)<=rad:
                return a+t*(b-a),z.flat[i]+t*(z.flat[rec[i]]-z.flat[i])
    raise AssertionError(i)
outlets={}
for i in edges(960):
    if radius[i]>960:continue
    p,a=point(i,960)
    q=np.argwhere(ex)
    j=np.argmin(np.linalg.norm(q-p,axis=1))
    y,x=q[j];outlets[int(y*N+x)]=int(i)
    test('exit'+str(i),np.linalg.norm(q[j]-p)<2 and h[y,x]==a and a>z.flat[rec[i]])
test('unique_outer',len(outlets)==int(ex.sum())==int(sum(radius[i]<=960 for i in edges(960))))
rows=[]
stations={str(i):[[d['row'],d['col']],d['target_m']] for i,d in saved.items()}
scan={d['id']:d for d in read(S/'scan_r1/out/ports.json')}
def trace(j):
    path=[j]
    while j!=rr.flat[j] and len(path)<20000:
        j=int(rr.flat[j]);path.append(j)
    return path
for i in edges(760):
    pos,a=point(i,760)
    y,x=stations[str(i)][0]
    j=y*N+x;inward=radius[i]>760
    sources=[j+dy*N+dx for dy in (-1,0,1) for dx in (-1,0,1) if rr.flat[j+dy*N+dx]==j and (r.flat[j+dy*N+dx]-760)*(1 if inward else -1)>0]
    path=trace(j)
    direction=bool(sources and (r.flat[path[1]]-760)*(-1 if inward else 1)>0) if len(path)>1 else False
    dest=outlets.get(path[-1],'water' if wet.flat[path[-1]] else 'pit')
    expected=int(scan[i]['path'][-1]) if scan[i]['hit'] is None else 'water'
    rows.append(dict(id=int(i),native=(np.array(divmod(int(i),49))+center-24).tolist(),row=int(y),col=int(x),inward=bool(inward),offset_m=float(np.linalg.norm(pos-[y,x])*50),level=float(h[y,x]),error=float(h[y,x]-a),direction=direction,steps=len(path)-1,dest=dest,expected=expected,protected_approach=bool(scan[i]['hit'] and scan[i]['hit'][0]=='protected'),end=list(divmod(int(path[-1]),N))))
# Follow every ordered return across the rim, including the four water-bound reentries.
labels=np.zeros_like(wet,dtype=np.int8)
for side,keys in enumerate([('upper','old','lower'),('main','minor','outflow')],1):
    for key in keys:labels[xy(g[key+'_axis']+200)]=side
nearest=labels[tuple(nd.distance_transform_edt(labels==0,return_distances=False,return_indices=True))]
lookup={row['row']*N+row['col']:row['id'] for row in rows}
for row in rows:
    i=row['id']; path=trace(row['row']*N+row['col'])
    row['actual_order']=[lookup[u] for u in path if u in lookup]
    row['expected_order']=[j for j in scan[i]['path'] if str(j) in stations]
    hit=scan[i]['hit']
    row['observed_branch']=int(nearest.flat[path[-1]]) if row['dest']=='water' else None
    row['reference_branch']=int(nearest[tuple(hit[1:3])]) if hit and hit[0]=='wet' else None
    row['receiver_native']=(np.array(divmod(int(rec[i]),49))+center-24).tolist()
    row['target_m']=float(point(i,760)[1])
    row['next_height_m']=float(h.flat[rr.flat[path[0]]])
    row['previous_height_m']=min((float(h.flat[j]) for j in (path[0]+a*N+b for a in (-1,0,1) for b in (-1,0,1)) if rr.flat[j]==path[0] and (r.flat[j]-760)*(1 if row['inward'] else -1)>0),default=None)
save('comparison.json',dict(reorganized=len(lost),prior_links=len(proof),changed_intervals=sum(any(u in lost for u in path[:-1]) for path in paths.values())))
test('endpoints',all(d['end']==saved[d['id']]['end'] for d in rows))
test('order',all(d['actual_order']==d['expected_order'] for d in rows))
test('branch',all(d['reference_branch'] is None or d['reference_branch']==d['observed_branch'] for d in rows))
save('crossings.json',rows)
with (out/'shared_elevations.csv').open('w',newline='') as fp:
    writer=csv.DictWriter(fp,fieldnames=list(rows[0]))
    writer.writeheader();writer.writerows(rows)
test('heights',all(d['error']==0 for d in rows))
test('directions',all(d['direction'] for d in rows))
test('destinations',all(d['dest']==d['expected'] for d in rows))
tip=tuple(g['outflow_axis'][-1]+200)
from scipy import ndimage as nd
starts=np.argwhere(nd.maximum_filter(wet,3)&~wet&(h<h[tip])&(np.maximum(abs(Y-tip[0]),abs(X-tip[1]))<6))
tails=[trace(int(y*N+x)) for y,x in starts]
outflow=saved[lookup_old[first]]['expected']
tails=[t for t in tails if outlets.get(t[-1])==outflow]
test('continuation',len(tails)>0)
from collections import deque
reaches=np.zeros_like(wet)
queue=deque()
for path in tails:
    y,x=divmod(path[0],N)
    for a,b in np.argwhere(wet[y-1:y+2,x-1:x+2])+[y-1,x-1]:
        if h[a,b]>=h[y,x]:queue.append((a,b));reaches[a,b]=True
while queue:
    y,x=queue.popleft()
    for a in (y-1,y,y+1):
        for b in (x-1,x,x+1):
            if wet[a,b] and not reaches[a,b] and h[a,b]>=h[y,x]:
                reaches[a,b]=True;queue.append((a,b))
test('wet_path_to_exterior',reaches[wet].all())
if tails:save('continuation.json',max(tails,key=len))
sys.path.insert(0,str(W/'loop/canyon_references'))
from measure import paint
sys.path.insert(0,str(E/'wide49'))
from analysis_grid import inspect
rgb=np.array(paint(h));rgb[wet]=[96,137,141]
Image.fromarray(rgb).save(out/'context.png')
Image.fromarray(rgb[560:-560,560:-560]).save(out/'normal.png')
Image.fromarray(rgb).resize((750,750),Image.Resampling.LANCZOS).save(out/'small.png')
if not tests['descent']:
    save('VERIFY.json',dict(checks=tests,failures=[k for k,v in tests.items() if not v]));sys.exit(0)
stats,runs,*_=inspect(np.pad(h,1,constant_values=h.max()+1),np.pad(wet,1),np.pad(ex,1,constant_values=True),561)
test('straight',stats['full_runs']==0)
save('runs.json',runs)
sys.path.insert(0,str(E/'reach55'))
from readback import relief
view=np.s_[560:-560,560:-560]
metrics=relief(h[view],wet[view])
before=read(E/'basin57/verify_r1/out/results.json')['stats']
for k in ['all','northwest','southeast']:
    test(k+'_relief',all(abs(metrics[k]['median_m']/before[u][k]['median_m']-1)<.05 for u in ('C050','C051')))
test('texture',metrics['southeast']['fine_m'][0]<=1.02*before['C051']['southeast']['fine_m'][0])
delta=h-parent
np.savez_compressed(out/'delta.npz',height=delta,receiver=rr.ravel()-legacy)
save('results.json',dict(seams=seams,wet=int(wet.sum()),dry=int(dry.sum()),old_exits=int(g['exits'].sum()),outer=int(ex.sum()),heights=sum(d['error']==0 for d in rows),direction=sum(d['direction'] for d in rows),destination=sum(d['dest']==d['expected'] for d in rows),change=int((delta!=0).sum()),view_changes=int((h[view]!=parent[view]).sum()),minmax=[float(delta.min()),float(delta.max())],stats=stats,metrics=metrics))

prior=V/'verify_r1/out'
prior_metrics=read(prior/'results.json')['metrics']
for k in ('all','northwest','southeast'):
    test('retained_'+k,abs(metrics[k]['median_m']/prior_metrics[k]['median_m']-1)<.01)
heads=[]
for d in read(E/'adapt61/verify_r3/out/runs.json'):
    u=(560+d['start'][0])*N+560+d['start'][1]
    a=prior_trace(legacy,u);b=trace(u)
    def falls(grid,path):return float(np.min(-np.diff(grid.ravel()[path])))
    heads.append(dict(start=u,original=a[-1],actual=b[-1],prior_min=falls(parent,a),new_min=falls(h,b),steps=len(b)-1))
test('heads',len(heads)==3 and all(p['actual']==p['original'] and p['new_min']>0 for p in heads))
test('port_traces',all(trace(u)==prior_trace(legacy,u) for u in ports.values()))
prior_end=legacy.copy()
for _ in range(24):
    t=prior_end[prior_end]
    if np.array_equal(t,prior_end):break
    prior_end=t
save('heads.json',dict(heads=heads,changed_terminal_cells=int((end!=prior_end).sum()),changed_outer=int(((end!=prior_end)&(ex.flat[end]|ex.flat[prior_end])).sum()),prior_metrics=prior_metrics))
test('exact_links',np.array_equal(rr.ravel(),legacy))
test('exact_contacts',np.array_equal(prior_end,end))
test('crossing_path_levels',all(np.array_equal(parent.flat[trace(u)],h.flat[trace(u)]) for u in ports.values()))
# Determine sampling stations from upstream area on the parent, without ranking edits.
area,n=count(legacy,np.ones(parent.size,bool),fixed.ravel())
centers=np.flatnonzero((area>=400)&(area<4000)&~nd.maximum_filter(wet,11).ravel()&(r.ravel()<950))
ahead=centers.copy()
for _ in range(5):ahead=legacy[ahead]
yx=np.array(np.divmod(centers,N))
dy,dx=np.array(np.divmod(ahead,N))-yx
v=np.array([-dx,dy])/np.maximum(1,np.hypot(dx,dy))
def section(z,img):
    def sides(field,d):
        return [nd.map_coordinates(field,yx+sign*d*v,order=1) for sign in (1,-1)]
    light=img.astype(float).mean(axis=2)
    a,b=np.mean([sides(light,d) for d in (1.5,2.5,3.5)],axis=0)
    return np.abs(a-b),np.mean(sides(z,4),axis=0)-z.flat[centers]
orig=np.array(paint(parent));orig[wet]=[96,137,141]
test('parent_render',np.array_equal(orig[view],np.asarray(Image.open(prior/'normal.png'))))
a,b=section(parent,orig);c,e=section(h,rgb)
inside=r.flat[centers]<=400
samples={}
for key,sel in [('view',inside),('outside',~inside),('SE',inside&(yx[0]>960)&(yx[1]>960)),('NW',inside&(yx[0]<960)&(yx[1]<960))]:
    samples[key]=dict(n=int(sel.sum()),contrast=[float(np.mean(t[sel])) for t in (a,c)],depth_m=[float(np.median(t[sel])) for t in (b,e)],brighter=int((c[sel]>a[sel]).sum()),weaker=int((c[sel]<a[sel]).sum()))
save('sections.json',samples)
for key in ('view','outside'):
    s=samples[key]
    test('definition_'+key,s['contrast'][1]>s['contrast'][0] and s['depth_m'][1]>s['depth_m'][0])
from PIL import ImageDraw
panels=[('C-061   LP-E031',prior/'normal.png'),('C-062   LP-E031',out/'normal.png'),('C-039   P14   /   visual reference',E/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png')]
frames=[Image.open(p).convert('RGB') for _,p in panels]
board=Image.new('RGB',(sum(f.width for f in frames)+48,max(f.height for f in frames)+54),'#16212b')
draw=ImageDraw.Draw(board);x=12
for (label,p),f in zip(panels,frames):
    draw.text((x,14),label,fill='white')
    board.paste(f,(x,42));x+=f.width+12
board.save(out/'COMPARISON.png')
save('CLAIMS.json',dict(candidate='C-062',changed='Redistribute height from the inner valley to flanks along minor tributaries.',expect_visible=[dict(where='Minor valleys',what='More pronounced valley sides at the same channel locations')],expect_measured=[dict(measure='Mean opposing side contrast in the central frame',parent=samples['view']['contrast'][0],candidate=samples['view']['contrast'][1])],protected_kept=['103 crossings and receiving locations','water','both protected basins'],not_claimed=['visual acceptance','production']))
save('VERIFY.json',dict(surface_sha256=sha(folder/'surface.npz'),claims_sha256=sha(out/'CLAIMS.json'),claims_supported=all(tests.values()),summary=str([k for k,v in tests.items() if not v]) if not all(tests.values()) else '103 exact crossings and paths. Both protected basins unchanged. Zero flagged straight runs.',candidate='C-062',checks=tests,passed=all(tests.values()),failures=[k for k,v in tests.items() if not v]))
