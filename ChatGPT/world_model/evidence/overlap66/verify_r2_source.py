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
B=D/'build_r3/out'
surface=checked(B/'surface.npz',read(B/'hash.json'))
f=dict(np.load(surface))
h=f['ground'];parent=f['parent'];wet=f['wet'];edge=f['edge']
axis=f['axis'];stage=f['stage'];st=f['station'];along=f['along']
term=wet|edge
info=read(B/'limiter.json');gain=info['gain']
N=h.shape[1]
from world_model.evidence.wide49.analysis_grid import inspect
sys.path.insert(0,str(W/'loop/canyon_references'))
from measure import paint
def render(z):
    rgb=np.array(paint(z));rgb[wet]=[96,137,141]
    return rgb
rgb=render(h)
orig=render(parent)
Image.fromarray(rgb).save(out/'context.png')
Image.fromarray(rgb[view]).save(out/'normal.png')
Image.fromarray(orig[view]).save(out/'before.png')
Image.fromarray(rgb).resize((866,770),Image.Resampling.LANCZOS).save(out/'overview.png')
from PIL import ImageDraw
panels=[('LP-E019   /   before slope pass',orig[view]),('C-064   /   LP-E019',rgb[view]),('C-063   /   LP-E019',np.array(Image.open(E/'transfer65/verify_r1/out/normal.png'))),('C-039   /   P14 reference',np.array(Image.open(E/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png')))]
board=Image.new('RGB',(1638,1704),'#16212b')
draw=ImageDraw.Draw(board)
for i,(label,panel) in enumerate(panels):
    x0=12+(i%2)*813;y0=12+(i//2)*846
    draw.text((x0,y0),label,fill='white');board.paste(Image.fromarray(panel),(x0,y0+28))
board.save(out/'COMPARISON.png')
tests={}
def test(key,v):tests[key]=bool(v)
test('native_route',np.array_equal(rec[line[:-1]],line[1:]))
test('controls',read(out/'controls.json')==read(B/'controls.json') and min(read(out/'controls.json')['clearance_px'].values())>30)
test('endpoints',np.array_equal(axis[[0,-1]],guide[[0,-1]]+[0,MARGIN]) and edge[tuple(axis[-1])])
test('monotone',np.all(np.diff(stage)<0) and np.all(np.diff(along)>0))
test('chain',np.max(abs(np.diff(axis,axis=0)),axis=1).max()==1 and len(np.unique(axis,axis=0))==len(axis))
test('stage',np.array_equal(stage,np.interp(along,chain,levels)) and np.array_equal(h[tuple(axis.T)],stage))
test('wet',np.array_equal(h[wet],stage[st[wet]]) and nd.label(wet,np.ones((3,3)))[1]==1)
test('frozen',np.array_equal(h[term],parent[term]))
test('finite',np.isfinite(h).all())
legacy=route(parent).ravel();q=route(h).ravel()
for links in (legacy,q):links[term.ravel()]=np.flatnonzero(term)
test('all_links',np.array_equal(q,legacy))
test('dry_descent',np.all(h.ravel()[~term.ravel()]>h.ravel()[q[~term.ravel()]]))
area,n=count(q,np.ones(q.size,bool),term.ravel())
test('connected',n==h.size)
# Each worker window receives the upstream area from the connected graph.
# Overlap is kept out of both temporary boundary collars.
parts=[]
for name,start,stop in [('west',0,801),('east',640,1441)]:
    left=max(0,start-96);right=min(N,stop+96)
    tile=np.s_[:,left:right]
    focus=np.s_[:,start-left:stop-left]
    base=parent[tile].copy()
    fixed=term[tile].copy()
    fixed[:,[0,-1]]=True
    qlocal=route(base).ravel()
    qlocal[fixed.ravel()]=np.flatnonzero(fixed)
    side=shape(base,qlocal,area.reshape(h.shape)[tile].copy(),fixed,50.)
    local=apply_gain(base,side,qlocal,fixed,gain)
    target=local[focus].copy()
    recv=route(local).ravel()
    recv[fixed.ravel()]=np.flatnonzero(fixed)
    ry,rx=np.divmod(recv.reshape(base.shape),base.shape[1])
    world=(ry*N+rx+left)[focus]
    np.savez_compressed(out/(name+'.npz'),height=target,receiver=world,start=start)
    parts.append((target,world))
    test(name+'_height',np.array_equal(target,h[:,start:stop]))
    test(name+'_flow',np.array_equal(world,q.reshape(h.shape)[:,start:stop]))
delta=parts[0][0][:,640:]-parts[1][0][:,:161]
wrong=parts[0][1][:,640:]!=parts[1][1][:,:161]
test('shared',not delta.any() and not wrong.any())
old_run=np.arange(503,478,-1)*N+161
test('prior_exterior',np.array_equal(h[core][edge[core]],ref['ground'][edge[core]]))
test('control_stages',np.array_equal(ref['wet'],wet[core]) and np.array_equal(h[core][ref['wet']],ref['ground'][ref['wet']]) and np.array_equal(ref['axis']+[0,160],axis) and np.array_equal(ref['stage'],stage))
test('limiter',np.array_equal(medians(h,wet,windows),info['after']) and info['drift']<.01)
save('overlap.json',dict(samples=delta.size,height_errors=int(np.count_nonzero(delta)),maximum_m=float(abs(delta).max()),flow_errors=int(wrong.sum()),old_north_links=int((q[old_run]==old_run-N).sum()),old_major=int((area[old_run]>=400).sum()),drift=info['drift'],gain=gain))
stats,runs,*_=inspect(h,wet,edge,240)
for run in runs:
    run['grid_start']=(np.array(run['start'])+240).tolist()
    run['grid_end']=(np.array(run['end'])+240).tolist()
    run['edge_distance_cells']=min(min(y,x,1280-y,1440-x) for y,x in (run['grid_start'],run['grid_end']))

test('straight',stats['full_runs']==0 and not (B/'held.json').exists())
save('runs.json',runs)
sys.path.insert(0,str(E/'wide49'))
from world_model.evidence.reach55.readback import relief
a0=relief(parent[view],wet[view]);a1=relief(h[view],wet[view])
drift=max(abs(a1[k]['median_m']/a0[k]['median_m']-1) for k in a0)
test('relief',drift<.01)
r=np.max(abs(np.indices(h.shape)-np.array([640,800])[:,None,None]),axis=0)
centers=np.flatnonzero((area>=400)&(area<4000)&~nd.maximum_filter(wet,11).ravel()&(r.ravel()<=400))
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

a,b=section(parent,orig);c,e=section(h,rgb)
test('definition',c.mean()>a.mean() and np.median(e)>np.median(b))
stats['view_origin']=[240,240]
save('results.json',dict(stats=stats,drift=drift,prior=a0,final=a1,wet=int(wet.sum()),stages=len(stage),elevations=[float(stage[0]),float(stage[-1])],changed_receivers=int((legacy!=q).sum()),changed_heights=int((h!=parent).sum()),sections=len(a),contrast=[float(a.mean()),float(c.mean())],depth=[float(np.median(b)),float(np.median(e))]))
save('CLAIMS.json',dict(candidate='C-064',changed='Connected LP-E019 drainage with independently recomputed limited slopes on overlapping panels',expect_visible=[dict(where='Central rolling plain',what='Valley side definition')],expect_measured=[dict(measure='Opposing side brightness',parent=float(a.mean()),candidate=float(c.mean()))],not_claimed=['outside routing','visual acceptance']))
fail=[k for k,v in tests.items() if not v]
save('VERIFY.json',dict(candidate='C-064',surface_sha256=sha(surface),claims_sha256=sha(out/'CLAIMS.json'),passed=not fail,claims_supported=not fail,checks=tests,failures=fail,summary=str(fail)))
