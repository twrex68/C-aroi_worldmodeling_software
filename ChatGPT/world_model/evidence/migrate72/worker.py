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
declared.require_inside('lp',[3456,5472,4128,5856],root=R)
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

sys.path.insert(0,str(E/'basin68'))
from catchments import endpoints
from world_model.evidence.e024rake47.check import route
large=np.load(source('parent'),mmap_mode='r')[3456:4128,5472:5856].astype(float)
down=drainage(large)
roots=endpoints(down)
with np.load(source('partition')) as f:classes=f['cls'][3456:4128,5472:5856]
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
cloud={}
with np.load(A/'observations.npz') as obs:
    for key in ('source_mask','source_unfiltered'):
        y,x=np.where(obs[key])
        cloud[key]=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
cloud['D112']=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(np.subtract(b,a)))) for e in doc['edges'] for a,b in zip(e['native_yx'],e['native_yx'][1:])])

from scipy.spatial import cKDTree
pts=np.moveaxis(np.indices((384,192)),0,-1)+[3456,5472]
dist=np.min([cKDTree(p).query(pts,p=np.inf)[0] for p in cloud.values()],axis=0)

box=[3755,5544,3803,5592]
declared.require_inside('lp',box,root=R)
sl=np.s_[299:347,72:120]
assert dist[sl].min()>30 and np.all(classes[sl]>=4) and large[sl].min()>0
with np.load(source('blocks')) as f: assert f['instance'][39,57:59].tolist()==[24,23]
blocks=read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows']
for col,owner in [(57,24),(58,23)]:
    row=next(r for r in blocks if r[:2]==[39,col])
    assert row[2:4]==[f'LP-E{owner:03d}','D09'] and row[20]=='A1 rolling' and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
assert not any(m.any() for m in AcceptedPlains().window(box)[0].values())
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:assert not f['range_id'][3755:3803,5544:5592].any()
inside=np.zeros_like(large,bool);inside[sl]=True
ids=np.arange(large.size)
within=inside.ravel()
seam=within&within[down]&((ids%384<96)!=(down%384<96))
outward=within&~within[down]
inward=~within&within[down]

P=E/'ports69/plan_r1/out'
doc=read(checked(P/'binding.json','a821e15480c49e9399a9dd8fe56a482e0d27c41f1b249cc083eef4dfa6bc1a31'))
def load(name):
    key=name+'.npz'
    return dict(np.load(checked(P/key,doc['hashes'][key])))
plan=load('plan')
freeze=plan['freeze']
assert np.array_equal(large,plan['original']) and np.array_equal(roots,plan['terminal']) and np.array_equal(down,plan['down'])
def check_ports(h,q,t):
    for name,mask in [('seam',seam),('outward',outward),('inward',inward)]:
        edge=load(name)
        a,b=edge['source'],edge['receiver']
        assert np.array_equal(np.flatnonzero(mask),a)
        assert np.array_equal(q[a],b) and np.array_equal(t[a],edge['outlet'])
        assert np.array_equal(h.flat[a],edge['source_m']) and np.array_equal(h.flat[b],edge['receiver_m'])
        assert (h.flat[a]>h.flat[b]).all() and freeze[a].all() and freeze[b].all()
check_ports(large,down,roots)

import cearoi_metric_v1 as metric
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
yy,xx=np.indices(large.shape)
la,lo=tr.latlon(yy+3456,xx+5472)
def physical(h):
    nxt=ids.reshape(h.shape).copy()
    best=np.zeros_like(h)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy==dx==0:continue
            shift=lambda a:np.roll(a,(-dy,-dx),axis=(0,1))
            rate=(h-shift(h))/metric.gc_km(la,lo,shift(la),shift(lo))
            hit=rate>best
            best[hit]=rate[hit]
            nxt[hit]=(ids.reshape(h.shape)+dy*h.shape[1]+dx)[hit]
    nxt[[0,-1]]=ids.reshape(h.shape)[[0,-1]]
    nxt[:,[0,-1]]=ids.reshape(h.shape)[:,[0,-1]]
    return nxt.ravel()
def grid(h):return route(h).ravel()

V=E/'ports69/union_r2/out'
with np.load(checked(V/'saved.npz','39b349199b528f5da60aaecd24c624fda94beb5507b9cfd2236c20aebf55f975')) as f:
    parent=large.copy();parent[sl]=f['height']
    phys=physical(parent)
    assert np.array_equal(phys.reshape(large.shape)[sl],f['physical'])
