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
            # A shared receiving cell can lie on the first or last row.
            if j<0 or j>=h.size or not edit[j]:continue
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



archive=E/'shared94/build_r5/out/native.npz'
assert digest(archive).upper()=='6D85C14CBEF74594A3C6FB4B075E94F84ABEF9B108308A1C4B37ABBDB91753FA'
with np.load(archive) as f:
    s=f['joint'];scope=f['scope'];river=f['river'];held=f['held']
    ctl=f['ctl'];pix=f['pix'];seeds=f['seeds'];o=f['origin'];labels=f['labels'];exp=f['expected'];halo=f['halo'];profile=f['profile']
sp=pitch(o,s.shape,False)
lt,jac=chart(s.shape,o)
four=scope&(labels>0)
wet=np.isin(ctl,[1,6])
def counts(a):return {int(k):int(n) for k,n in zip(*np.unique(a,return_counts=True))}

prev=E/'overlap95'
prior=prev/'extend_r2/out'
with np.load(prior/'pre.npz') as f:
    assert digest(prior/'pre.npz').upper()=='333BB86B8B5A71E06490B507AF974CACCE14B3EE99BBE73AA167414534E3E8F9'
    s.flat[f['idx']]=f['height']
    external=np.zeros_like(river)
    external.flat[f['external']]=True
with np.load(prior/'extended.npz') as f:
    assert digest(prior/'extended.npz').upper()=='8E8333574402A1B55B2A427CDAC0836C3F4B9AC14089B54E0BE5A05AFCA56496'
    s.flat[f['idx']]=f['height']
mapped=river|external
def drawing(pts):return (M[:,:2]@(pts[::-1]/2)+M[:,2,None])[::-1]
def lift(pts):return (2*np.linalg.solve(M[:,:2],pts[::-1]-M[:,2,None]))[::-1]
def native_idx(pts):
    return np.ravel_multi_index(tuple(pts-o[:,None]),s.shape)
paths=read(E/'falls84/trace_r1/out/paths.json')
box=np.array([760,1200])
with np.load(E/'water83/outline_r1/out/reference.npz') as f:
    floor=f['floor'];fo=f['origin_yx']
def in_floor(pts):
    y,x=pts-fo[:,None]
    return (y>=0)&(x>=0)&(y<len(floor))&(x<floor.shape[1])&floor[y.clip(0,len(floor)-1),x.clip(0,floor.shape[1]-1)]

def route(a):
    q=np.arange(a.size).reshape(a.shape)
    idx=q.copy()
    best=np.zeros_like(a)
    for dy,dx in offset:
        def shift(b):return np.roll(b,(-dy,-dx),(0,1))
        dist=metric.gc_km(la,lo,shift(la),shift(lo))
        rate=(a-shift(a))/dist
        mask=(rate>best)&(ctl==0)
        q[mask]=shift(idx)[mask];best[mask]=rate[mask]
    dest=q.ravel().copy()
    for _ in range(8192):
        k=dest[dest]
        if np.array_equal(k,dest):break
        dest=k
    else:raise ValueError('loop')
    return q.ravel(),dest,best

from collections import defaultdict
home=E/'reaches96'
run=home/'reach_r2/out'
ext=home/'links_r1/out'
with np.load(run/'graph.npz') as f:
    vertices=f['node'];parents=f['parent'];junction=f['junction'];z=f['height']
    stages=dict(zip(vertices,z))
    controls={k:f[k] for k in ('West','sea','upstream','East','Northeast')}
    assert np.array_equal(controls['West'][0],controls['sea'][0])
    assert np.array_equal(controls['West'][0],controls['upstream'][-1])
    assert all((np.diff(v[:,2])<0).all() for v in controls.values())
rows=list(csv.DictReader((run/'reaches.csv').open()))
incoming=defaultdict(list)
for a in rows:
    start=int(a['src']);b=int(a['dst'])
    assert float(a['head'])==stages[start]
    assert float(a['end'])==stages.get(b,float(a['end']))
    incoming[b].append(start)
assert all(len(incoming[i])>=2 for i in junction)
with np.load(E/'shared94/build_r5/out/drawing.npz') as f:
    old=f['joint']
    assert all(stages[a]>stages.get(b,old.flat[b]) for a,b in zip(vertices,parents))
with np.load(ext/'extensions.npz') as f:
    ids=f['ids'];coord=f['xy'];down=f['parent'];stage=f['height'];tags=f['target']
assert not in_floor(coord.T).any()
def lookup(xs):
    ix=np.argsort(ids)
    return ix[np.searchsorted(ids[ix],xs)]
succ=lookup(down)
assert (ids[succ]==down).all()
end=succ.copy()
for _ in range(20):end=end[end]
assert np.array_equal(end,end[succ])
assert (tags==tags[end]).all()
assert np.all(stage[succ!=np.arange(len(ids))]>stage[succ][succ!=np.arange(len(ids))])
for i in np.unique(end):
    k=tags[i]
    if k in controls:
        assert np.array_equal(coord[i],controls[k][-1,:2]) and stage[i]==controls[k][-1,2]
    else:
        assert body[tuple(coord[i]-box)]==int(k) and stage[i]==levels[int(k)]
