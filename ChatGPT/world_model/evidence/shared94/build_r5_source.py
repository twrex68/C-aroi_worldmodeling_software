"""Joint relief diagnostic with shared extent92 measurement routines."""
from pathlib import Path
import argparse,os,json,hashlib,traceback,sys
import numpy as np
from scipy import ndimage as nd
from heapq import heappush,heappop
from numba import njit
from world_model.obligations import declared
from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric

p=argparse.ArgumentParser()
for a in ('root','work','out'):p.add_argument('--'+a,type=Path)
out=p.parse_args().out
out.mkdir()
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
E=Path(__file__).resolve().parent.parent
R=Path(os.environ['CEAROI_ROOT'])
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(file):return json.loads(file.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,indent=1),encoding='utf8')
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
rec=E.parent/'obligations/records'
auth=read(rec/'lp_geography_20261216/scope.json')
assert digest(R/auth['source'])==auth['sha256']
reg=read(rec/'lp_authored_rivers_20261215/registration.json')
M=np.array(reg['map_xy1_to_source_xy'])
transform=R/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
assert digest(transform)=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
tr=NativeTransform.from_json(transform)
hood=np.ones((3,3),bool)
offset=np.array([(a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b])

@njit
def fill(z,target,delta):
    h=z.copy()
    visited=target!=0
    queue=[(0.,np.int64(0))]
    heappop(queue)
    for i in np.flatnonzero(target>0):
        heappush(queue,(z[i],i))
    while queue:
        level,i=heappop(queue)
        for d in delta:
            j=i+d
            if j<0 or j>=h.size or visited[j]:continue
            visited[j]=True
            h[j]=max(z[j],level)
            heappush(queue,(h[j],j))
    return h

@njit
def descend(z,target,delta,dy,dx,lat):
    # Neighbours ordered in common geographic coordinates for exact ties.
    q=np.arange(z.size)
    direction=np.full(z.size,-1,np.int8)
    for i in range(z.size):
        if target[i]!=0:continue
        best=0.
        for k,d in enumerate(delta):
            j=i+d
            if z[j]>=z[i]:continue
            dist=np.sqrt(np.sin(dy[k]/2)**2+np.cos(lat[i])*np.cos(lat[j])*np.sin(dx[k]/2)**2)
            slope=(z[i]-z[j])/np.arcsin(dist)
            if slope>best:
                q[i]=j
                direction[i]=k
                best=slope
    return q,direction

def affine(center,rift):
    def ll(y,x):
        if rift:
            x,y=2*np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2])
        return np.radians(tr.latlon(y,x))
    origin=ll(*center)
    J=np.stack([ll(*(center+d))-origin for d in np.eye(2)],axis=1)
    J[1]=(J[1]+np.pi)%(2*np.pi)-np.pi
    return origin,J

