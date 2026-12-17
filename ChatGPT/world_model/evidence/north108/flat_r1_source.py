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
    protected=np.isin(lab,[n for n,k in labels.items() if k in ('P3','P5','P8','P10','P13')])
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


def close_rim(h):
    # Reapply basin97 exterior-first rim rule after final grading. Keep the
    # original face as a floor. Neither approaches nor water are editable here.
    assert not (face&(strokes|locks|rim|edit|(water>0))).any()
    ix=np.flatnonzero(face)
    nb=ix[:,None]+delta
    neighbor=np.where((face|rim).ravel()[nb],-np.inf,h.ravel()[nb]).max(1)
    lift=np.maximum(0,neighbor+1.-h.flat[ix])
    h.flat[ix]+=lift
    return int((lift>0).sum()),float(lift.max())
def audit_rim(label,h,a,f):
    n,peak=close_rim(h)
    q0,g=routes(h)
    r=ctrl.flat[ends(q0)].reshape(shape)
    info=dict(face_cells=n,peak=peak,before=f['natural_rim'],after=int((edit&(r==10)).sum()),
        dry=int((edit&(r==0)).sum()),p2=int((edit&(r==12)).sum()),P4=counts(r.flat[p4]),core=int((pop&(r==0)).sum()),
        mismatch=int((edit&(basin(r)!=a)&(r!=0)).sum()))
    save(label+'.json',info)
    assert info['after']==info['p2']==0 and (r.flat[p4]==1).all()
    assert np.array_equal(basin(r)[strokes],ref[strokes])
    assert np.array_equal(h[strokes],fixed) and np.array_equal(h[water>0],zstage)

old=E/'basins101'
with np.load(shared/'input.npz') as f:grp=f['grp'];ports=f['ports']
with np.load(old/'pilot_r1/out/backbone.npz') as f:links=f['link'];targets=f['receiver']
allowed=edit|valid
allowed.flat[links]=True
ids=np.flatnonzero(edit).astype(np.int32)
portids=np.flatnonzero(ports)
strokeids=np.flatnonzero(strokes)
core=pop&edit
baseline=np.load(old/'verify_r1/out/base_regional.npy')
def replay(label):
    mode,name=label.split('_')
    folder='pilot_r1' if name in ('regional','s173a20') else 'suite_r1'
    a=np.load(old/'verify_r1/out'/(label+'.npy'))
    h,_=surface(name)
    q=np.arange(edit.size,dtype=np.int32)
    with np.load(old/folder/'out'/(label+'.npz')) as f:q[ids]+=f['step']
    grade(h.ravel(),ids,q)
    close_rim(h)
    return h

# Domain geometry is independent of solver ownership. Retain all open exits.
# Terminal types: water IDs, former P2 locator, frame, floor and named approaches.
# An approach is only a handoff, never counted as delivery to water.
with np.load(E/'saddle100/layers_r1/out/membership.npz') as data:ink=data['ink']
assert not (edit&(strokes|locks|rim|face|(water>0))).any()
for k in np.unique(water[water>0]):assert (ctrl[water==k]==k).all() or (frame(shape)[water==k]).any()
adjacent=nd.binary_dilation(edit,hood)&~edit
ordinary=(ctrl==0)&~strokes
external=~edit&ordinary
interface=np.flatnonzero(adjacent&external)
labels=list(read(E/'audit102/review_r1/out/readback.json'))
def verify_control(h):
    assert np.array_equal(h[strokes],fixed) and np.array_equal(h[water>0],zstage)
    assert counts(grp[(water==0)&nd.binary_dilation(water==4,hood)&(h<levels[4])])=={91:1,92:1}

# The physical sample and all height requests stay fixed as the solve boundary moves.
D=E/'domain104'
pad=136
origin=org-pad
size=tuple(np.array(shape)+2*pad)
crop=np.s_[pad:-pad,pad:-pad]
def expand(a):
    return np.pad(a,pad)
