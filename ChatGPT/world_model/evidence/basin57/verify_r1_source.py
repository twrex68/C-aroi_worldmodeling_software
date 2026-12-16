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
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
sys.path.insert(0,str(W/'loop/canyon_references'))
from measure import paint
sys.path.insert(0,str(E/'wide49'))
from analysis_grid import inspect
sys.path.insert(0,str(E/'reach55'))
from readback import relief
folder=D/'build_r3/out'
src=checked(folder/'SURFACE.npz',read(folder/'BUILD.json')['surface'])
with np.load(src) as f:g=dict(f)
h=g['ground'];w=g['wet'];ex=g['exits']
fixed=w|ex
checks={};observed={}
def test(k,a):checks[k]=bool(a)
test('finite',np.isfinite(h).all())
def draw(z,water):
    rgb=np.array(paint(z));rgb[water]=[96,137,141];return rgb
rgb=draw(h,w)
Image.fromarray(rgb).save(out/'context.png')
Image.fromarray(rgb[view]).save(out/'normal.png')
Image.fromarray(draw(old['ground'],old['wet'])[240:-240,240:-240]).save(out/'baseline.png')
Image.fromarray(rgb).resize((760,760),Image.Resampling.LANCZOS).save(out/'small.png')
test('saved_render',np.array_equal(np.asarray(Image.open(out/'normal.png')),rgb[view]))
test('old_water',np.array_equal(g['original'][cut],old['wet']) and np.all(w[g['original']]) and np.array_equal(h[g['original']],old['ground'][old['wet']]))
test('retained_stage',np.array_equal(g['stage'],old['stage']) and np.array_equal(g['old_axis'],old['axis']+120))
test('wet_components',nd.label(w,np.ones((3,3)))[1]==1)
for name in ['upper','lower','minor','main','outflow']:
    p=g[name+'_axis'];lev=g[name+'_levels'];r=h[xy(p)]
    test(name+'_connected',np.all(w[xy(p)]) and np.all(np.max(np.abs(np.diff(p,axis=0)),axis=1)==1))
    test(name+'_stage',np.array_equal(r,lev))
    test(name+'_fall',np.all(np.diff(r)<0))
    observed[name]=[len(p),int((r!=lev).sum()),int((np.diff(r)>=0).sum()),float(r[0]),float(r[-1])]
for name in ('main','lower','minor'):
    test(name+'_junction',np.array_equal(g[name+'_axis'][-1],pixel(junction)) and np.array_equal(g['outflow_axis'][0],pixel(junction)))
test('old_join',np.array_equal(g['upper_axis'][-1],g['old_axis'][0]) and np.array_equal(g['lower_axis'][0],g['old_axis'][-1]))
p=g['main_axis']
test('main_crossing',p[0,0]>1400 and p[-1,1]>1400 and np.any((p[:,0]<1400)&(p[:,1]<1400)))
# Independent receiver calculation including nonterminal outer cells, without periodic wrap.
padded=np.pad(h,1,constant_values=h.max()+1)
rp=route(padded)[1:-1,1:-1]
rr,cc=np.divmod(rp,N+2)
receiver=(rr-1)*N+cc-1
receiver[fixed]=np.flatnonzero(fixed)
assert receiver.min()>=0 and receiver.max()<h.size
ar,n=count(receiver.ravel(),np.ones(h.size,bool),fixed.ravel())
test('dry_drainage',n==h.size and int(ar[fixed.ravel()].sum())==n and (h[~fixed]>h.ravel()[receiver[~fixed]]).all())
H=np.load(E/'relief50/build_r3/out/SURFACE.npz')
prev=route(H['ground']);free=~(H['wet']|H['edge'])
delta=receiver[cut]-(np.arange(h.size).reshape(h.shape)[cut])
dr,dc=np.divmod(prev,1281)
changed=free&(delta!=((dr-np.indices(prev.shape)[0])*N+dc-np.indices(prev.shape)[1]))
test('C050_links',not changed.any())
don=H['donors']
observed['receiver_changes']=int(changed.sum())
observed['donor_changes']=int(changed.ravel()[don].sum())
observed['donor_vertical_changes']=int(np.count_nonzero(h[cut].flat[don]!=H['ground'].flat[don]))
test('C050_beds',observed['donor_vertical_changes']==0)
np.savez_compressed(out/'differences.npz',changed=changed,new_receivers=receiver[cut],old_receivers=prev)
with np.load(T/'basin_r1/out/masks.npz') as masks:
    for k in masks.files:
        b=masks[k]
        observations=[int(np.count_nonzero(h[cut][b]!=old['ground'][b])),int(changed[b].sum()),int(w[cut][b].sum())]
        test(k+'_unchanged',not any(observations))
        observed[k]=observations
observed['stats']={}
for k,surf,water in [('new',h[view],w[view]),('C050',H['ground'][240:-240,240:-240],H['wet'][240:-240,240:-240]),('C051',old['ground'][240:-240,240:-240],old['wet'][240:-240,240:-240])]:
    observed['stats'][k]=relief(surf,water)
stats=observed['stats']
for k in ('all','southeast','northwest'):
    test(k+'_relief',all(abs(stats['new'][k]['median_m']/stats[m][k]['median_m']-1)<.05 for m in ('C050','C051')))
