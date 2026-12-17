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
declared.require_inside('lp',[3400,3600,5824,5312],root=R)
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


from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric
box=[3400,3600,5824,5312]
y0,x0,y1,x1=box
sl=np.s_[y0:y1,x0:x1]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
prior=np.load(source('parent'),mmap_mode='r')[sl].astype(float)
base=np.load(checked(RF/'cont_elev_lp_rf1.npy','dd36da3654dddf225ad07e858a7a21edb8ab5e9f200db6581389cb329f1ee1cc'),mmap_mode='r')[sl].astype(float)
with np.load(source('partition')) as f:
    cls=f['cls'][sl]; lake=(cls==2)&(f['lake_id'][sl]==4)
with np.load(source('blocks')) as f:blocks=f['instance']
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=D.parents[1]/'obligations/records'

auth=read(rec/'lp_geography_20261216/scope.json')
checked(R/auth['source'],auth['sha256'])
assert len(auth['outlets'])==2
prev=E/'shore79'
hashes={v['file'].replace(chr(92),'/'):v['sha256'].lower() for v in csv.DictReader((prev/'identities.csv').open(encoding='utf-8-sig'))}
def prior_file(k):return checked(prev/k,hashes[k])
land=cls>=4
H,W=land.shape
from world_model.production_research.channel_network import connected_surface
from world_model.evidence.flow74.regional import areas,accumulate
sys.path.insert(0,str(E/'flow74'))
from world_model.evidence.source76.channel import choose
from itertools import groupby

n=H*W
ids=np.arange(n)
rim=np.zeros_like(land)
rim[[0,-1]]=True
rim[:,[0,-1]]=True
from scipy.spatial import cKDTree

with np.load(checked(RF/'uplift_field_20260927_v2_lp/lp_uplift_field.npz','e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')) as f:
    start=f['z_start'][sl].astype(float)
assert np.isfinite(start[land]).all()

# Source components count as continuous receiving lines only when they reach mapped water.
from numba import njit
from scipy import ndimage as nd
def ends(q):
    r=q.copy()
    for _ in range(q.size.bit_length()):
        if np.array_equal(r,r[r]):break
        r=r[r]
    assert (q[r]==r).all()
    return r
