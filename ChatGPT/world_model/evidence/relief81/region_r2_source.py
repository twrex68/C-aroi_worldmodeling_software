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

from scipy.optimize import isotonic_regression
from scipy.spatial import cKDTree
from collections import deque
stage=read(E/'spill80/lake_r1/out/lake.json')['stage']
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
paths=read(prev/'verify_r1/out/paths.json')
assert len(paths)==5
lake0=cc==1
sea=cc==3
assert np.all((lake0|sea)<=wet)
hood=np.ones((3,3),bool)
fringe=nd.binary_dilation(lake0,hood)&~wet
marine=nd.binary_dilation(sea,hood)&~wet
def simple(line):
    # A shortest ordered walk in the raster trace with no nonconsecutive D8 touches.
    seq=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(b-a)*4)) for a,b in zip(line,line[1:])])
    seq=np.rint(seq).astype(int)
    final=[]
    index={}
    for y,x in seq:
        near=min(index.get((y+i,x+j),len(final)) for i in (-1,0,1) for j in (-1,0,1))
        while len(final)>near+1:del index[final.pop()]
        if not final or final[-1]!=(y,x):
            index[y,x]=len(final);final.append((y,x))
    return np.array(final)
def path_cells(p):
    xy=np.array(p['source_image_xy'])
    yx=(2*np.linalg.solve(M[:,:2],(xy-M[:,2]).T)[::-1].T-[y0,x0])
    outlet=p['outlet']
    a=yx[0 if outlet else -1]
    land_margin=np.argwhere(fringe)
    hit=land_margin[cKDTree(land_margin).query(a)[1]]
    if outlet:
        coast=np.argwhere(marine)
        end=coast[cKDTree(coast).query(yx[-1])[1]]
        route=simple(np.vstack([hit,yx,end]))
        route=route[np.flatnonzero(fringe[tuple(route.T)])[-1]:]
        route=route[:np.flatnonzero(marine[tuple(route.T)])[0]+1]
    else:
        route=simple(np.vstack([yx,hit]))
        route=route[:np.flatnonzero(fringe[tuple(route.T)])[0]+1]
    assert not wet[tuple(route.T)].any() and len(route)>2
    return route@np.array([W,1])
routes={p['id']:path_cells(p) for p in paths}
marked=np.zeros_like(wet)
for path in routes.values():
    assert not nd.binary_dilation(marked,hood).flat[path].any()
    marked.flat[path]=True
control=wet|marked
def distance(path):
    a,b=path[:-1],path[1:]
    return np.r_[0,np.cumsum(metric.gc_km(lat.flat[a],lon.flat[a],lat.flat[b],lon.flat[b]))]
raw=np.load(checked(RF/'heights_v13_20260920_v3/lp_elev_v13.npy',read(E/'spill80/history_r1/out/history.json')['v13']['sha']),mmap_mode='r')[sl].astype(float)
# Remove historical shore and abandoned river geometry from the elevation prior.
supported=land&~wet
nearest=nd.distance_transform_edt(~supported,return_distances=False,return_indices=True)
raw=raw[tuple(nearest)]
raw=np.maximum(raw,.1)
pitch=np.array([np.median(edges[1][2]),np.median(edges[0][2])])
def smooth(z,km):
    return nd.gaussian_filter(z,km/pitch,mode='nearest')
# Subdivide the scale of the residual corrections, preserving the regional divides away from water.
def spread(z,anchors,level,km):
    w=anchors.astype(float)
    den=smooth(w,km)
    return z+smooth(w*(level-z),km)/(den+0.025*pitch.mean()/km)
def create(stage):
    levels=np.zeros_like(raw)
    levels[lake0]=stage
    for p in paths:
        path=routes[p['id']]
        d=distance(path)
        if p['outlet']:
            # A preliminary broad grade only, with a shared base level and no assumed discharge split.
            t=(d+pitch.mean())/(d[-1]+2*pitch.mean())
            profile=stage*(1-t)**1.25
        else:
            h=raw.flat[path]
            coarse=nd.gaussian_filter1d(h, max(1.,24/pitch.mean()),mode='nearest')
            rise=(d[-1]-d+pitch.mean())*.025
            profile=np.maximum(stage,isotonic_regression(coarse-rise,increasing=False).x)+rise
        levels.flat[path]=profile
    shore=wet&~nd.binary_erosion(wet,hood)
    anchors=marked|shore
    # Broad adjustments before fitting the narrowest residuals.
    z=smooth(raw,6.)
    unadjusted=z.copy()
    # Positive multiplicative displacements avoid floor clipping. Water tie points 
    # participate at small positive elevation until exact water is imposed.
    z=np.log(z)
    target=np.log(np.maximum(levels,1.))
    for km in [128.,64.,32.,16.,8.,4.]:
        z=spread(z,anchors,target,km)
    z=np.exp(z)
    assert np.isfinite(z).all() and z.min()>0
    unadjusted[wet]=levels[wet]
    z[control]=levels[control]
    z[fringe&~marked]=np.maximum(z[fringe&~marked],stage+.1)
    shoulder=nd.maximum_filter(np.where(marked,z,-np.inf),size=3)
    mask=~control&np.isfinite(shoulder)
    z[mask]=np.maximum(z[mask],shoulder[mask]+.05)
    return unadjusted,z

def evaluate(z):
    q=choose(z,edges,wet|rim)
    rows={}
    for p in paths:
        path=routes[p['id']]
        rows[p['id']]=dict(samples=len(path),bad=int((q[path[:-1]]!=path[1:]).sum()),end=int(cc.flat[q[path[-1]]]),first=float(z.flat[path[0]]),last=float(z.flat[path[-1]]),fall=float(np.min(-np.diff(z.flat[path]))))
    return dict(rows=rows,exits=np.flatnonzero(fringe&(z<stage)).tolist(),pits=int(((q==ids)&~(rim|wet).ravel()).sum()))
orig,z=create(stage)
result=dict(stage=stage,raw=evaluate(orig),rebuild=evaluate(z))
save('diagnostic.json',result)
# Diagnostic floor on unsolved hollows. Measure the full cost separately.
filled=connected_surface(z,np.ones_like(z,bool),control|rim,np.full_like(z,.0005))
assert np.array_equal(filled[control],z[control])
lift=filled-z
# Only evaluate low-spill basins for the optional small-depression copy.
# Select whole connected spill patches so no partial shelf is introduced.
component,count=nd.label(lift>0,hood)
depth=nd.maximum(lift,component,np.arange(count+1))
small=np.where(depth[component]<=1.,filled,z)
result.update(small=evaluate(small),near_zero=int(((z<.1)&~wet).sum()),max_height=float(z.max()),z0max=float(orig.max()),over100=int((lift>100).sum()),remaining=int((depth>1).sum()))

result.update(graded=evaluate(filled),lifted=int((lift>.001).sum()),above10=int((lift>10).sum()),maximum=float(lift.max()))
save('diagnostic.json',result)
np.savez_compressed(out/'terrain.npz',base=orig,rebuilt=z,small=small,marked=marked,cc=cc,wet=wet,stage=stage,**{'path'+str(k):v for k,v in routes.items()})