def native_controls():
    home=E/'erode86/context_r1/out'
    with np.load(home/'terrain.npz') as f:
        mask=f['mask']; split=int(f['split']);west=int(f['west']);ocean=int(f['sea'])
        pairs=f['pairs'];box=f['origin_yx'];fraction=float(f['west_fraction'])
    assert 0<fraction<1 and tuple(box)==(1330,3200)
    with np.load(E/'water83/outline_r1/out/reference.npz') as f:
        i,j=box-f['origin_yx']
        y,x=np.where(f['floor'])
        assert len(y)==mask.sum() and np.all(mask[y-i,x-j]) and min(y-i)>=0 and min(x-j)>=0
    paths=read(E/'falls84/trace_r1/out/paths.json')
    joins=read(E/'split85/rim_r1/out/joins.json')
    def ids(seq):return np.ravel_multi_index(tuple((np.array(seq)-box).T),mask.shape)
    assert mask.sum()==97892
    assert ids(paths['West'])[:2].tolist()==[split,west] and ids(paths['sea'])[:2].tolist()==[split,ocean]
    result={}
    for job,tag in [('trial','free'),('floor','relief')]:
        z=np.load(E/f'valley87/{job}_r1/out/{tag}_mid.npy')
        for key in ('upstream','West','Northeast','East','sea'):
            chain=ids(paths[key])
            assert np.all(np.diff(z.ravel()[chain])<0)
            if key in joins:
                bridge=ids(joins[key])
                assert chain[-1]==bridge[0] and z.flat[bridge[-1]]==-230 and np.all(np.diff(z.ravel()[bridge])<0)
        result[tag]=dict(floor=int(mask.sum()),fork=[split,west,ocean],lips={k:float(z.flat[ids(v)[0]]) for k,v in joins.items()})
    with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
        cc=f['cc'];z=f['rebuilt'];wet=f['wet'];stage=float(f['stage'])
        assert np.all(z[cc==1]==stage) and np.all(z[cc==3]==0)
        exits=np.flatnonzero(nd.binary_dilation(cc==1,hood)&~wet&(z<stage))
        assert set(exits)=={f['path24'][0],f['path25'][0]}
        result['R06']={}
        for k in (13,15,18,24,25):
            path=f['path'+str(k)]
            y,x=np.unravel_index(path[-1],z.shape)
            assert (np.diff(z.ravel()[path])<0).all()
            assert (cc[y-1:y+2,x-1:x+2]==(3 if k>=24 else 1)).any()
            result['R06'][str(k)]=len(path)
    save('controls.json',result)

def region(name):
    if name=='R06':
        with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
            z=f['rebuilt'].astype(float)
            t=np.where(f['wet'],np.where(f['cc']==1,1,np.where(f['cc']==3,2,3)),0)
            lines={k:np.array(np.unravel_index(f['path'+str(k)],z.shape)).T for k in (13,15,18,24,25)}
        return z,t,lines,np.array([3400,3600])
    with np.load(E/'erode86/context_r1/out/terrain.npz') as f:
        mask=f['mask'];box=f['origin_yx']
    i,j=np.min(np.argwhere(mask),axis=0)-4
    u,v=np.max(np.argwhere(mask),axis=0)+5
    cut=np.s_[i:u,j:v]
    job,tag=('trial','free') if name=='travel' else ('floor','relief')
    z=np.load(E/f'valley87/{job}_r1/out/{tag}_mid.npy')[cut].copy()
    sil=read(E/'water83/check_r2/out/sils.json')
    origin=box+[i,j]
    t=np.where(mask[cut],0,-1)
    lines={k+1:np.array([sil['Sil '+s][0]])+[760,1200]-origin for k,s in enumerate(('Eterna','Noxa','Inferma','Arctinis'))}
    for k,pt in lines.items():
        assert z[tuple(pt[0])]<-1000
        t[tuple(pt[0])]=k
    return z,t,lines,origin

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
def ends(q):
    root=q.copy()
    for _ in range(24):
        nxt=root[root]
        if np.array_equal(nxt,root):return root
        root=nxt
    raise ValueError("cyclic or incomplete network")
import csv
def layout(name):
    z,t,lines,origin=region(name)
    t=t.astype(int)
    if name=='R06':
        for k,p in lines.items():t[tuple(p.T)]=k
        for side in (t[0],t[-1],t[:,0],t[:,-1]):side[side==0]=9
    z[t<0]=1e8
    c=(np.array(z.shape)-1)/2
    ll,J=affine(origin+c,name!='R06')
    y,x=np.ogrid[:z.shape[0],:z.shape[1]]
    lat=ll[0]+J[0,0]*(y-c[0])+J[0,1]*(x-c[1])
    return z,t,origin,lat,J

def native(z,t,lat,J):
    delta=offset[:,0]*z.shape[1]+offset[:,1]
    q,_=descend(z.ravel(),t.ravel(),delta,*(J@offset.T),lat.ravel())
    return q,ends(q),delta