@njit
def find(parent,a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
@njit
def connect(q,root,protected,src,dst,order):
    # Kruskal over local catchments. Keep every existing receiver except the
    # uphill link at a pass and the single reverse path down to the old pit.
    parent=np.arange(len(q))
    total=0
    for k in order:
        i=src[k];j=dst[k]
        a=find(parent,root[i]);b=find(parent,root[j])
        if a==b or (protected[a] and protected[b]):continue
        if protected[a]:
            i,j=j,i
            a,b=b,a
        parent[a]=b
        while True:
            nxt=q[i]
            q[i]=j
            if nxt==i:break
            j,i=i,nxt
        total+=1
    return total

with np.load(prior_file('basin_r3/out/regional.npz')) as f:
    stop=f['stop']
    wet=f['wet']
with np.load(prior_file('align_r1/out/source.npz')) as f:cc=f['cc']
trace=stop&~rim&~wet
missing=~land&~wet
idx=nd.distance_transform_edt(~land,return_distances=False,return_indices=True)
lat,lon=tr.latlon(np.arange(y0,y1)[:,None],np.arange(x0,x1)[None,:])
weights=areas(tr,metric.RADIUS_KM,np.arange(y0,y1+1)-.5,np.arange(x0,x1+1)-.5)*(~wet).ravel()
edges=[]
for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
    a=np.s_[0:H-dy,max(0,-dx):W-max(dx,0)]
    b=np.s_[dy:H,max(0,dx):W-max(-dx,0)]
    edges.append((a,b,metric.gc_km(lat[a],lon[a],lat[b],lon[b])))
grid=ids.reshape(H,W)

from PIL import ImageDraw,ImageFont
data=np.load(D/'region_r2/out/terrain.npz')
stage=float(data['stage'])
assert np.array_equal(wet,data['wet']) and np.array_equal(cc,data['cc'])
routes={k:data['path'+str(k)] for k in [13,15,18,24,25]}
stage_mask=cc==1
fringe=nd.binary_dilation(stage_mask,np.ones((3,3)))&~wet
sea=cc==3
stats={}
for variant in ['base','rebuilt','small']:
    z=data[variant]
    assert (z[stage_mask]==stage).all() and (z[sea]==0).all()
    # Recompute physical steepest descent independently using all eight offsets.
    rec=ids.reshape(H,W).copy()
    slope=np.zeros_like(z)
    for dy in [-1,0,1]:
        for dx in [-1,0,1]:
            if dx==dy==0:continue
            v=np.roll(z,(dy,dx),(0,1))
            length=metric.gc_km(lat,lon,np.roll(lat,(dy,dx),(0,1)),np.roll(lon,(dy,dx),(0,1)))
            g=(z-v)/length
            mask=(g>slope)&~(wet|rim)
            rec[mask]=grid[mask]-dy*W-dx
            slope[mask]=g[mask]
    q=rec.ravel()
    r=ends(q)
    pits=(q==ids)&~(rim|wet).ravel()
    exits=np.flatnonzero(fringe&(z<stage))
    a,flag=accumulate(q,weights,(nd.maximum_filter(rim,3)&~wet).ravel())
    assert np.isclose(a[q==ids].sum(),weights.sum())
    report={}
    for k,path in routes.items():
        expected=3 if k>=24 else 1
        target=int(cc.flat[r[path[0]]])
        exact=int((q[path[:-1]]==path[1:]).sum())
        report[k]=dict(samples=len(path),correct=exact,end=target,imports=bool(flag[path[-1]]),area=float(a[path[-1]]))
        if variant!='base':
            assert target==expected and exact==len(path)-1 and cc.flat[q[path[-1]]]==expected
    if variant!='base':
        assert set(exits)=={routes[24][0],routes[25][0]}
        # One lake reservoir. Exercise a range of positive splits for conservative routing.
        total=a[stage_mask.ravel()].sum()
        for f in [.1,.5,.9]:
            shares=np.array([f,1-f])*total
            assert np.isclose(sum(shares),total) and min(shares)>0
            # Propagate each share from its own lake exit to the sea on the raw surface.
            for k,share in zip([24,25],shares):
                pulse=np.zeros(n)
                pulse[routes[k][0]]=share
                flow,_=accumulate(q,pulse,np.zeros(n,bool))
                assert np.isclose(flow[sea.ravel()].sum(),share)
    stats[variant]=dict(pits=int(pits.sum()),trapped=int(pits[r].sum()),exits=len(exits),to_rim=int((~wet.ravel()&rim.flat[r]).sum()),lake_area=float(a[stage_mask.ravel()].sum()),routes=report)
save('validation.json',stats)

im=Image.new('RGB',(1360,930),'#faf9f5')
draw=ImageDraw.Draw(im)
def label(x,y,t,size,bold=False,color='#163343'):
    draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size),fill=color)
label(48,25,'R06    /    Two routes from one lake',39,True)
label(49,87,'Sampled ground before reconstruction',23,True,'#a05228')
label(501,87,'Rebuilt valley floor',23,True,'#006c76')
label(1020,87,'Test stage   %.2f m'%stage,22)
baseline=data['base'];built=data['rebuilt']
for j,k in enumerate([24,25]):
    path=routes[k]
    d=np.r_[0,np.cumsum(metric.gc_km(lat.flat[path[:-1]],lon.flat[path[:-1]],lat.flat[path[1:]],lon.flat[path[1:]]))]
    bottom=437+j*364
    cap=100*np.ceil(max(baseline.flat[path].max(),stage)/100)
    label(48,bottom-293,['Southern outlet','Southeastern outlet'][j],27,True)
    label(990,bottom-290,f'{d[-1]:,.0f} km along grid path',20)
    def height(z):return bottom-225*z/cap
    for h in np.linspace(0,cap,5):
        y=height(h)
        draw.line((112,y,1290,y),fill='#d3d8d4',width=2)
        label(35,y-14,f'{h:.0f}',19)
    for v,c in [(baseline,'#b36132'),(built,'#007782')]:
        draw.line(list(zip((112+1178*d/d[-1]).tolist(),height(v.flat[path]).tolist())),fill=c,width=4)
    label(110,bottom+5,'Lake',19)
    label(1255,bottom+5,'Sea',19)
label(48,866,'Elevation in metres. Each panel uses its own scale. Profiles follow diagnostic paths on the native grid.',21)
im.save(out/'outlets.png')
