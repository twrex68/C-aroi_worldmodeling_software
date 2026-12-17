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

def solve(name,z):
    parent=z
    z=np.where(wet,0.,z)
    z[missing]=parent[tuple(idx[:,missing])]
    raw=choose(z,edges,stop)
    root=ends(raw)
    free=~stop.ravel()
    pairs=[]
    for a,b,length in edges:
        i,j=grid[a].ravel(),grid[b].ravel()
        mask=(root[i]!=root[j])&(free[root[i]]|free[root[j]])
        pairs.append((i[mask],j[mask],length.ravel()[mask]))
    i,j,dist=[np.concatenate(x) for x in zip(*pairs)]
    # Distance along the unmodified upstream path from each candidate to its local low point.
    path=metric.gc_km(lat.ravel(),lon.ravel(),lat.flat[raw],lon.flat[raw])
    links=raw.copy()
    while np.any(links!=links[links]):
        path=path+path[links]
        links=links[links]
    def select(i,j,dist,mode):
        hi=np.maximum(z.flat[i],z.flat[j])
        step=np.abs(z.flat[i]-z.flat[j])
        a=np.minimum(i,j);b=np.maximum(i,j)
        # Fixed native coordinates, independent of crop width and edge enumeration.
        key=lambda p:(p//W+y0)*8192+(p%W+x0)
        u=key(a).astype(np.uint64);v=key(b).astype(np.uint64)
        tie=(u*0x9e3779b97f4a7c15)^(v*0xbf58476d1ce4e5b9)
        if mode=='alternate':tie=~tie
        order=np.lexsort((v,u,tie,np.round(dist,6),np.round(path[i]+path[j]+dist,6),step,hi))
        q=raw.copy()
        count=connect(q,root,stop.ravel(),i,j,order)
        assert count==((raw==ids)&free).sum()
        r=ends(q)
        assert stop.ravel()[r].all() and (q[~free]==ids[~free]).all()
        area,_=accumulate(q,weights,(nd.maximum_filter(rim,3)&~wet).ravel())
        assert np.isclose(area[~free].sum(),weights.sum())
        return q,r
    q,r=select(i,j,dist,'normal')
    u,v=select(j[::-1],i[::-1],dist[::-1],'reverse')
    assert np.array_equal(q,u) and np.array_equal(r,v)
    _,alt=select(i,j,dist,'alternate')
    with np.load(prior_file('basin_r3/out/'+name+'.npz')) as f:old=f['q']
    assert (ends(old)[~free]==ids[~free]).all()
    comparison={}
    for k,rec in [('old',old),('stable',q)]:
        delta=z.flat[rec]-z.ravel()
        supported=free&~missing.ravel()&~missing.flat[rec]&~wet.flat[rec]
        up=delta[supported&(delta>0)]
        comparison[k]=dict(changed=int((raw!=rec).sum()),up=len(up),over100=int((up>100).sum()),max=float(up.max()),sum=float(up.sum()))
    inside=free&~rim.flat[r]&~rim.flat[alt]
    with np.load(prior_file('basin_r3/out/marked.npz')) as f:lbl=f['lbl']
    M=np.array(read(D.parents[1]/'obligations/records/lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
    t,l=np.floor(M@[x0/2,y0/2,1])[::-1]
    y,x=np.mgrid[y0:y1,x0:x1]
    Y=np.rint((M[1,0]*x+M[1,1]*y)/2+M[1,2]-t).astype(int)
    X=np.rint((M[0,0]*x+M[0,1]*y)/2+M[0,2]-l).astype(int)
    kind=np.where(wet,-cc,lbl[Y,X]).ravel()
    comparison['different_contact']=int((inside&(kind[r]!=kind[alt])).sum())
    comparison['pits']=int((free&(raw==ids)).sum())
    assert comparison['pits']==(200049 if name=='regional' else 8965)
    comparison.update(pairs=len(i),inside=int(inside.sum()),reverse=int((q!=u).sum()),alternate=int((inside&(r!=alt)).sum()),rim=int((free&rim.flat[r]).sum()))
    np.savez_compressed(out/(name+'.npz'),q=q.astype(np.int32),target=r.astype(np.int32))
    save(name+'.json',comparison)
for name,z in [('regional',start),('prior',prior)]:solve(name,z)

@njit
def unionflat(parent,i,j):
    for k in range(len(i)):
        a=find(parent,i[k]);b=find(parent,j[k])
        if a!=b:parent[max(a,b)]=min(a,b)
def flat(z):
    parent0=z
    z=np.where(wet,0.,z)
    z[missing]=parent0[tuple(idx[:,missing])]
    base=choose(z,edges,stop)
    parent=ids.copy()
    for a,b,_ in edges:
        equal=z[a]==z[b]
        unionflat(parent,grid[a][equal],grid[b][equal])
    r=ends(parent)
    escape=stop.ravel()|(base!=ids)
    open_=np.bincount(r[escape],minlength=n)>0
    closed=~open_[r]
    counts=np.bincount(r[closed])
    return dict(terminals=int((~escape).sum()),escape_flat=int((~escape&~closed).sum()),closed_groups=int((counts>0).sum()),single=int((counts==1).sum()),largest=int(counts.max()))
history={}
for name,z in [('v13',np.load(RF/'heights_v13_20260920_v3/lp_elev_v13.npy',mmap_mode='r')[sl].astype(float)),('v14',np.load(RF/'heights_v14_20260920_v1/lp_elev_v14.npy',mmap_mode='r')[sl].astype(float)),('regional',start),('prior',prior)]:
    history[name]=flat(z)
    history[name]['high_crossing']=float(z[4726-y0,4727-x0])
    assert history[name]['terminals']==read(D/'history_r1/out/history.json')[name]['total']
    save('groups.json',history)
