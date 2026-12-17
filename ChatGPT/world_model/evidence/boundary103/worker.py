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
# Terminal types: water IDs, protected P2, frame, floor and named approaches.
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
def panels(h,ny,nx,overlap,backwards):
    # Recompute slopes locally on cropped arrays. Duplicate observations
    # in the interior halo must agree exactly. Contract paths to panel exits
    # before stitching. A dry panel edge has no special outlet status.
    Y=np.linspace(0,shape[0],ny+1,dtype=int);X=np.linspace(0,shape[1],nx+1,dtype=int)
    stitched=np.full(h.size,-1,np.int32)
    seen=np.full(h.size,-1,np.int32)
    dup=0
    for a,b in list(np.ndindex(ny,nx))[::(-1 if backwards else 1)]:
        y0,y1=Y[a:a+2];x0,x1=X[b:b+2]
        roi=np.s_[max(0,y0-overlap):min(shape[0],y1+overlap),max(0,x0-overlap):min(shape[1],x1+overlap)]
        tile=h[roi].copy();rows,cols=tile.shape
        start=np.flatnonzero((ctrl[roi]==0)&~frame(tile.shape))
        d=offset[:,0]*cols+offset[:,1]
        qq,_=steppaths(tile.ravel(),start,d,tuple(t[roi].ravel() for t in lengths.values()))
        yy,xx=np.ogrid[:rows,:cols]
        yy=yy+roi[0].start;xx=xx+roi[1].start
        own=(yy>=y0)&(yy<y1)&(xx>=x0)&(xx<x1)
        nativeid=(yy*shape[1]+xx).ravel()
        ix=nativeid[start]
        both=seen[ix]>=0
        assert np.array_equal(seen[ix[both]],nativeid[qq[start[both]]])
        dup+=int(both.sum());seen[ix]=nativeid[qq[start]]
        shell=np.flatnonzero(~own)
        qq[shell]=shell
        subset=np.flatnonzero(own)
        stitched[nativeid[subset]]=nativeid[ends(qq)[subset]]
    assert (stitched>=0).all() and dup>0
    return ends(stitched),seen,dup

def extract(q,h,label):
    # Follow every potential exterior contact until first return, registered
    # river, water or actual stop. Do not snap to another permitted neighbor.
    part=np.arange(h.size,dtype=np.int32)
    part[external.ravel()]=q[external.ravel()]
    hit=ends(part)[interface]
    result=ctrl.flat[hit].copy()
    result[edit.flat[hit]]=31
    result[strokes.flat[hit]]=32
    dest=ends(q)
    initial=np.flatnonzero(edit.ravel()&external.flat[q])
    outcell=q[initial]
    assert np.isin(outcell,interface).all()
    code=ctrl.flat[dest]
    prior=read(E/'audit102/review_r1/out/readback.json')[label]
    assert {str(k):n for k,n in counts(code[ids]).items()}==prior['water']
    assert (code[p4]==1).all() and not np.isin(code[ids],[10,12]).any()
    # Collapse only the exterior part of a route, including any re-entry.
    # Verify the graph uses exactly the same receivers as the open field.
    graph=q.copy()
    graph[interface]=hit
    assert np.array_equal(ends(graph)[ids],dest[ids])
    # Distinguish direct downstream contact with Ertu outlet groups.
    start=q.copy();start[strokeids]=strokeids
    first=ends(start)[ids]
    river=np.where(strokes.flat[first],grp.flat[first],0)
    # Record one representative per true exterior stop with donor counts.
    dry=ids[code[ids]==0]
    sink,n=np.unique(dest[dry],return_counts=True)
    assert not edit.flat[sink].any()
    step=dest[interface]
    assert np.all((hit==interface)|(h.flat[interface]>h.flat[hit]))
    np.savez_compressed(out/(label+'.npz'),contact=interface.astype(np.int32),first=hit,kind=result,
        terminal=step,code=code[interface],height=h.flat[interface],stage=h.flat[hit],donor=initial.astype(np.int32),crossing=outcell,
        stop=sink,starts=n)
    return dict(contacts=counts(result),used=counts(result[np.searchsorted(interface,outcell)]),
        osul=int((code[ids]==8).sum()),water=counts(code[ids]),core_dry=int((code[pop.ravel()]==0).sum()),stops=len(sink),dry=len(dry),
        on_ink=int(n[ink.flat[sink]].sum()),at_guard=int(n[locks.flat[sink]].sum()),river=counts(river),returning=int(edit.flat[hit].sum()))

