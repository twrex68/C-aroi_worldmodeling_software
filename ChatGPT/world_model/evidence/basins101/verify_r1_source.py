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

prior96=E/'reaches96'
delta=prior96/'reach_r2/out/same.npz'
assert digest(delta).upper()=='FBF482FA32562F0EE1A6405E6D22042B773138B8AC9FDDE7BF5D9F569184EB08'
with np.load(delta) as f:s.flat[f['idx']]=f['height']
with np.load(prior96/'final_r2/out/network.npz') as f:
    lost=f['source'];available=f['eligible'];oldstop=f['terminal']
assert len(lost)==793 and available.sum()==744
with np.load(N/'graph_r2/out/graph.npz') as f:groups=f['group']
actual=np.load(N/'land_r3/out/terrain.npy',mmap_mode='r')
context=np.load(E/'valley87/floor_r1/out/relief_mid.npy')
bo=np.array([1330,3200])
def to_world(idx):
    return np.array(np.unravel_index(idx,s.shape))+o[:,None]
def source_to_native(pts):
    return np.rint(lift(pts)).astype(int)

au=E/'relief99/audit_r1/out'
layers=E/'saddle100/layers_r1/out'
shared=E/'divide98/wide_r1/out'
with np.load(shared/'input.npz') as f:
    edit=f['edit'];ctrl=f['ctrl'];strokes=f['strokes'];org=f['origin'];pop=f['population']
    locks=f['locks'];p2=f['protected'];water=f['wet'];rim=f['rim'];p4=f['p4'];fixed=f['fixed'];zstage=f['stage'];face=f['face']
shape=edit.shape
def code(k):return np.load(au/(k+'_class.npy'))
def surface(k):
    final=np.load((shared if k=='regional' else E/'relief99/vary_r1/out')/(k+'.npy'))
    assert np.array_equal(final[strokes],fixed) and np.array_equal(final[water>0],zstage)
    before=final.copy()
    before[edit]=np.load(layers/(k+'.npy'))
    return before,final
ref=code('regional')
valid=strokes|np.isin(water,[1,4,6])
# Editable interior, absorbing supported terminals or unsupported exterior.
kind=np.full(shape,99,np.int8)
kind[edit]=0
kind[valid]=ref[valid]
kind[locks|face|rim]=-1
assert (kind[valid]>0).all() and np.array_equal(kind==0,edit)
delta=offset[:,0]*shape[1]+offset[:,1]
def pos(i):return location(i,shape,org)
def point(i):return ','.join(map(str,pos(i)))
def trace(z,start):
    h=z.ravel()
    seq=[int(start)]
    while ctrl.flat[seq[-1]]==0:
        i=seq[-1];nb=i+delta
        y,x=np.array(np.unravel_index(np.r_[i,nb],shape))+org[:,None]
        la,lo=tr.latlon(y,x)
        slopes=(h[i]-h[nb])/metric.gc_km(la[0],lo[0],la[1:],lo[1:])
        if slopes.max()<=0:break
        seq.append(int(nb[slopes.argmax()]))
    return np.array(seq)
def terminal(seq):
    k=int(ctrl.flat[seq[-1]])
    return {21:10,22:10,23:10,24:6,26:25}.get(k,k)
def first(seq,m):
    take=np.flatnonzero(m.ravel()[seq])
    return int(seq[take[0]]) if take.size else -1
def divergence(a,b):
    n=min(len(a),len(b))
    ids=np.flatnonzero(a[:n]!=b[:n])
    return int(a[int(ids[0])-1 if ids.size else n-1])

def basin(c):
    b=c.copy()
    b[c==24]=6
    b[np.isin(c,[21,22,23])]=10
    b[c==26]=25
    return b
def compare(a,b,m):
    usable=m&~np.isin(a,[0,11,12])&~np.isin(b,[0,11,12])
    A=basin(a);B=basin(b)
    changed=usable&(A!=B)
    return dict(n=int(m.sum()),valid=int(usable.sum()),ports=int(((a!=b)&usable).sum()),basins=int(changed.sum()),
        switches=counts(A[changed].astype(int)*100+B[changed]),before=counts(a[m]),after=counts(b[m]))
def boundary(c,m):
    a=basin(c)
    edge=np.zeros_like(m)
    for axis in (0,1):
        d=(a!=np.roll(a,1,axis))&m&np.roll(m,1,axis)
        edge|=d|np.roll(d,-1,axis)
    return edge