def masks(name,origin,shape):
    # Historical basin footprints are locators only. Preserve exemptions.
    names=read(rec.parent/'CROSSWALK.json')['names']
    loc=names['P2']['locator']
    y,x=np.indices(shape)+origin[:,None,None]
    if name!='R06':
        x,y=np.rint(2*np.linalg.solve(M[:,:2],np.stack((x-M[0,2],y-M[1,2])).reshape(2,-1))).astype(int).reshape(2,*shape)
    with np.load(R/loc['path']) as f:lab=f[loc['key']][y,x]
    labels={}
    for k in [f'P{i}' for i in range(1,15)]+[f'L{i}' for i in range(1,8)]:
        if k in names and names[k]['locator'].get('path')==loc['path']:
            for n in names[k]['locator']['values']:labels[n]=k
    protected=np.isin(lab,[n for n,k in labels.items() if k in ('P2','P3','P5','P8','P10','P13')])
    return lab,labels,protected

native_controls()
RF=R/'v3_new_world/modeling/intermediates/rf1'
N=E/'net82'
body=np.load(N/'land_r3/out/water.npy',mmap_mode='r')
levels={int(k):v for k,v in read(N/'graph_r2/out/network.json')['levels'].items()}
with np.load(N/'land_r3/out/controls.npz') as f:net=f['net'];water_z=f['levels']
def chart(shape,origin,drawing=False):
    c=(np.array(shape)-1)/2
    ll,J=affine(origin+c,drawing)
    y,x=np.ogrid[:shape[0],:shape[1]]
    lat=ll[0]+J[0,0]*(y-c[0])+J[0,1]*(x-c[1])
    return lat,J
def current(origin,shape):
    y,x=np.ogrid[:shape[0],:shape[1]]
    y=y+origin[0];x=x+origin[1]
    i=np.rint((M[1,0]*x+M[1,1]*y)/2+M[1,2]-760).astype(int)
    j=np.rint((M[0,0]*x+M[0,1]*y)/2+M[0,2]-1200).astype(int)
    assert min(i.min(),j.min())>=0 and i.max()<body.shape[0] and j.max()<body.shape[1]
    return body[i,j],net[i,j],water_z[i,j]
def v13():
    p=RF/'heights_v13_20260920_v3/lp_elev_v13.npy'
    assert digest(p)==read(E/'spill80/history_r1/out/history.json')['v13']['sha']
    return np.load(p,mmap_mode='r')
def frame(shape):
    a=np.zeros(shape,bool)
    a[[0,-1]]=True;a[:,[0,-1]]=True
    return a
