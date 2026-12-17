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
B=D/'build_r1/out'
surface=checked(B/'surface.npz',read(B/'hash.json'))
f=dict(np.load(surface))
interpolated=f['native'];h=f['ground'];parent=f['parent'];wet=f['wet'];edge=f['edge']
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
Image.fromarray(rgb).resize((800,800),Image.Resampling.LANCZOS).save(out/'overview.png')
from PIL import ImageDraw
panels=[('LP-E024 to LP-E023   /   before slope pass',orig[view]),('C-066   /   LP-E024 to LP-E023',rgb[view]),('C-064   /   LP-E019',np.array(Image.open(E/'overlap66/verify_r2/out/normal.png'))),('C-039   /   P14 reference',np.array(Image.open(E/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png')))]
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
test('endpoints',np.array_equal(axis[[0,-1]],guide[[0,-1]]) and edge[tuple(axis[-1])])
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
donors,lock=seam_locks(legacy,term)
reg=dict(np.load(B/'regional.npz'))
test('regional',np.array_equal(reg['receiver'],q) and np.array_equal(reg['contributors'],area))
test('crossings',len(donors)>0 and np.array_equal(donors,reg['donors']) and np.array_equal(q[donors],reg['links']) and np.array_equal(h.flat[donors],reg['source_m']) and np.array_equal(h.flat[q[donors]],reg['receiver_m']))
test('midpoint',h[800,800]==seam_level and wet[800,800] and np.count_nonzero(np.diff((axis[:,1]<800).astype(int)))==1)
parts=[]
for name,start,stop in [('west',0,881),('east',720,1601)]:
    left=max(0,start-96);right=min(N,stop+96)
    tile=np.s_[:,left:right]
    focus=np.s_[:,start-left:stop-left]
    base=parent[tile].copy()
    fixed=term[tile].copy()
    fixed[:,[0,-1]]=True
    qlocal=route(base).ravel()
    qlocal[fixed.ravel()]=np.flatnonzero(fixed)
    side=shape(base,qlocal,area.reshape(h.shape)[tile].copy(),fixed|lock[tile],50.)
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
delta=parts[0][0][:,720:]-parts[1][0][:,:161]
wrong=parts[0][1][:,720:]!=parts[1][1][:,:161]
test('shared',not delta.any() and not wrong.any())
for order in [('west','east'),('east','west')]:
    joined=np.full_like(h,np.nan)
    links=np.full_like(h,-1,dtype=int)
    for name in order:
        with np.load(out/(name+'.npz')) as f:
            start=int(f['start'])
            cols=slice(start,start+f['height'].shape[1])
            joined[:,cols]=f['height'];links[:,cols]=f['receiver']
    test(order[0]+'_first',np.array_equal(joined,h) and np.array_equal(links.ravel(),q))
test('limiter',np.array_equal(medians(h,wet,windows),info['after']) and info['drift']<.01)
save('overlap.json',dict(samples=delta.size,height_errors=int(np.count_nonzero(delta)),maximum_m=float(abs(delta).max()),flow_errors=int(wrong.sum()),crossings=len(donors),eastbound=int((donors%N<800).sum()),westbound=int((donors%N>=800).sum()),large=int((area[donors]>=400).sum()),height_m=seam_level,drift=info['drift'],gain=gain))
stats,runs,*_=inspect(h,wet,edge,400)
for run in runs:
    run['grid_start']=(np.array(run['start'])+400).tolist()
    run['grid_end']=(np.array(run['end'])+400).tolist()
    run['edge_distance_cells']=min(min(y,x,1600-y,1600-x) for y,x in (run['grid_start'],run['grid_end']))

Image.fromarray(rgb[160:-160,160:-160]).save(out/'central64.png')
save('interior_runs.json',[u for u in runs if u['edge_distance_cells']>=160])
test('straight',stats['full_runs']==0 and not (B/'held.json').exists())
save('runs.json',runs)
sys.path.insert(0,str(E/'wide49'))
from world_model.evidence.reach55.readback import relief
a0=relief(parent[view],wet[view]);a1=relief(h[view],wet[view])
drift=max(abs(a1[k]['median_m']/a0[k]['median_m']-1) for k in a0)
test('relief',drift<.01)
r=np.max(abs(np.indices(h.shape)-np.array([800,800])[:,None,None]),axis=0)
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
stats['view_origin']=[400,400]
save('results.json',dict(stats=stats,drift=drift,prior=a0,final=a1,wet=int(wet.sum()),stages=len(stage),elevations=[float(stage[0]),float(stage[-1])],changed_receivers=int((legacy!=q).sum()),changed_heights=int((h!=parent).sum()),sections=len(a),contrast=[float(a.mean()),float(c.mean())],depth=[float(np.median(b)),float(np.median(e))]))
# Distinguish drainage inferred from relief from the actual wet channel.
network=rgb.copy()
network[(area.reshape(h.shape)>=400)&~term]=[111,74,32]
network[wet]=[6,93,140]
plate=Image.new('RGB',(1601,1681),'#102e38')
plate.paste(Image.fromarray(network),(0,80))
pen=ImageDraw.Draw(plate)
font=__import__('PIL.ImageFont',fromlist=['truetype']).truetype('C:/Windows/Fonts/segoeui.ttf',20)
pen.text((24,12),'LP-E024    /    WEST',font=font,fill='white')
pen.text((1400,12),'LP-E023    /    EAST',font=font,fill='white')
pen.text((281,44),'Brown   dry drainage from 1 km²       Blue   river       White   district boundary',font=font,fill='white')
for row in range(80,1680,22):pen.line((800,row,800,row+9),fill='white',width=2)
pen.line((28,1648,228,1648),fill='#102e38',width=5)
pen.text((28,1610),'10 km',fill='#102e38',font=font)
plate.save(out/'regional.png')
save('CLAIMS.json',dict(candidate='C-066',changed='Connected LP-E024 to LP-E023 drainage with independently recomputed limited slopes on overlapping panels',expect_visible=[dict(where='Central rolling plain',what='Valley side definition')],expect_measured=[dict(measure='Opposing side brightness',parent=float(a.mean()),candidate=float(c.mean()))],not_claimed=['outside routing','visual acceptance']))
from catchments import audit,endpoints
assert endpoints(np.array([1,2,2,3])).tolist()==[2,2,2,3]
try:endpoints(np.array([1,0]))
except ValueError:pass
else:raise AssertionError('cycle')
import catchments
save('audit_code.json',sha(Path(catchments.__file__)))
rows=audit(z,rec,site,h,q,wet,box[:2],step)
save('routes.json',rows)
sec=[r for r in rows if not r['trunk']]
save('summary.json',dict(total=len(rows),secondary=len(sec),outlets=len(set(tuple(r['outlet']) for r in sec)),clipped=sum(r['clipped'] for r in sec),matches=sum(r.get('matches',False) for r in sec),crossed=sum(r.get('crossed',False) for r in sec),both=sum(r.get('matches',False) and r.get('crossed',False) for r in sec),tested=sum(r['tested'] for r in sec),agree=sum(r['agree'] for r in sec)))
test('secondary_outlet',len(sec)>0 and all(r.get('matches') and r['agree']==r['tested'] for r in sec))
save('datum.json',{k:dict(minimum=float(v.min()),nonpositive=int((v<=0).sum()),dry_below_river_min=int(((v<stage.min())&~wet).sum())) for k,v in [('native_interpolated',interpolated),('before',parent),('after',h)]})
test('land_above_zero',h.min()>0)
save('side_statistics.json',{name:dict(wet=int(wet[:,part].sum()),ground_percentiles=np.percentile(h[:,part],[5,50,95]).tolist()) for name,part in [('rolling',slice(None,800)),('lowland',slice(800,None))]})
fail=[k for k,v in tests.items() if not v]
save('VERIFY.json',dict(candidate='C-066',surface_sha256=sha(surface),claims_sha256=sha(out/'CLAIMS.json'),passed=not fail,claims_supported=not fail,checks=tests,failures=fail,summary=str(fail)))