assert np.array_equal(drainage(parent),down) and np.array_equal(physical(large),phys)
pterm=endpoints(phys)
disputed=within&(pterm!=roots)
assert disputed.sum()==14 and np.array_equal(parent.flat[disputed],large.flat[disputed])
with np.load(V/'metric_ports.npz') as f:
    assert np.array_equal(phys[f['source']],f['receiver'])
    assert np.array_equal(parent.flat[f['receiver']],f['receiver_m'])
    assert np.array_equal(parent.flat[f['source']],f['source_m'])
# Sample the existing planetary transform at subcell centres.
ny,nx=45,37
H,W=48*ny,48*nx
srcids=ids[within]
def center(i):
    y,x=np.divmod(i,384)
    return np.column_stack(((y-299)*ny+ny//2,(x-72)*nx+nx//2))
C=center(srcids)
def endpoint(i):
    return (int(i//384)+3456,int(i%384)+5472)

from world_model.evidence.fine70.graded_reaches import receivers
F=E/'fine70/plan_r1/out'
ports=dict(np.load(checked(F/'ports.npz',read(F/'plan.json')['hash'])))
ys=np.arange(H)[:,None]/ny+3755-(ny//2)/ny
xs=np.arange(W)[None,:]/nx+5544-(nx//2)/nx
start,finish=center(ports['source']),center(ports['receiver'])

K=E/'fine70'
orig=np.load(checked(K/'build_r3/out/surface.npy','807ba5fd7d24f9a828583e294b0ff1d3d9b8231d45d50248166889db3b9286c1'))
with np.load(checked(K/'verify_r3/out/network.npz','6dbff1f9c9620b31422d56d04bd28e797412b0fb5cfa98956d2120fcdfa520f5')) as f:
    oldq=f['receiver'];oldout=f['terminal'];oldarea=f['area']
with np.load(checked(K/'build_r3/out/controls.npz','bcd5cc3bcb47b2e555bddce8764f633b01167d847b1b5b2556c35da7502c98c8')) as f:
    exits=f['exits'];entry=f['entry']
centers=C[:,0]*W+C[:,1]
oldcross=(np.arange(orig.size)%W<W//2)!=(oldq%W<W//2)

from PIL import ImageDraw,ImageFont
from world_model.evidence.erosion71.incision import incision
z=np.array([[5.,3.,1.]])
assert np.array_equal(incision(z,np.array([1,2,2]),np.ones(3),np.zeros(3),np.array([False,False,True])),np.array([[3.5,2.,1.]]))
def measure(h,network,view):
    with np.load(network) as f:
        a=f['area'];r=f['receiver'];t=f['terminal']
    assert np.array_equal(t,oldout)
    assert np.array_equal(r[oldcross],oldq[oldcross])
    assert np.array_equal(h.flat[oldcross],orig.flat[oldcross])
    assert np.array_equal(h.flat[r[oldcross]],orig.flat[r[oldcross]])
    assert np.array_equal(h.flat[centers],orig.flat[centers])
    assert np.array_equal(h[entry>=0],orig[entry>=0]) and np.array_equal(h[exits>=0],orig[exits>=0])
    # Compare the distribution of 1-10 km2 tributary cross sections, without a selected crop.
    samples=np.flatnonzero((a>=400)&(a<4000))
    y,x=np.divmod(samples,W)
    samples=samples[(x>8)&(x<W-9)&(y>8)&(y<H-9)]
    target=samples
    for _ in range(5):target=r[target]
    mid=np.array(np.divmod(samples,W))
    dy,dx=np.array(np.divmod(target,W))-mid
    norm=np.array([-dx,dy])/np.maximum(1.,np.hypot(dy,dx))
    def at(field,offset):return nd.map_coordinates(field,mid+offset*norm,order=1)
    light=np.array(Image.open(view/'normal.png')).mean(axis=2)
    contrast=np.abs(at(light,2.5)-at(light,-2.5))
    depth=(at(h,4)+at(h,-4))*.5-h.flat[samples]
    runs=read(view/'runs.json')
    return dict(sections=len(samples),depth_m=float(np.median(depth)),brightness=float(np.mean(contrast)),straight=len(runs),longest_m=max((u[-1] for u in runs),default=0),maximum_slope_degrees=float(np.degrees(np.arctan(np.hypot(*np.gradient(h,50.)).max()))))
paths=[K/'verify_r3/out',E/'erosion71/verify_r3/out',D/'verify_r3/out']
panels=['C-067    Previous guides','C-068    Fixed beds','C-069    Migrating beds']
sheet=Image.new('RGB',(2451,942),'#132936')
pen=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22)
stats=[]
for n,v in enumerate(paths):
    b=[K/'build_r3/out',E/'erosion71/build_r3/out',D/'build_r3/out'][n]
    h=np.load(checked(b/'surface.npy',read(b/'hash.json')))
    s=measure(h,v/'network.npz',v)
    stats.append(s)
    x=12+n*813
    sheet.paste(Image.open(v/'center.png'),(x,59))
    pen.text((x,14),panels[n],font=font,fill='white')
    pen.text((x,870),f"Full grid    {s['straight']} straight runs ≥ 1 km     |     Longest {s['longest_m']/1000:.2f} km",font=font,fill='white')
    pen.text((x,903),"Central 40 km    /    normal light    /    native display scale",font=font,fill='#aac8ce')
save('comparison.json',stats)
sheet.save(out/'comparison.png')

from world_model.evidence.erosion71.incision import network
with np.load(E/'erosion71/verify_r3/out/network.npz') as f:q0=f['receiver']
spine,nodes,guard=network(q0,oldout.reshape(H,W),entry,exits,centers)
v=D/'verify_r3/out'
with np.load(D/'build_r3/out/controls.npz') as f:fixed=np.isfinite(f['bed'])
with np.load(v/'network.npz') as f:q=f['receiver']
controls=(entry>=0)|(exits>=0)
controls.flat[centers]=True
controls.flat[oldcross]=True
controls.flat[oldq[oldcross]]=True
rows=[]
for y,x,vv,w,length in read(v/'runs.json'):
    steps=max(abs(vv-y),abs(w-x))
    a=np.arange(steps+1)
    r=(y+a*((vv-y)//steps))*W+x+a*((w-x)//steps)
    assert np.array_equal(q[r[:-1]],r[1:])
    rows.append(dict(start=[y,x],length=length,hard=int(controls.flat[r].sum()),guard=int(guard.flat[r].sum()),fixed=int(fixed.flat[r].sum()),nodes=int(nodes.flat[r].sum()),same=int((q0[r[:-1]]==r[1:]).sum()),steps=steps))
save('attribution.json',rows)
save('attribution_summary.json',dict(touches_control=sum(r['hard']>0 for r in rows),touches_guard=sum(r['guard']>0 for r in rows),all_inherited=sum(r['same']==r['steps'] for r in rows),mostly_internal=sum(r['fixed']>r['steps']/2 and not r['hard'] for r in rows),no_hard_or_guard=sum(not(r['hard'] or r['guard']) for r in rows)))

from corridor import constrain,RADIUS_KM
limits=read(D.parents[1]/'obligations/records/river_migration_20261216/limits.json')
# Screen a continental translation. Short bends must survive.
a=np.column_stack((np.zeros(1001),np.linspace(0.,1000.,1001)*180/np.pi/RADIUS_KM))
proposal=a.copy()
proposal[:,0]+=2.

# Corresponding anchors remain pinned. Long-baseline direction must be positive.
test={}
for name,p in [('shift',proposal),('bend',a+np.column_stack((.02*np.sin(np.arange(len(a))/10),np.zeros(len(a)))))]:
    m,info=constrain(a,p,limits,[500])
    assert np.all(np.diff(m[:,1])>0) and np.array_equal(m[[0,500,-1]],a[[0,500,-1]])
    assert np.max(abs(m[:,0]))*np.pi/180*RADIUS_KM<=10.00001
    if name=='bend':assert info['max_ns_km']>1.
    assert info['max_smoothed_fraction']<=.100001
    test[name]=info
save('corridor_checks.json',test)

# Quantify the influence of migration relative to the immediate parent.
with np.load(v/'network.npz') as f:fin=f['area']
with np.load(E/'erosion71/verify_r3/out/network.npz') as f:prior=f['area']
before=prior>=400
after=fin>=400
assert np.array_equal(q[oldcross],q0[oldcross])
save('migration.json',dict(changed_receivers=int((q!=q0).sum()),prior_channel_cells=int(before.sum()),new_channel_cells=int(after.sum()),vacated=int((before&~after).sum()),occupied=int((after&~before).sum())))