def table(name,rows):
    with (out/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
@njit
def minimax(z,start,valid,delta):
    # Exact spill, no slope epsilon. First arrival in increasing pass order.
    h=np.full(z.size,np.inf)
    prev=np.full(z.size,-1,np.int64)
    heap=[(z[start],start)]
    h[start]=z[start];prev[start]=start
    while heap:
        cost,i=heappop(heap)
        for d in delta:
            j=i+d
            if not valid[j] or prev[j]>=0:continue
            h[j]=max(z[j],cost)
            prev[j]=i
            heappush(heap,(h[j],j))
    return h,prev
def path(prev,end):
    seq=[end]
    assert prev[end]>=0
    while prev[seq[-1]]!=seq[-1]:seq.append(prev[seq[-1]])
    return np.array(seq[::-1])
def location(i,shape,origin):
    return (np.array(np.unravel_index(i,shape))+origin).tolist()
def km(seq,shape,origin,drawing=False):
    y,x=np.unravel_index(seq,shape)
    y,x=y+origin[0],x+origin[1]
    if drawing:x,y=2*np.linalg.solve(M[:,:2],np.stack([x,y])-M[:,2,None])
    la,lo=tr.latlon(y,x)
    return np.r_[0.,np.cumsum(metric.gc_km(la[1:],lo[1:],la[:-1],lo[:-1]))]
source=v13()
with np.load(RF/'heights_v13_20260920_v3/lp_elev_v13_aux.npz') as f:base=f['base']
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:mount=f['range_mnt']
with np.load(N/'graph_r2/out/graph.npz') as f:groups=f['group']
actual=np.load(N/'land_r3/out/terrain.npy',mmap_mode='r')
with np.load(RF/'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz') as f:
    p4=np.array(np.where(f['labels']==4670))
z,t,origin,l,j=layout('R06')
_,r,_=native(z,t,l,j)
with np.load(E/'spills91/guard_r1/out/edits.npz') as f:held=np.isin(r,f['held']).reshape(z.shape)
assert held.sum()==9560
def project(p):return np.rint(M[:,:2]@(p[::-1]/2)+M[:,2,None]).astype(int)[::-1]-np.array([[760],[1200]])
protected=np.zeros(body.shape,bool)
protected[tuple(project(np.array(np.where(held))+origin[:,None]))]=True
box=np.array([760,1200])
lat,J=chart(body.shape,box,True)
sinks=body.astype(int)
sinks[frame(body.shape)]=11
q,root,_=native(actual,sinks,lat,J)
pixels=np.unique(np.ravel_multi_index(tuple(project(p4)),body.shape))
assert np.all(sinks.flat[root[pixels]]==1)
# First river group determines the test watershed, never the proposed route.
q0=q.copy()
idx=np.flatnonzero(net)
q0[idx]=idx
first=ends(q0)
watershed=(groups.flat[first]==62).reshape(body.shape)&(body==0)

# A collective watershed with all direct-to-lake paths touching the contact.
kind=groups.flat[first].reshape(body.shape)
dest=sinks.flat[root].reshape(body.shape)
near=nd.binary_dilation(watershed,hood,iterations=2)&(body==0)
keys=np.unique(kind[near])
keys=keys[keys>0]
coast=np.zeros(body.size,bool)
old=np.zeros_like(coast)
old[root[(near&(kind==0)).ravel()]]=True
coast_old=old[root].reshape(body.shape)
fringe=nd.binary_dilation(np.isin(kind,keys)&(body==0),hood,iterations=3)
direct=fringe&(body==0)&(kind==0)&np.isin(dest,[1,6])
coast[root[direct.ravel()]]=True
scope=(np.isin(kind,keys)|((kind==0)&coast[root].reshape(body.shape)))&(body==0)
assert not (scope&nd.binary_dilation(protected,hood)).any()
points=np.array(np.where(scope))
low=points.min(1)-48
high=points.max(1)+49
assert np.all(low>0) and np.all(high<body.shape)
sl=tuple(slice(a,b) for a,b in zip(low,high))
def invert(p):return (2*np.linalg.solve(M[:,:2],(p+box[:,None])[::-1]-M[:,2,None]))[::-1]
def coords(p):return (M[:,:2]@(p[::-1]/2)+M[:,2,None])[::-1]-box[:,None]
def grid(o,shape):return np.indices(shape).reshape(2,-1)+o[:,None]
def pitch(o,shape,drawing):
    c=np.array(shape)//2
    k=np.ravel_multi_index(c,shape)
    return np.array([km(np.array([k,k+i]),shape,o,drawing)[1] for i in (shape[1],1)])

@njit
def head(h,edit,seed,delta,rise):
    # Multi-source minimum admissible head. Outside terrain is never a seed.
    queue=[(0.,np.int64(0))]
    heappop(queue)
    out=h.copy()
    out[edit]=np.inf
    for i in np.flatnonzero(seed):heappush(queue,(h[i],i))
    while queue:
        v,i=heappop(queue)
        if v!=out[i]:continue
        for k,d in enumerate(delta):
            j=i+d
            if not edit[j]:continue
            candidate=max(h[j],v+rise[k])
            if candidate<out[j]:
                out[j]=candidate
                heappush(queue,(candidate,j))
    return out

def connect_surface(h,editable,seeds,spacing,grade):
    anchors=nd.binary_dilation(editable,hood)&seeds
    assert not (frame(h.shape)&(editable|anchors)).any()
    result=head(h.ravel(),editable.ravel(),anchors.ravel(),offset[:,0]*h.shape[1]+offset[:,1],
                grade*np.linalg.norm(offset*spacing,axis=1)).reshape(h.shape)
    if not np.isfinite(result[editable]).all():raise ValueError('disconnected component')
    return result

def shared_relief():
    active=scope[sl]
    shape=active.shape
    v,u=np.rint(invert(grid(low,shape))).astype(int).reshape(2,*shape)
    sp=pitch(box+low,shape,True)
    # Discharge proxy from the full contributing mask, before new uplift.
    a=np.zeros(body.size)
    ids=np.flatnonzero(scope)
    a[ids]=np.prod(sp)
    for i in ids[np.argsort(actual.flat[ids])[::-1]]:a[q[i]]+=a[i]
    trunk=((a.reshape(body.shape)[sl]>=1000)|net[sl]|(body[sl]!=0))
    distance=nd.distance_transform_edt(~trunk,sampling=sp)
    boundary=nd.distance_transform_edt(active,sampling=sp)
    relief=np.maximum(0.,np.where(mount[v,u],source[v,u],base[v,u])-actual[sl])
    # Smooth the load across internal divides, taper only at exterior and trunks.
    width=np.sqrt(1000.)
    load=nd.gaussian_filter(np.where(active,relief,0.),width/sp)
    taper=np.sin(np.pi*.5*np.minimum(1.,np.minimum(distance,boundary)/width))**2
    # Bound additional slopes by local relief measured on the prior.
    span=tuple(2*np.ceil(width/sp).astype(int)+1)
    amplitude=nd.maximum_filter(actual[sl],size=span)-nd.minimum_filter(actual[sl],size=span)
    return np.minimum(load,amplitude*.25)*taper

load=shared_relief()
# The entire outer drainage interface needs working downstream connections.
# Freeze its existing regional descent witnesses, never the inner divides.
rim=scope&nd.binary_dilation(~scope,hood)
witness=rim.ravel().copy()
for i in np.flatnonzero(witness):
    while True:
        i=q[i]
        if witness[i] or not scope.flat[i]:break
        witness[i]=True
witness=witness.reshape(scope.shape)
np.savez_compressed(out/'shared.npz',load=load,origin=low+box)
del first,q0,lat
records=[]
regional={}
def trial(drawing):
    tag='drawing' if drawing else 'native'
    if drawing:
        o=low;shape=tuple(high-low)
    else:
        end=invert(np.stack([low+2,high-3],axis=1))
        o=np.ceil(end[:,0]).astype(int);shape=tuple(np.floor(end[:,1]).astype(int)-o+1)
    start=o+box if drawing else o
    sp=pitch(start,shape,drawing)
    raw=grid(o,shape)
    uv=raw if drawing else coords(raw)
    ij=np.rint(uv).astype(int).reshape(2,*shape)
    y,x=ij
    active=scope[y,x]
    labels=kind[y,x]
    wet=body[y,x]
    ink=net[y,x]&active
    land=active&~ink
    dst=dest[y,x]
    assert not np.any(active&protected[y,x])
    def sample(field):
        return nd.map_coordinates(field,(uv-low[:,None]).reshape(2,*shape),order=1,mode='nearest')
    original=actual[y,x].astype(float)
    h=original.copy()
    # Continuous normalized interpolation of connected river stations.
    # No mixing of adjacent branches from different mapped groups.
    idx=np.flatnonzero(ink)
    stations=uv[:,idx]
    corners=np.floor(stations).astype(int)
    weights=np.zeros(len(idx));total=np.zeros(len(idx))
    for a,b in [(0,0),(0,1),(1,0),(1,1)]:
        pt=corners+np.array([[a],[b]])
        same=(groups[tuple(pt)]==labels.flat[idx])&net[tuple(pt)]
        w=same*np.prod(1-abs(stations-pt),axis=0)
        weights+=w
        total+=w*actual[tuple(pt)]
    assert np.all(weights>0)
    h.flat[idx]=total/weights
    raw_ink=h[ink].copy()
    if not drawing:
        h[land]=sample(actual[sl])[land]
        for k in keys:
            mask=ink&(labels==k)
            targets=np.unique(dst[mask])
            assert len(targets)==1
            h=connect_surface(h,mask,wet==targets[0],sp,.04)
    correction=np.abs(h[ink]-raw_ink)
    # Shared exterior values stay exact. Bank bound applies inside collective domain.
    # Include both banks even when the guide sends one bank to a different
    # river. The halo ends at other mapped streams or protected areas.
    halo=nd.distance_transform_edt(~active,sampling=sp)<=np.sqrt(1000.)
    halo &= ~active & ~net[y,x] & (wet==0) & ~nd.binary_dilation(protected[y,x],hood)
    assert not (frame(shape)&halo).any()
    edit=land|halo
    if drawing:
        halo[:]=False
        edit=land&~witness[y,x]
    if not drawing:
        h[halo]=sample(actual[sl])[halo]
    bank=nd.maximum_filter(np.where(ink|(wet!=0),h,-np.inf),3)
    h[edit]=np.maximum(h[edit],bank[edit]+min(sp)*.10)
    ctrl=wet.astype(int)
    # Direct cells in the first ring are the original comparison population.
    compare=active&((labels>0)|coast_old[y,x])
    ctrl[frame(shape)]=11
    assert not (active&frame(shape)).any()
    ll,jac=chart(shape,start,drawing)
    pix=np.unique(np.ravel_multi_index(tuple((project(p4) if drawing else p4)-o[:,None]),shape))
    test=np.array([[3426,3426],[4228,4223]])
    seeds=np.ravel_multi_index(tuple((project(test) if drawing else test)-o[:,None]),shape)
    shared=sample(load)
    for method in ['budget','shared']:
        target=h.copy()
        if method=='shared':target[edit]+=shared[edit]
        # Transfer the solved elevations across the entire interior including
        # interfluves. Keep the subcell bank and wet constraints separate.
        ref=target.copy()
        if not drawing:
            ref=sample(regional[method])
            target[edit]=np.maximum(ref[edit],bank[edit]+min(sp)*.10)
        surface=connect_surface(target,edit,~edit,sp,.10)
        if drawing:regional[method]=surface
        assert np.array_equal(surface[~(active|halo)],original[~(active|halo)])
        flow,terminal,_=native(surface,ctrl,ll,jac)
        final=ctrl.flat[terminal].reshape(shape)
        near62=active&(labels==62)
        seq=path(flow,seeds[0])[::-1]
        distance=km(seq,shape,start,drawing)
        g=-np.diff(surface.flat[seq])/np.diff(distance)
        for k in keys.tolist()+[0]:
            mask=compare&(labels==k)
            miss=mask&(final!=dst)
            records.append(dict(grid=tag,run=method,group=k,n=int(mask.sum()),miss=int(miss.sum()),
                unresolved=int((miss&np.isin(final,[0,11])).sum()),river=int((mask&ink).sum()),
                ink_miss=int((miss&ink).sum()),ink_leaves=int(np.sum((mask&ink).ravel()&~ink.flat[flow]&(ctrl.flat[flow]==0))),
                pits=int(np.sum(mask.ravel()&(flow==np.arange(flow.size)))),p4=int((final.flat[pix]==1).sum()),
                samples=len(pix),km=distance[-1],low=int((g<.05).sum()),steps=len(g),ink_adjust=correction.max()))
        table('results.csv',records)
        if method=='shared':
            # A transfer is provisional only when the complete original
            # suffix never crosses the modified region or protected ground.
            modified=np.zeros(body.shape,bool)
            changed=active|halo
            modified[y[changed],x[changed]]=True
            forbidden=(modified|protected).ravel().copy()
            skip=q.copy()
            for _ in range(24):
                forbidden|=forbidden[skip]
                if np.array_equal(skip,root):break
                skip=skip[skip]
            transfer=np.where(forbidden.reshape(body.shape)[y,x],0,dst)
            np.savez_compressed(out/(tag+'.npz'),origin=start,scope=active,river=ink,ctl=ctrl,
                labels=labels,expected=dst,joint=surface,original=original,held=protected[y,x],pix=pix,seeds=seeds,
                profile=raw_ink,compare=compare,halo=halo,transfer=shared[active],ref=ref[active],suffix=transfer)
for drawing in [True,False]:trial(drawing)