def edges(a,b,m):
    valid=m&~np.isin(a,[0,11,12])&~np.isin(b,[0,11,12])
    A=boundary(a,valid);B=boundary(b,valid)
    return dict(first=int(A.sum()),second=int(B.sum()),common=int((A&B).sum()),
        first_near=int((A&nd.binary_dilation(B,hood)).sum()),second_near=int((B&nd.binary_dilation(A,hood)).sum()))


# A directed drainage forest and a minimum-pass hierarchy over its local sinks.
# The union-find parent is separate from the raster receiver so path compression
# never changes a geographic connection.
@njit
def root(parent,i):
    while parent[i]!=i:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i

@njit
def initial(z,free,seed,d,dy,dx,latitude):
    q=np.arange(z.size,dtype=np.int32)
    # Resolve equal-height terraces toward existing downhill steps by distance
    # in hops. An isolated flat becomes a single pit at union time.
    todo=np.empty(z.size,np.int32);end=0
    for i in np.flatnonzero(free):
        high=0.
        for k in range(8):
            j=i+d[k]
            if not (free[j] or seed[j]) or z[j]>=z[i]:continue
            arc=np.sqrt(np.sin(dy[k]/2)**2+np.cos(latitude[i])*np.cos(latitude[j])*np.sin(dx[k]/2)**2)
            slope=(z[i]-z[j])/np.arcsin(arc)
            if slope>high:
                high=slope;q[i]=j
        if q[i]!=i:
            todo[end]=i;end+=1
    front=0
    while front<end:
        i=todo[front];front+=1
        for step in d:
            j=i+step
            if free[j] and q[j]==j and z[j]==z[i]:
                q[j]=i;todo[end]=j;end+=1
    return q

@njit
def join(z,q,free,seed,order,d):
    parent=q.copy()
    # Rows store absorbed minimum, downstream minimum/terminal, the two
    # adjacent pass cells. A downstream minimum may itself spill later.
    log=np.empty((len(order),4),np.int32)
    n=0
    for i in order:
        for step in d:
            j=i+step
            if not (free[j] or seed[j]):continue
            if z[j]>z[i] or (z[j]==z[i] and j>i):continue
            a=root(parent,i);b=root(parent,j)
            if a==b or (seed[a] and seed[b]):continue
            x=i;y=j
            if seed[a] or (not seed[b] and (z[a]<z[b] or (z[a]==z[b] and a<b))):
                a,b=b,a;x,y=y,x
            log[n,0]=a;log[n,1]=b;log[n,2]=x;log[n,3]=y;n+=1
            parent[a]=b
            # Reverse the unique path from the pass down to the old sink.
            while x!=a:
                nxt=q[x];q[x]=y;y=x;x=nxt
            q[a]=y
    return log[:n].copy()

@njit
def raise_profile(z,q,mask,grade):
    # Apply the small numerical separation only AFTER the receiver is fixed.
    done=~mask
    path=np.empty(q.size,np.int32)
    for start in np.flatnonzero(mask):
        i=start;n=0
        while not done[i]:
            if n==q.size:raise ValueError('cycle')
            path[n]=i;n+=1;i=q[i]
        while n:
            n-=1;j=path[n]
            z[j]=max(z[j],z[i]+grade)
            done[j]=True;i=j

@njit
def trunk(q,free,starts):
    selected=np.zeros(q.size,np.bool_)
    for i in starts:
        while free[i] and not selected[i]:
            selected[i]=True;i=q[i]
    return selected

def construct(h,edit,terminals,steps,jac,lat,held=None,prior=None):
    z=h.ravel().copy()
    free=edit.ravel().copy()
    seed=terminals.ravel().copy()
    if held is not None:
        assert not (held&~free).any() and (held|seed)[prior[held]].all()
        raise_profile(z,prior,held,1e-5)
        free[held]=False;seed[held]=True
    q=initial(z,free,seed,steps,*(jac@offset.T),lat.ravel())
    nodes=np.flatnonzero(free|seed).astype(np.int32)
    order=nodes[np.argsort(z[nodes],kind='stable')]
    log=join(z,q,free,seed,order,steps)
    if held is not None:q[held]=prior[held]
    assert terminals.ravel()[ends(q)[edit.ravel()]].all()
    spills=np.maximum(z[log[:,2]],z[log[:,3]])
    depth=spills-z[log[:,0]]
    assert np.all(depth>=0) and np.all(np.diff(spills)>=0)
    raise_profile(z,q,edit.ravel(),1e-5)
    return q,z.reshape(h.shape),log,spills,depth