# Link sparse approach contacts through the existing directed reaches.
# Preserve sampled heights, drawing coordinates, and separate downstream arms.
def project(pts):
    return np.rint(2*np.linalg.solve(M[:,:2],pts[::-1]-M[:,2,None]))[::-1].astype(int)
def graph_for_approaches():
    paths=read(E/'falls84/trace_r1/out/paths.json')
    profiles=read(E/'falls84/grades_r1/out/profiles.json')
    joins=read(E/'split85/rim_r1/out/joins.json')
    sil=read(E/'water83/check_r2/out/sils.json')
    h=replay('base_regional')
    chain={};proof={};rows=[]
    for key in ('upstream','West','sea','Northeast','East','WestFloor','EastFloor','NortheastFloor'):
        pts=np.array(paths[key]).T
        assert (np.abs(np.diff(pts)).max(0)==1).all()
        cells=project(pts)
        idx=np.ravel_multi_index(tuple(cells-org[:,None]),shape)
        if key.endswith('Floor'):
            # The original analytical profile includes extra samples within
            # the terminal. Evaluate it on the drawing's geodesic chainage.
            nativepts=(2*np.linalg.solve(M[:,:2],pts[::-1]-M[:,2,None]))[::-1]
            lat,lon=tr.latlon(*nativepts)
            d=np.r_[0.,np.cumsum(metric.gc_km(lat[1:],lon[1:],lat[:-1],lon[:-1]))]
            profile=np.array(profiles[key])
            assert abs(profile[-1,0]-d[-1])<1e-6
            z=np.interp(d,profile[:,0],profile[:,1])
        else:z=h.flat[idx]
        assert (np.diff(z)<0).all() and len(z)==len(idx)
        if not key.endswith('Floor'):
            assert strokes.flat[idx[:-1]].all()
        chain[key]=(idx,z,pts)
    assert chain['upstream'][0][-1]==chain['West'][0][0]==chain['sea'][0][0]
    assert water.flat[chain['sea'][0][-1]]==6
    allports=np.unique(np.concatenate([chain[k][0] for k in ('upstream','West','East','Northeast','sea')]))
    assert np.array_equal(np.setdiff1d(allports,[chain['sea'][0][-1]]),portids)
    for key,end in zip(('West','Northeast','East'),('Sil Noxa','Sil Inferma','Sil Arctinis')):
        floor_key=key+'Floor'
        assert paths[key][-1]==joins[key][0] and paths[floor_key][0]==joins[key][-1] and (np.abs(np.diff(np.array(joins[key]),axis=0)).max(1)==1).all()
        assert np.array_equal(chain[floor_key][2][:,-1]-np.array([760,1200]),sil[end][0])
        assert chain[key][1][-1]>chain[floor_key][1][0]
        proof[key]=dict(to=end,lip=paths[key][-1],lip_m=float(chain[key][1][-1]),receiver_m=float(chain[floor_key][1][-1]))
    for key,(idx,z,pts) in chain.items():
        # Store explicit vector segments, not a shortcut in the raster.
        for i,j in enumerate(idx):
            rows.append(dict(reach=key,station=i,source_y=int(pts[0,i]),source_x=int(pts[1,i]),
                native=int(j),level_m=float(z[i]),next_station=i+1 if i+1<len(idx) else -1))
    table('stations.csv',rows)
    proof['next']={'upstream':['West','sea'],'West':['WestFloor'],'Northeast':['NortheastFloor'],'East':['EastFloor'],'sea':['marine']}
    proof['contacts']=len(portids);proof['waterfall_crossings']=joins
    save('connections.json',proof)
