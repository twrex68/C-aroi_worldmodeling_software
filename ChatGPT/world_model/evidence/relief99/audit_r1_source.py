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

# Independent full geodesic readback. No receiver assignments from constructor.
run=E/'divide98/wide_r1/out'
with np.load(run/'input.npz') as f:
    ctrl=f['ctrl'];edit=f['edit'];grp=f['grp'];strokes=f['strokes'];keep=f['keep'];org=f['origin'];pop=f['population']
    locks=f['locks'];protected=f['protected'];ports=f['ports'];water=f['wet'];rim=f['rim']
    unresolved=f['oldlost'];east=f['east'];p4=f['p4'];stagev=f['stage'];fixed=f['fixed']
    face=f['face'];original=f['original']
shape=pop.shape
assert np.array_equal(np.flatnonzero(pop),np.ravel_multi_index(tuple(to_world(np.flatnonzero(scope))-org[:,None]),shape))
assert np.array_equal(unresolved,np.ravel_multi_index(tuple(to_world(lost)-org[:,None]),shape))
assert len(east)==49 and len(unresolved)==793 and len(p4)==2000
y,x=np.ogrid[:shape[0],:shape[1]]
la,lo=tr.latlon(*np.broadcast_arrays(y+org[0],x+org[1]))
areas=tr.cell_area_km2(la)
lengths={(dy,dx):metric.gc_km(la,lo,np.roll(la,(-dy,-dx),(0,1)),np.roll(lo,(-dy,-dx),(0,1))) for dy,dx in offset}
def routes(surface):
    q=np.arange(surface.size).reshape(shape)
    idx=q.copy()
    best=np.zeros(shape)
    for dy,dx in offset:
        def shift(b):return np.roll(b,(-dy,-dx),(0,1))
        km0=lengths[dy,dx]
        grade=(surface-shift(surface))/km0
        mask=(grade>best)&np.isin(ctrl,[0,21,22,23,24,25,26])
        q[mask]=shift(idx)[mask];best[mask]=grade[mask]
    return q.ravel(),best
def verify(name):
    h=np.load((run if name=='regional' else E/'relief99/vary_r1/out')/(name+'.npy'))
    assert np.isfinite(h).all()
    assert np.array_equal(h[water>0],stagev) and np.array_equal(h[strokes],fixed)
    assert np.array_equal(h[tuple(to_world(np.flatnonzero(held))-org[:,None])],s[held])
    for k in np.unique(water[water>0]):assert np.all(h[water==k]==levels[k])
    assert np.array_equal(h[cut][held],s[held])
    crossing=nd.binary_dilation(water==4,hood)&(water==0)&(h<levels[4])
    assert counts(grp[crossing])=={91:1,92:1}
    for k in ('upstream','West','Northeast','East','sea'):
        a=np.array(paths[k]).T
        ids=tuple(source_to_native(a)-org[:,None])
        assert np.all(np.diff(h[ids])<0)
        assert np.array_equal(h[ids],context[tuple(a-bo[:,None])])
    q,grade=routes(h)
    raw=ctrl.flat[ends(q)]
    p=q.copy();ids=np.flatnonzero(ports);p[ids]=ids
    dest=ends(p)
    code=ctrl.flat[dest]
    failures=[];info=dict(failures=failures)
    for label,mask in [('old',unresolved),('east',east),('P4',p4),('sample',np.flatnonzero(pop)),('edited',np.flatnonzero(edit)),('river',np.flatnonzero(strokes))]:
        info[label]=dict(network=counts(code[mask]),surface=counts(raw[mask]))
    if not (not np.isin(code[unresolved],[0,10,11,12]).any()): failures.append('assert not np.isin(code[unresolved],[0,10,11,12]).any()')
    if not (np.all(code[p4]==1)): failures.append('assert np.all(code[p4]==1)')
    if not (not (code[pop.ravel()]==12).any()): failures.append('assert not (code[pop.ravel()]==12).any()')
    if not (not np.any((code.reshape(shape)==10)&pop&~face)): failures.append('assert not np.any((code.reshape(shape)==10)&pop&~face)')
    if not (not np.any((code.reshape(shape)==10)&edit)): failures.append('assert not np.any((code.reshape(shape)==10)&edit)')
    assert np.all(code[crossing.ravel()]==6)
    assert not np.any(strokes.ravel()&(ports.ravel()==0)&~strokes.flat[p]&(water.flat[p]==0))
    assert np.all(code[(strokes&np.isin(grp,[91,92])).ravel()]==6)
    info['land_grade']=np.percentile(grade[pop&~strokes],[50,90,99,100]).tolist()
    info['rim_ink']=counts(grp[face&keep])
    info['rim_population']=int((pop&face).sum())
    info['internal_pits']=int(np.sum(edit&(grade<=0)))
    info['outside_pits']=len(np.unique(dest[(code==0)&edit.ravel()]))
    info['outside_stops_in_edit']=int(edit.ravel()[np.unique(dest[(code==0)&edit.ravel()])].sum())
    info['total']=int(strokes.sum())
    info['breach']=int((code[edit.ravel()]==12).sum())
    info['p2_raw']=int((raw[edit.ravel()]==12).sum())
    for label,mask in [('prior',original),('extended',edit)]:
        fail=dest[mask.ravel()&(code==0)]
        info[label+'_stops']=dict(total=len(fail),unique=len(np.unique(fail)),groups=counts(grp.flat[fail]),locked=int(locks.flat[fail].sum()),
            hot=[list(location(i,shape,org))+[int(n)] for i,n in sorted(counts(fail).items(),key=lambda p:-p[1])[:10]])
    info['fork_km2']=float(areas[(edit|strokes)&np.isin(code.reshape(shape),[25,26])].sum())
    info['core_dry']=int((code[pop.ravel()]==0).sum())
    info['raw_fork_km2']=float(areas[(edit|strokes)&np.isin(raw.reshape(shape),[25,26])].sum())
    save(name+'.json',info)
    rows=[]
    for i in unresolved:
        seq=path(p,i)[::-1]
        assert np.all(np.diff(h.flat[seq])<0)
        rows.append(dict(native=int(i),y=location(i,shape,org)[0],x=location(i,shape,org)[1],east=int(i in east),
            terminal=int(code[i]),terrain_alone=int(raw[i]),receiver=int(dest[i]),start_m=h.flat[i],end_m=h.flat[dest[i]],steps=len(seq)-1))
    table(name+'.csv',rows)
    return code.reshape(shape).astype(np.int8)