# Independent tiny minimax oracle, including a flat, nested saddles and
# disconnected protected territory. Recompute spill levels by relaxation.
def tests():
    rng=np.random.default_rng(124)
    checks=[]
    for r in range(14):
        h=rng.integers(2,12,(17,23)).astype(float)
        if r==0:h[:]=4
        if r==1:h[6:11,5:16]=1;h[7:10,6:15]=0;h[7:10,10]=3
        allowed=np.zeros_like(h,bool);allowed[2:-2,2:-2]=True
        allowed[6:9,13]=False
        terminal=np.zeros_like(allowed);terminal[4,1]=terminal[-4,-2]=True
        h[4,1]=0;h[-4,-2]=1
        steps=offset[:,0]*23+offset[:,1]
        q,z,log,heights,dep=construct(h,allowed,terminal,steps,np.eye(2)*.001,np.zeros(h.shape))
        expected=np.where(terminal,h,np.inf)
        for _ in range(h.size):
            nxt=np.where(allowed,np.maximum(h,nd.minimum_filter(expected,3)),expected)
            if np.array_equal(nxt,expected):break
            expected=nxt
        # Recover exact minimax levels by following graph without epsilon.
        x=h.ravel().copy()
        for _ in range(h.size):
            y=np.maximum(x,x[q])
            if np.array_equal(y,x):break
            x=y
        assert np.array_equal(expected[allowed],x[allowed.ravel()])
        assert np.array_equal(z[~allowed],h[~allowed])
        assert np.all(z[allowed]>z.flat[q[allowed.ravel()]])
        checks.append(len(log))
    save('fixtures.json',checks)
tests()

y,x=np.ogrid[:shape[0],:shape[1]]
la,lo=tr.latlon(*np.broadcast_arrays(y+org[0],x+org[1]))
areas=tr.cell_area_km2(la)
lengths={(dy,dx):metric.gc_km(la,lo,np.roll(la,(-dy,-dx),(0,1)),np.roll(lo,(-dy,-dx),(0,1))) for dy,dx in offset}
@njit
def steppaths(h,active,d,dist):
    q=np.arange(h.size,dtype=np.int32);g=np.zeros(h.size)
    for i in active:
        for k in range(8):
            j=i+d[k]
            if h[j]>=h[i]:continue
            v=(h[i]-h[j])/dist[k][i]
            if v>g[i]:
                g[i]=v;q[i]=j
    return q,g
lengths0=tuple(v.ravel() for v in lengths.values())
active=np.flatnonzero(ctrl==0)
def routes(surface):
    q,g=steppaths(surface.ravel(),active,delta,lengths0)
    return q,g.reshape(shape)

# Independent topological readback, without using the union-find tree builder.
@njit
def grade(z,ids,q):
    counts=np.zeros(q.size,np.int32)
    for i in ids:counts[q[i]]+=1
    queue=np.empty(len(ids),np.int32)
    n=0
    for i in ids:
        if not counts[i]:queue[n]=i;n+=1
    j=0
    while j<n:
        i=q[queue[j]];j+=1
        counts[i]-=1
        if counts[i]==0 and q[i]!=i:queue[n]=i;n+=1
    assert n==len(ids)
    for p in range(n-1,-1,-1):
        i=queue[p]
        z[i]=max(z[i],z[q[i]]+1e-5)
    return queue
pilot=E/'basins101/pilot_r1/out'
suite=E/'basins101/suite_r1/out'
with np.load(pilot/'backbone.npz') as f:
    held=f['held'];links=f['link'];receiver=f['receiver']
with np.load(shared/'input.npz') as f:
    former=f['oldlost'];east=f['east'];ports=f['ports'];grp=f['grp']
ids=np.flatnonzero(edit).astype(np.int32)
portids=np.flatnonzero(ports)
oldcontrol=np.load(shared/'regional.npy',mmap_mode='r')
assert len(p4)==2000 and len(former)==793 and len(east)==49
assert p2.sum()==9804 and rim.sum()==312233
# Verify actual approach positions independently of stored receiver labels.
for key in ('upstream','West','Northeast','East','sea'):
    a=np.array(paths[key]).T
    ij=tuple(source_to_native(a)-org[:,None])
    assert (np.diff(oldcontrol[ij])<0).all() and strokes[ij][:-1].all()
    assert np.array_equal(oldcontrol[ij],context[tuple(a-bo[:,None])])