graph_for_approaches()

@njit
def connect_flats(z,q,walk,d):
    # Multi-source breadth-first distance to a descending edge over equal
    # heights. Preserve all existing strict receivers. Do not enter unknown ink.
    frontier=np.empty(q.size,np.int32)
    n=0
    for i in np.flatnonzero(walk):
        if q[i]!=i:
            for step in d:
                j=i+step
                if walk[j] and q[j]==j and z[j]==z[i]:
                    frontier[n]=i;n+=1;break
    front=0
    while front<n:
        i=frontier[front];front+=1
        for step in d:
            j=i+step
            if walk[j] and q[j]==j and z[j]==z[i]:
                q[j]=i
                frontier[n]=j;n+=1

@njit
def from_targets(h,q,domain,seeds,d):
    # Reverse reachability, crossing each cell once. Existing downhill edges
    # cannot be changed. Only a stopped cell may use an equal neighbor.
    seen=seeds.copy()
    todo=np.empty(q.size,np.int32)
    n=0
    for j in np.flatnonzero(seeds):
        todo[n]=j;n+=1
    i=0
    while i<n:
        j=todo[i];i+=1
        for step in d:
            k=j+step
            if seen[k] or not domain[k]:continue
            if q[k]==j or (q[k]==k and h[k]==h[j]):
                q[k]=j
                seen[k]=True
                todo[n]=k;n+=1
    return n

def extend(label):
    h=replay(label)
    verify_control(h)
    q,_=routes(h)
    with np.load(E/'boundary103/spill_r1/out'/(label+'.npz')) as f:
        sink=f['stop'];status=f['status'];weights=f['starts']
    before=ends(q)
    assert (q[sink]==sink).all()
    unknown=(ink&~strokes&~rim&~face)|frame(shape)|locks|face|rim
    usable=(ctrl==0)&~unknown&~strokes
    oldstep=q.copy()
    connect_flats(h.ravel(),q,usable.ravel(),delta)
    rejected=counts(ctrl.flat[ends(q)[ids]])
    # Compare against the unrestricted flat trial, then restart from the
    # original field. Certify each continuation before using it as a source.
    q=oldstep.copy()
    blocked=np.flatnonzero(unknown)
    seeds=nd.binary_dilation((ctrl==0)&~unknown,hood)&~unknown&(ctrl>0)&~frame(shape)
    it=from_targets(h.ravel(),q,((ctrl==0)&~unknown).ravel(),seeds.ravel(),delta)
    changed=np.flatnonzero(oldstep!=q)
    assert not edit.flat[changed].any()
    assert np.array_equal(h.flat[changed],h.flat[q[changed]])
    after=ends(q)
    assert (ctrl.flat[after[p4]]==1).all()
    r=ctrl.flat[after[ids]]
    assert not np.isin(r,[10,12]).any()
    # Retain edge exposure even on a path that ultimately reaches water.
    masked=q.copy()
    blocked=np.flatnonzero(unknown)
    masked[blocked]=blocked
    checked=ends(masked)[sink]
    connected=(ctrl.flat[checked]>0)&~unknown.flat[checked]
    good=connected&(status==1)
    result=dict(rejected_p2=rejected.get(12,0),rejected_rim=rejected.get(10,0),reached=it,strict=int(weights.sum()),flat_dry=int((r==0).sum()),full=counts(r),
        known=int(weights[connected].sum()),uncontested=int(weights[good].sum()),tied=int(weights[connected&(status==2)].sum()),
        early_unknown=int(weights[unknown.flat[checked]].sum()),ended=counts(np.repeat(ctrl.flat[checked[connected]],weights[connected])))
    assert np.array_equal(before[ids[ctrl.flat[before[ids]]!=0]],after[ids[ctrl.flat[before[ids]]!=0]])
    np.savez_compressed(out/(label+'.npz'),point=changed.astype(np.int32),receiver=q[changed],stop=sink,endpoint=checked,known=connected,uncontested=good)
    return result
reports={}
for label in labels:
    reports[label]=extend(label)
    save('flat.json',reports)