def lift_index(a):
    return (a//shape[1]+pad)*size[1]+a%shape[1]+pad
sample=lift_index(ids)
guards=lift_index(p4)
old_edit=expand(edit)
old_stroke=expand(strokes)
former=expand(locks);protected=np.zeros(size,bool)
wall=expand(face)
floor=expand(rim)
actual=np.load(N/'land_r3/out/terrain.npy',mmap_mode='r')
with np.load(D/'links_r1/out/links.npz') as f:
    verified=np.zeros_like(net);verified.flat[f['from_id']]=f['verified']
    destination=np.zeros(net.shape,np.int16);destination.flat[f['from_id']]=f['dest']
    assert np.all(water_z.flat[f['from_id']]>water_z.flat[f['to_id']])
prior=np.empty(size,float);wet=np.empty(size,np.int16);new=np.zeros(size,np.int16)
unknown=np.zeros(size,bool)
for l in range(0,size[0],256):
    r=min(l+256,size[0]);y,x=np.ogrid[l:r,:size[1]]
    y=y+origin[0];x=x+origin[1]
    i=np.rint((M[1,0]*x+M[1,1]*y)/2+M[1,2]-760).astype(int)
    j=np.rint((M[0,0]*x+M[0,1]*y)/2+M[0,2]-1200).astype(int)
    assert min(i.min(),j.min())>=0 and i.max()<len(net) and j.max()<net.shape[1]
    prior[l:r]=actual[i,j]
    wet[l:r]=body[i,j]
    new[l:r]=np.where(verified[i,j],destination[i,j],0)
    unknown[l:r]=net[i,j]&~verified[i,j]
    take=verified[i,j]
    assert np.array_equal(prior[l:r][take],water_z[i,j][take])
assert np.array_equal(np.where(wet[crop]==9,0,wet[crop]),water)
wet[crop]=water
unknown|=wet==9
unknown[old_stroke|floor|wall]=False
new[old_stroke|floor|wall|protected]=0
prior[crop]=np.load(shared/'regional.npy')
verify_control(prior[crop])
assert not (old_edit&((wet>0)|(new>0)|unknown|protected)).any()
spacing=pitch(np.array([1410,3570]),(4340,2330),False)
seeds=old_stroke|(new>0)|((wet>0)&(wet!=9))
land=~(seeds|unknown|wall|floor|protected)
bank=nd.maximum_filter(np.where(seeds,prior,-np.inf),3)+.10*min(spacing)
control=wet.copy()
control[new>0]=new[new>0]
control[unknown]=13
control[floor]=10
assert not (control==12).any()
control[crop][ports>0]=ports[ports>0]
control[frame(size)]=11
active=np.flatnonzero(control==0)
ds=offset[:,0]*size[1]+offset[:,1]
yy,xx=np.ogrid[:size[0],:size[1]]
margin=np.minimum(np.minimum(yy,size[0]-1-yy),np.minimum(xx,size[1]-1-xx))-pad
lat,lon=tr.latlon(*np.broadcast_arrays(yy+origin[0],xx+origin[1]))
lengths=tuple(metric.gc_km(lat,lon,np.roll(lat,(-dy,-dx),(0,1)),np.roll(lon,(-dy,-dx),(0,1))).ravel() for dy,dx in offset)
del lat,lon



cases=["s461a20","s461a5","s173a20","s173a5","s307a20","s307a5"]
# The full terrain footprint of domain104. Open edges may receive flow in
# readback, but cannot supply a fictitious base level to the constructor.
S=E/'shift105';J=E/'join106'
start=np.array([1140,750]);whole=(5870,6250)
begin=origin-start
box=tuple(slice(a,a+b) for a,b in zip(begin,size))
def at(a):return (a//size[1]+begin[0])*whole[1]+a%size[1]+begin[1]
allids=at(sample)
step=offset[:,0]*whole[1]+offset[:,1]
rise=.04*np.linalg.norm(offset*spacing,axis=1)
orig=np.empty(whole,float);kind=np.empty(whole,np.int16)
for y0 in range(0,whole[0],256):
    y1=min(y0+256,whole[0])
    y,x=np.ogrid[y0:y1,:whole[1]];y=y+start[0];x=x+start[1]
    i=np.rint((M[1,0]*x+M[1,1]*y)/2+M[1,2]-760).astype(int)
    j=np.rint((M[0,0]*x+M[0,1]*y)/2+M[0,2]-1200).astype(int)
    assert i.min()>=0 and j.min()>=0 and i.max()<len(net) and j.max()<net.shape[1]
    orig[y0:y1]=actual[i,j]
    kind[y0:y1]=np.where(verified[i,j],destination[i,j],np.where((body[i,j]==9)|net[i,j],13,body[i,j]))
assert np.isfinite(orig).all()
orig[box]=prior
kind[box]=control
# The former observation frame is now internal. Restore its actual labels.
edge=frame(size)
kind[box][edge]=np.where(unknown,13,np.maximum(new,wet))[edge]
outer=frame(whole)
kind[outer]=11
seed=(kind>0)&(kind<10)
seed[box]=seeds
eligible=(kind==0)&~outer
eligible[box]=land
assert not (eligible&seed).any()
req=np.maximum(orig,nd.maximum_filter(np.where(seed,orig,-np.inf),3)+.10*min(spacing))
req[~eligible]=orig[~eligible]
outerland=eligible.copy()
outerland[box]=False
def extremes(a):
    return [float(a.min()),float(a.max())] if a.size else []

# Relax only paths admitted by the exterior contour and internal channel
# seeds. Every label must derive from an actual receiving path.
@njit
def relax(h,z,indices,can,side,valid,d,rise):
    heap=[(0.,np.int64(0))]
    heappop(heap)
    n=0
    for i in indices:
        best=z[i]
        for k in range(8):
            j=i+d[k]
            if valid[j]:
                best=min(best,max(h[i],z[j]+rise[k]))
        if best<z[i]:
            z[i]=best;n+=1;heappush(heap,(best,i))
    while heap:
        cost,i=heappop(heap)
        if cost!=z[i]:continue
        for k in range(8):
            j=i+d[k]
            if can[j] and side[i]==side[j]:
                candidate=max(h[j],cost+rise[k])
                if candidate<z[j]:
                    z[j]=candidate;n+=1;heappush(heap,(candidate,j))
    return n

@njit
def residual(h,z,can,valid,d,rise):
    bad=0;deferred=0
    for i in range(h.size):
        if not can[i]:continue
        best=np.inf
        for k in range(8):
            j=i+d[k]
            if valid[j]:best=min(best,max(h[i],z[j]+rise[k]))
        if not np.isfinite(z[i]):deferred+=1
        if z[i]!=best:bad+=1
    return bad,deferred

with np.load(J/'outer_r1/out/outer.npz') as f:indices=f['idx'];values=f['value']
adj=nd.binary_dilation(seed,hood)
def coupled(h,can,width):
    side=np.zeros(whole,bool);side[box]=margin>=4-width
    z=h.copy();z.flat[indices]=values
    z[box][can[box]]=np.inf
    valid=can|seed
    border=nd.binary_dilation(side,hood)^nd.binary_erosion(side,hood)
    # The pre-solved exterior is a valid upper bound. Inside the fixed box
    # start from scratch on both sides of each shifted join.
    init=adj.copy();init[outerland]=False
    inside=np.flatnonzero(can&side&(border|init))
    outside=np.flatnonzero(can&~side&(border|init|(nd.binary_dilation(~outerland,hood)&outerland)))
    ring=np.flatnonzero(can&border)
    # Restore every inlet on the inner edge of the pre-solved exterior.
    cut=frame(size)
    fringe=np.zeros(whole,bool);fringe[box]=cut
    outside=np.union1d(outside,np.flatnonzero(fringe&can))
    def sweep(idx):
        return int(relax(h.ravel(),z.ravel(),idx,can.ravel(),side.ravel(),valid.ravel(),step,rise))
    history=[sweep(outside),sweep(inside)]
    while history[-1] or len(history)==2:
        history.append(sweep(ring))
    bad,missing=residual(h.ravel(),z.ravel(),can.ravel(),valid.ravel(),step,rise)
    assert not bad,(bad,missing)
    z[~np.isfinite(z)]=h[~np.isfinite(z)]
    close_rim(z[box][crop])
    return z,dict(relaxations=history,unseeded=int(missing),residual=int(bad))

# Read back strict descent on the joined raster. The legacy observation edge
# and all external ordinary cells participate like any other land cell.
exterior=(kind==0)
exterior[box]=edge&(kind[box]==0)
ext=np.flatnonzero(exterior)
ey,ex=np.unravel_index(ext,whole)
ey+=start[0];ex+=start[1]
ela,elo=tr.latlon(ey,ex)
extlen=tuple(metric.gc_km(ela,elo,*tr.latlon(ey+dy,ex+dx)) for dy,dx in offset)
del ey,ex,ela,elo
@njit
def joinq(local,sz,begin,width,ext,dist,d,z):
    q=np.arange(z.size,dtype=np.int32)
    for i in range(local.size):
        j=local[i]
        if i!=j:
            ii=(i//sz+begin[0])*width+i%sz+begin[1]
            q[ii]=(j//sz+begin[0])*width+j%sz+begin[1]
    for k in range(len(ext)):
        i=ext[k];best=0.
        for t in range(8):
            j=i+d[t];s=(z[i]-z[j])/dist[t][k]
            if s>best:best=s;q[i]=j
    return q
@njit
def certify_walk(q,z):
    root=np.full(q.size,-1,np.int32)
    for i in range(q.size):
        j=i
        while root[j]<0 and q[j]!=j:
            assert z[j]>z[q[j]]
            j=q[j]
        if root[j]<0:root[j]=j
        target=root[j]
        j=i
        while root[j]<0:
            root[j]=target;j=q[j]
    return root
def code_counts(x):
    return dict(dry=int((x==0).sum()),edge=int((x==11).sum()),blocked=int(np.isin(x,[10,12,13]).sum()))
def index_paths(z):
    local,_=steppaths(z[box].ravel(),active,ds,lengths)
    q=joinq(local,size[1],begin,whole[1],ext,extlen,step,z.ravel())
    return q,certify_walk(q,z.ravel())

K=E/'open107/open_r1/out'
def reconstruct(name):
    west=name in ('s461a20','s461a5','s173a20')
    path=S/('west_r1' if west else 'east_r1')/'out'
    job=J/('first_r1' if west else 'second_r1')/'out'
    old=np.load(path/(name+'.npy'))
    z=req.copy();z.flat[indices]=values
    z[box]=old
    with np.load(job/(name+'.npz')) as f:z.flat[f['index']]=f['height']
    assert hashlib.sha256(memoryview(z)).hexdigest()==read(job/'trials.json')[name]['128']['sha']
    with np.load(K/(name+'.npz')) as f:
        z[box].flat[f['index']]=f['height']
        current=f['codes']
    verify_control(z[box][crop])
    assert np.array_equal(z[seed],orig[seed])
    return old,z,path,current
def xy(i):return np.array(divmod(int(i),whole[1]))+start
def draw(i):return tuple(np.rint(M@np.r_[xy(i)[::-1]/2,1]).astype(int)[::-1]-[760,1200])
def textxy(i):return ' '.join(map(str,xy(i)))

"""Conservative routing of exact flats on an already directed regional raster."""
from heapq import heappush, heappop
import numpy as np


def route_flats(height, receiver, outlets, forbidden, distance):
    """Return a new receiver vector, certified terminal IDs and counts.

    Inputs use row-major native indices. Outlets are stable positive system
    IDs on approved absorbing contacts only. Mask untrusted contacts, the
    working perimeter and protected catchments as forbidden. Width and height
    must include a one-cell forbidden perimeter. distance(i,j) gives physical
    neighbor distance. No existing descent or elevation is modified.
    """
    if height.ndim != 2 or min(height.shape) < 3:
        raise ValueError("expected a two-dimensional raster with a guard ring")
    h = height.ravel()
    q = receiver.ravel().copy()
    labels = outlets.ravel()
    locked = forbidden.ravel()
    if any(a.size != h.size for a in (q, labels, locked)):
        raise ValueError("unaligned controls")
    if locked.dtype != bool or not np.issubdtype(q.dtype, np.integer):
        raise TypeError("boolean forbidden mask and integer receivers required")
    if q.min() < 0 or q.max() >= len(q) or not np.isfinite(h).all():
        raise ValueError("invalid height or receiver")
    width = height.shape[1]
    mask = locked.reshape(height.shape)
    if not (mask[[0,-1]].all() and mask[:,[0,-1]].all()):
        raise ValueError("exposed perimeter")
    ids = np.arange(q.size, dtype=q.dtype)
    stop = q == ids
    if np.any((labels > 0) & (~stop | locked)):
        raise ValueError("unverified outlet")
    # Test the full strict path, including entry into a forbidden pixel.
    root = q.copy()
    root[locked] = ids[locked]
    for a in range(0, len(q), 500000):
        sl = slice(a, a + 500000)
        i, j = ids[sl], root[sl]
        if np.any((i != j) & ((h[j] >= h[i]) |
                  (np.abs(j//width-i//width) > 1) | (np.abs(j%width-i%width) > 1))):
            raise ValueError("receiver must be adjacent and strictly downhill")
    for _ in range(len(q).bit_length()+1):
        nxt = root[root]
        if np.array_equal(nxt, root):
            break
        root = nxt
    else:
        raise ValueError("cycle in input")
    unresolved = stop & ~locked & (labels == 0)
    waiting = np.flatnonzero(unresolved)
    offsets = (-width-1,-width,-width+1,-1,1,width-1,width,width+1)
    solved = {}
    counts = dict(stops=len(waiting), connected=0, competing=0, isolated=0)
    for start in waiting[np.argsort(h[waiting],kind="stable")]:
        if not unresolved[start]:
            continue
        unresolved[start] = False
        cells = [int(start)]
        exits = {}
        for i in cells:
            for d in offsets:
                j = i+d
                if locked[j] or h[i] != h[j]:
                    continue
                if unresolved[j]:
                    unresolved[j] = False
                    cells.append(j)
                elif not stop[j] or labels[j] > 0:
                    terminal = solved.get(root[j], root[j])
                    if labels[terminal] > 0:
                        exits[j] = terminal
        if not exits:
            counts['isolated'] += len(cells)
            continue
        if len({labels[r] for r in exits.values()}) != 1:
            counts['competing'] += len(cells)
            continue
        # Rank from safe exits in physical distance. An exact tie breaks
        # by terminal and native cell ID within a single receiving system.
        pending = set(cells)
        heap = []
        def offer(j, cost, terminal):
            for d in offsets:
                i = j+d
                if i in pending:
                    step = float(distance(i,j))
                    if not np.isfinite(step) or step <= 0:
                        raise ValueError("nonpositive step")
                    heappush(heap, (cost+step, int(terminal), i, j))
        for j, terminal in exits.items():
            offer(j, 0., terminal)
        while heap:
            cost, terminal, i, j = heappop(heap)
            if i in pending:
                pending.remove(i)
                q[i] = j
                solved[i] = terminal
                offer(i, cost, terminal)
        if pending:
            raise RuntimeError("flat component disconnected")
        counts['connected'] += len(cells)
    for i,t in solved.items():
        root[i] = t
    return q, root[root], counts

# Independent tests use only supplied heights and certified receiving codes.
def flat_tests():
    h=np.full((7,9),10.)
    h[3,1:7]=4;h[3,7]=3
    q=np.arange(h.size);q[33]=34
    kind=np.zeros_like(q);kind[34]=1
    locked=np.ones_like(h,bool);locked[3,1:8]=False
    def run():
        return route_flats(h,q,kind,locked,lambda i,j:1)
    a,r,c=run()
    assert (r[28:35]==34).all() and c['connected']==5 and a[33]==34
    locked[3,6]=True
    assert run()[2]['connected']==0
    locked[3,6]=False
    h[3,1]=3;q[29]=28;kind[28]=4
    assert run()[2]['competing']==3 and np.array_equal(q,run()[0])
    kind[28]=1
    assert run()[2]['connected']==3
    # Two plateaus in sequence. The lower must be validated first.
    kind[28]=0;h[3,1:4]=7;q[29]=29;q[30]=31
    a,r,c=run()
    assert (r[28:35]==34).all() and c['connected']==4
    locked[3,5]=True
    assert run()[2]['connected']==0
    locked[3,5]=False;h[3,2]=6.99999
    assert run()[1][28]==28
    try:
        q[28]=34;run()
    except ValueError:pass
    else:raise AssertionError('long step accepted')
    save('fixtures.json',dict(single=True,forbidden=True,competing=True,common=True,chain=True,blocked_chain=True,unequal=True,long_step=True))
flat_tests()
def cost(i,j):
    return lengths[int(np.flatnonzero(ds==j-i)[0])][i]
def test(z,q,ctrls,locks,dist,starts):
    locked=locks.copy()
    approved=np.where(~locked,ctrls,0).astype(np.int16)
    q2,certified,stats=route_flats(z,q,approved,locked,dist)
    changed=np.flatnonzero(q2!=q)
    assert np.array_equal(z.flat[changed],z.flat[q2[changed]])
    assert not locked.flat[changed].any() and (q[changed]==changed).all()
    root=ends(q2)
    assert (approved.flat[root[changed]]>0).all()
    assert np.array_equal(certified[changed],root[changed])
    before=ends(q)[starts];after=root[starts]
    resolved=approved.flat[before]>0
    assert np.array_equal(before[resolved],after[resolved])
    stats.update(remaining=int((approved.flat[after]==0).sum()),new=int(((~resolved)&(approved.flat[after]>0)).sum()),changed=len(changed))
    return stats,q2,root

stats={}
for name in cases:
    old,z,path,c=reconstruct(name)
    q,root=index_paths(z)
    assert np.array_equal(kind.flat[root[allids]],c)
    # No P2 restriction. The floor, unsupported contacts and outer edge
    # cannot certify a connection. Approved lips are distinct from floor cells.
    locked=np.isin(kind,[10,11,13])
    def distance(i,j):
        lat,lon=tr.latlon(*np.array([xy(i),xy(j)]).T)
        return float(metric.gc_km(lat[0],lon[0],lat[1],lon[1]))
    current,q2,r=test(z,q,kind,locked,distance,allids)
    assert np.array_equal(q,q2) and np.array_equal(root,r)
    assert not current['remaining'] and (kind.flat[r[at(guards)]]==1).all()
    del q,q2,r,root,z
    # Regression fixture only. Preserve the old blocked region as an
    # exclusion test. Do not copy the historical lock into current terrain.
    with np.load(shared/'input.npz') as f:historic=expand(f['ctrl']==12)
    hist=control.copy();hist[historic]=12
    q,_=steppaths(old.ravel(),np.flatnonzero(hist==0),ds,lengths)
    ban=np.isin(hist,[10,11,12,13])|former
    challenge,q2,r=test(old,q,hist,ban,cost,sample)
    assert (hist.flat[r[guards]]==1).all()
    assert not np.isin(hist.flat[r[sample]],[10,12,13]).any()
    assert np.array_equal(hist.flat[r]==12,hist.flat[ends(q)]==12)
    stats[name]=dict(live=current,archive=challenge)
    save('results.json',stats)
    del q,q2,r