test('texture',stats['new']['southeast']['fine_m'][0]<=1.02*stats['C051']['southeast']['fine_m'][0])
padmask=np.pad(w,1)
bound=np.pad(ex,1,constant_values=True)
if checks['dry_drainage']:
    s,runs,*_=inspect(padded,padmask,bound,361)
    observed['full']=s
    test('full_limit',s['full_runs']==0)
    test('connections',s['incoming']==31 and s['outgoing']==33)
    save('runs.json',runs)
# Follow the directed wet network from each branch to the shared outlet.
from collections import deque
finish=tuple(g['outflow_axis'][-1])
reach=np.zeros_like(w);reach[finish]=True
todo=deque([finish])
while todo:
    r,c=todo.popleft()
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            a,b=r+dr,c+dc
            if 0<=a<N and 0<=b<N and w[a,b] and not reach[a,b] and h[a,b]>=h[r,c]:
                reach[a,b]=True
                todo.append((a,b))
observed['unconnected_water']=int((w&~reach).sum())
test('wet_to_outlet',observed['unconnected_water']==0)
for k in ('main','minor','upper','lower','old'):
    test(k+'_to_outlet',np.all(reach[xy(g[k+'_axis'])]))
# Check that no tributary from outside changes control basin membership.
terminal=receiver.ravel().copy()
for _ in range(24):
    other=terminal[terminal]
    if np.array_equal(other,terminal):break
    terminal=other
with np.load(T/'basin_r1/out/masks.npz') as masks:
    for k in masks.files:
        m=np.zeros_like(w);m[cut]=masks[k]
        incoming=~m.ravel()&m.ravel()[receiver.ravel()]
        observed[k+'_incoming']=int(incoming.sum())
        test(k+'_divide',not incoming.any())
        test(k+'_wet_outlet',np.all(reach.ravel()[terminal[m.ravel()]]))
# Report membership of all original southeast dry starts, including areas now wet.
ii,jj=np.indices((801,801))
se=(ii>400)&(jj>400)&free[240:-240,240:-240]
observed['southeast_start_count']=int(se.sum())
observed['southeast_at_wet']=int(np.count_nonzero(w.ravel()[terminal.reshape(h.shape)[view][se]]))
observed['southeast_with_wet_path']=int(np.count_nonzero(reach.ravel()[terminal.reshape(h.shape)[view][se]]))
test('original_view_render',np.array_equal(np.asarray(Image.open(out/'baseline.png')),np.asarray(Image.open(E/'sides51/verify_r2/out/restored.png'))))

cross=read(T/'network_r2/out/crossings.json')
offset={}
paths_old=np.vstack([g['upper_axis'],g['old_axis'],g['lower_axis']])
for name,events in [('main',[(67,1),(31,-1)]),('lower',[(27,-1)])]:
    line=(g['main_axis'] if name=='main' else paths_old)-120
    inside=((line>=0)&(line<=1280)).all(axis=1).astype(int)
    idx=np.flatnonzero(np.diff(inside))
    test(name+'_sequence',list(np.diff(inside)[idx])==[v for _,v in events])
    for j,(key,direction) in zip(idx,events):
        loc=line[j+int(direction>0)]
        expected=cross[key]['grid']
        error=float(np.linalg.norm(loc-expected)*50)
        offset[key]=[loc.tolist(),expected,error]
        test('X'+str(key),error<=min(step)/2)
paths=[g['main_axis'],np.vstack([g['upper_axis'],g['old_axis'],g['lower_axis']]),g['minor_axis'],g['outflow_axis'][::-1]]
for i,p in enumerate(paths):
    for q in paths[:i]:
        test('separate_%s_%s'%(i,len(q)),set(map(tuple,p))&set(map(tuple,q))=={tuple(pixel(junction))})
# The old square is a measurement line only. Inspect the actual face steps.
r,c=np.indices(h.shape)
outer=np.maximum(abs(r-mid),abs(c-mid))
for name,rad in [('inner',639),('former',640),('outer',641)]:
    a,b=np.where(outer==rad)
    a1=a+np.sign(a-mid)*(abs(a-mid)==rad)
    b1=b+np.sign(b-mid)*(abs(b-mid)==rad)
    observed[name+'_steps_m']=np.percentile(abs(h[a,b]-h[a1,b1]),[50,95,99,100]).tolist()
test('old_axis_actual',np.array_equal(h[xy(g['old_axis'])],old['stage']))
test('ink',not any(k['inside'] for k in read(folder/'INK.json').values()))
for k in ('primary','comparison'):
    with np.load(T/'basin_r1/out/masks.npz') as bm:
        b=bm[k]
        a,c=np.divmod(route(old['ground']),1281)
        test(k+'_links',np.array_equal(receiver[cut][b],((a+120)*N+c+120)[b]))
        observed[k+'_cells']=int(b.sum())
save('DIAGNOSTIC.json',dict(crossings=offset,failures=[k for k,v in checks.items() if not v],dry=int((~fixed).sum()),wet=int(w.sum()),old_wet=int(old['wet'].sum()),exits=int((ex&~w).sum())))
save('results.json',observed)
save('CLAIMS.json',dict(candidate='C-057',changed='Regional river construction across the former perimeter.',expect_visible=[dict(where='Full context',what='Test for the additional branch and the eastern junction.')],limitations='Experimental guide only. No acceptance or complete watershed claim. See results for all failures.'))
save('VERIFY.json',dict(candidate='C-057',surface_sha256=sha(src),claims_sha256=sha(out/'CLAIMS.json'),passed=all(checks.values()),claims_supported=all(checks.values()),checks=checks,summary=str([k for k,v in checks.items() if not v])))