# Retain real drawing coordinates for waterfall arms while sampling their
# downstream continuation at sub-native intervals. Keep node identity apart
# from integer map addresses.
xy=lift(coord.T)
fraction=np.linspace(0,1,5)
sub=xy[:,:,None]*(1-fraction)+xy[:,succ,None]*fraction
projected=np.rint(sub).astype(int)
assert np.max(abs(np.diff(projected,axis=2)))<=1
relative=projected-o[:,None,None]
valid=np.all((relative>=0)&(relative<np.array(s.shape)[:,None,None]),axis=0)
assert not np.any(held[tuple(relative[:,valid])])
subheight=stage[:,None]*(1-fraction)+stage[succ,None]*fraction
assert (np.diff(subheight[ids!=down],axis=1)<0).all()
# Identify crossings needing reconciliation with native raster receivers.
addresses=np.ravel_multi_index(tuple(relative[:,valid]),s.shape)
cross=np.unique(addresses[mapped.flat[addresses]])
np.savez_compressed(out/'stations.npz',yx=sub,z=subheight,node=ids,downstream=down)
links=list(csv.DictReader((ext/'links.csv').open()))
start=native_idx(np.array([[int(v[k]) for v in links] for k in ('y','x')]))
join=lookup([int(v['node']) for v in links])
assert (np.rint(drawing(np.array(np.unravel_index(start,s.shape))+o[:,None])).T==coord[join]).all()
# Each attachment replaces the terminal value by its graph station.
# Propagate a minimum trial fall upstream on the existing directed links.
y,x=np.indices(s.shape)+o[:,None,None]
la,lo=tr.latlon(y,x)
for method in ['same','triangle']:
    h=s.copy()
    with np.load(run/(method+'.npz')) as f:h.flat[f['idx']]=f['height']
    assert not ((s!=h)&((ctl!=0)|held)).any()
    q,dest,best=route(h)
    hit=held.ravel().copy();jump=q
    while not np.array_equal(jump,dest):
        hit|=hit[jump];jump=jump[jump]
    hit|=hit[dest]
    assert not hit[scope.ravel()].any()
    final=ctl.flat[dest]
    assert np.all(final[pix]==1)
    assert np.all(final[mapped.ravel()]==exp[mapped])
    assert not np.any(mapped.ravel()&~mapped.flat[q]&(ctl.flat[q]==0))
    dry=np.flatnonzero(scope.ravel()&(final==0))
    terminals,amount=np.unique(dest[dry],return_counts=True)
    assert np.array_equal(terminals,np.sort(start))
    assert np.array_equal(amount,[int(links[i]['n']) for i in np.argsort(start)])
    # For unchanged elevation joins keep the native stop and interpolate
    # downstream from there. Never lower a surveyed water stage.
    profile=h.ravel().copy()
    profile[start]=np.maximum(profile[start],stage[join])
    needed=np.isin(dest,start)
    active=np.flatnonzero(needed&(q!=np.arange(q.size)))
    sort=active[np.argsort(h.flat[active])]
    dist=metric.gc_km(la.flat[sort],lo.flat[sort],la.flat[q[sort]],lo.flat[q[sort]])
    for a,d in zip(sort,dist):
        profile[a]=max(profile[a],profile[q[a]]+.04*d)
    lift=profile-h.ravel()
    assert np.all(profile[sort]>profile[q[sort]]) and np.all(profile[start]>=stage[join])
    assert not np.any((lift>0)&(mapped|held|(ctl!=0)).ravel())
    _,recheck,_=route(profile.reshape(h.shape))
    _,mult=np.unique(recheck[dry],return_counts=True)
    total=int(np.sum(np.isin(recheck[dry],start)))
    steps=profile[start]-stage[join]
    status=dict(four_misses=int(np.sum((final==0)&four.ravel())),unresolved=len(dry),direct=int(np.sum(scope.ravel()&(final!=0))),
        targets={k:sum(int(row['n']) for row in links if row['target']==k) for k in set(tags)},
        unchanged=int(sum(int(row['n']) for row in links if float(row['lift'])<=1e-7)),
        lift_cells=int(np.sum(lift>1e-7)),max_lift=lift.max(),at_scope=int(np.sum((lift>1e-7)&scope.ravel())),max_offset=steps.max(),
        after_raster_still_reaches_stops=total,changed_stop=int(np.sum(recheck[dry]!=dest[dry])),
        mapped_overlap=len(cross),peak_conflict=float(np.max(abs(subheight[valid][mapped.flat[addresses]]-h.flat[addresses[mapped.flat[addresses]]]),initial=0)),
        original_mapped=int(mapped.sum()),junctions=len(junction),nodes=len(ids),edges=int(np.sum(ids!=down)))
    save(method+'.json',status)
    np.savez_compressed(out/(method+'.npz'),id=np.flatnonzero(lift>0),z=profile[lift>0],start=start,join=ids[join],outlet=ids[end[join]],paths=sort,receiver=q[sort])