cut=tuple(slice(t,t+n) for t,n in zip(o-org,s.shape))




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


from scipy.optimize import brentq
F=E/'falls84'
falls=read(F/'verify_r2/out/checks.json')
slopes=np.array([(falls[k]['start']-falls[k]['end'])/(1000*falls[k]['length_km']) for k in ['West','sea']])
Q=np.geomspace(1,5000,41)
Q=np.unique(np.r_[Q,5,10,25,50,100,250,500,1000,2000,5000])
# Steady trapezoidal section, SI. Energy plane above the sea branch inlet.
def rating(y,B,n,S):
    area=y*(B+2*y)
    R=area/(B+2*y*np.sqrt(5))
    v=R**(2/3)*np.sqrt(S)/n
    return area*v,y+v*v/(2*9.81)
def solve(width,rough,offset,slope):
    def branch(e,i):
        h=e-(offset if i==0 else 0.)
        if h<=0:return (0.,0.)
        f=lambda y:rating(y,width[i],rough[i],slope[i])
        y=brentq(lambda y:f(y)[1]-h,0,h)
        return f(y)[0],y
    def arms(e):return [branch(e,i) for i in range(2)]
    def total(e):return sum(q for q,y in arms(e))
    threshold=total(max(0.,offset))
    for q in Q:
        e=brentq(lambda h:total(h)-q,min(0.,offset),100)
        (w,y),(s,u)=arms(e)
        assert abs(w+s-q)<1.e-7 and ((w>0 and s>0)==(q>threshold))
        yield [offset,q,e,w,s,w/q,y,u,threshold]


# Native cell areas give relative runoff under spatially uniform supply.
# Keep hydraulic assumptions unchanged across relief cases.
def metrics(a,b,m):
    ok=m&~np.isin(a,[0,11,12])&~np.isin(b,[0,11,12])
    one=ok&(a!=25)&(b!=25)
    change=(a!=b)
    ab=boundary(a,one);bb=boundary(b,one)
    return dict(common=int(ok.sum()),single=int(one.sum()),single_change=int((change&one).sum()),
        fork_change=int((change&ok&~one).sum()),unresolved=int((m&~ok).sum()),
        divide=int(ab.sum()),other=int(bb.sum()),same=int((ab&bb).sum()),
        near=int((ab&nd.binary_dilation(bb,hood)).sum()),reverse=int((bb&nd.binary_dilation(ab,hood)).sum()),
        transfers=counts(a[change&one].astype(int)*100+b[change&one]))
scenarios=['regional']+list(read(E/'relief99/vary_r1/out/perturbations.json'))
assert len(scenarios)==7
summary={};flow=[]
for label in scenarios:
    code=verify(label)
    audit=read(out/(label+'.json'))
    if label=='regional':
        assert np.array_equal(code,np.load(E/'divide98/verify_r1/out/regional_labels.npy'))
        start=audit['fork_km2']
        basecode=basin(code)
    b=basin(code)
    ratio=audit['fork_km2']/start
    summary[label]=dict(ratio=ratio,core=metrics(basecode,b,pop),wide=metrics(basecode,b,edit),
        dry=audit['core_dry'],external=audit['extended_stops']['total'],p2=audit['breach'],raw=audit['p2_raw'],pits=audit['internal_pits'])
    np.save(out/(label+'_class.npy'),b)
    save('metrics.json',summary)
    Q=np.array([10.,100.,1000.])*ratio
    for k,(d,q,head,west,sea,f,_,__,threshold) in enumerate(solve([45,90],[.035,.035],0.,slopes)):
        assert min(west,sea)>0 and abs(west+sea-q)<1e-7
        flow.append(dict(case=label,area_km2=audit['fork_km2'],reference_m3s=[10,100,1000][k],inflow=q,west=west,sea=sea,share=f,error=abs(q-west-sea)))
    table('flow.csv',flow)
save('rejected.json',[k for k,r in summary.items() if r['p2'] or r['raw'] or r['pits'] or r['dry'] or read(out/(k+'.json'))['failures']])