assert paths['West'][0]==paths['sea'][0]==paths['upstream'][-1]
def files(label):
    f=(pilot if label=='base_regional' or label.endswith('s173a20') else suite)/(label+'.npz')
    return f
def readcase(label):
    with np.load(files(label)) as f:
        q=np.arange(edit.size,dtype=np.int32)
        step=f['step'];q[ids]+=step
        assert np.isin(step,delta).all()
        log=f['log'];level=f['level'];depth=f['depth']
    return q,log,level,depth
common=readcase('base_regional')[0]
initial=surface('regional')[0]
# Native links are accepted only after replay down to the registered receiver.
outside=kind==99
target=ctrl.copy();target[edit|locks|face|rim]=12;target[valid]=1
lat,jac=chart(shape,org)
ext,stop,_=native(initial,target,lat,jac)
assert np.array_equal(stop[links],receiver) and valid.flat[receiver].all()
for i in links:
    while not valid.flat[i]:
        j=ext[i]
        assert outside.flat[i] and initial.flat[j]<initial.flat[i]
        i=j
save('interface.json',dict(backbone=len(held),links=len(links),distinct_targets=len(np.unique(receiver))))
def measure(label,baseclass):
    mode,name=label.split('_')
    q,log,level,depth=readcase(label)
    z,_=surface(name)
    h=z.copy()
    order=grade(h.ravel(),ids,q)
    assert np.all(h.flat[ids]>h.flat[q[ids]])
    assert np.array_equal(h[locks],oldcontrol[locks])
    assert np.array_equal(h[water>0],zstage) and np.array_equal(h[strokes],fixed)
    assert np.isin(ends(q)[ids],np.r_[np.flatnonzero(valid),links]).all()
    # Each shared pass is one undirected edge, even when nested spills reverse it.
    x,y=log[:,2],log[:,3]
    assert ((q[x]==y)|(q[y]==x)).all()
    if mode=='shared':
        assert np.array_equal(q[held],common[held])
        z.flat[held]=h.flat[held]
    assert np.array_equal(level,np.maximum(z.flat[x],z.flat[y]))
    assert np.array_equal(depth,level-z.flat[log[:,0]])
    assert (np.diff(level)>=0).all()
    raw,g=routes(h)
    assert not (g[edit]<=0).any()
    raw[portids]=portids
    natural=ctrl.flat[ends(raw)].reshape(shape)
    assert np.array_equal(basin(natural)[strokes],ref[strokes])
    assert np.all(natural[strokes&np.isin(grp,[91,92])]==6)
    crossing=nd.binary_dilation(water==4,hood)&(water==0)&(h<levels[4])
    assert counts(grp[crossing])=={91:1,92:1}
    # Continue from registered streams by actual downhill steps. Preserve
    # typed approaches at the fork, since it has two outgoing branches.
    q[links]=receiver
    q[strokes.ravel()]=raw[strokes.ravel()]
    reached=ctrl.flat[ends(q)].reshape(shape)
    assert not np.isin(reached[edit],[0,10,11,12]).any()
    c=basin(reached)
    m=basin(natural)
    if baseclass is None:baseclass=c
    transition=edit&(c!=baseclass)
    stats=dict(natural_dry=int((edit&(natural==0)).sum()),natural_core=int((pop&(natural==0)).sum()),
        natural_p4=counts(natural.flat[p4]),natural_p2=int((edit&(natural==12)).sum()),natural_rim=int((edit&(natural==10)).sum()),
        natural_diff=int((edit&(m!=c)).sum()),natural_resolved_diff=int((edit&(m!=c)&(m!=0)).sum()),
        natural_former=counts(natural.flat[former]),natural_west_km2=float(areas[(edit|strokes)&(m==25)].sum()),
        P4=counts(c.flat[p4]),former=counts(c.flat[former]),east=counts(c.flat[east]),all_edit=counts(c[edit]),
        core_dry=int((pop&(c==0)).sum()),west_km2=float(areas[(edit|strokes)&(c==25)].sum()),
        old_carrand=counts(c[pop&(ref==1)&(code(name)==0)]),
        changes=counts(baseclass[transition].astype(int)*100+c[transition]),core_changed=int((pop&(baseclass!=c)).sum()),
        links=int(np.isin(q[ids],receiver).sum()))
    save(label+'.json',stats)
    np.save(out/(label+'.npy'),c.astype(np.int8))
    return c
baseclass=measure('base_regional',None)
for name in list(read(au/'metrics.json'))[1:]:
    for mode in ('free','shared'):
        measure(mode+'_'+name,baseclass)


