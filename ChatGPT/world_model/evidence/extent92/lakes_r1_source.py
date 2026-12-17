"""Diagnostic spill paths. Keep depression identity and original heights."""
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
# Independent LP lake masks from the current drawing. Never change authored samples.
actual=np.load(N/'land_r3/out/terrain.npy',mmap_mode='r')
with np.load(N/'prep_r1/out/input.npz') as f:prior=f['v13'];cls=f['cls']
def solve(z,t,lat,J,o,k):
    q,r,delta=native(z,t,lat,J)
    free=(t.ravel()==0)
    lost=free[r]
    pits=np.flatnonzero(free&(q==np.arange(q.size)))
    if not len(pits):return q,r,pits,{}
    ids=np.flatnonzero(lost)
    left=[];right=[]
    for d in delta:
        j=ids+d
        ok=r[ids]!=r[j]
        left.append(ids[ok]);right.append(j[ok])
    i=np.concatenate(left);j=np.concatenate(right)
    zz=z.ravel()
    def length(a,b):
        y,x=np.divmod(a,z.shape[1]);u,v=np.divmod(b,z.shape[1])
        d=J[1,0]*(y-u)+J[1,1]*(x-v)
        l=lat.ravel()
        return 2*metric.RADIUS_KM*np.arcsin(np.sqrt(np.sin((l[a]-l[b])/2)**2+np.cos(l[a])*np.cos(l[b])*np.sin(d/2)**2))
    dist=length(i,j);total=length(np.arange(q.size),q)
    h=q.copy()
    while np.any(h!=h[h]):total+=total[h];h=h[h]
    a,b=np.minimum(i,j),np.maximum(i,j)
    key=lambda x:(x//z.shape[1]+o[0])*8192+(x%z.shape[1])+o[1]
    tie=(key(a).astype('uint64')*0x9e3779b97f4a7c15)^(key(b).astype('uint64')*0xbf58476d1ce4e5b9)
    order=np.lexsort((b,a,tie,np.round(dist,6),np.round(total[i]+total[j]+dist,6),abs(zz[i]-zz[j]),np.maximum(zz[i],zz[j])))
    g=q.copy()
    assert connect(g,r,~free,i,j,order)==len(pits)
    sink=ends(g)
    assert not free[sink].any()
    profiles={p:path(g,p)[::-1] for p in pits[t.flat[sink[pits]]==k]}
    return q,r,pits,profiles

def trial(name,k,pad,mode):
    px=np.array(np.where(body==k))
    o=np.maximum(0,px.min(axis=1)-pad)
    end=np.minimum(body.shape,px.max(axis=1)+pad+1)
    sl=tuple(slice(a,b) for a,b in zip(o,end))
    w=body[sl]; wet=w>0; lake=w==k
    net0=net[sl];fixed=water_z[sl];stage=levels[k]
    origin=o+[760,1200]
    lat,J=chart(w.shape,origin,True)
    pitch=metric.RADIUS_KM*np.linalg.norm(np.diag([1.,np.cos(lat.mean())])@J,axis=0)
    shore=nd.binary_dilation(lake,hood)&~wet
    t=w.astype(int);t[net0&~wet]=10;t[frame(t.shape)&(t==0)]=11
    if mode=='existing':
        z=actual[sl].astype(float)
    else:
        # Repeat relief81 shoreline and log-space regional fit using current graph elevations.
        valid=(cls[sl]>=4)&~wet
        near=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True)
        def smooth(a,scale):return nd.gaussian_filter(a,scale/pitch,mode='nearest')
        z=np.log(smooth(np.maximum(.1,prior[sl][tuple(near)].astype(float)),6))
        anchors=net0|(wet&~nd.binary_erosion(wet,hood))
        target=np.log(np.maximum(1.,fixed))
        weight=anchors.astype(float)
        for scale in [128,64,32,16,8,4]:
            z+=smooth(weight*(target-z),scale)/(smooth(weight,scale)+.025*pitch.mean()/scale)
        z=np.exp(z)
        z[wet|net0]=fixed[wet|net0]
        cap=shore&~net0
        z[cap]=np.maximum(z[cap],stage+.1)
    assert np.allclose(z[lake],stage)
    q,r,pits,profiles=solve(z,t,lat,J,o,k)
    free=t.ravel()==0
    test=z.copy();selected=[]
    for p,seq in profiles.items():
        if z.flat[p]<=stage:continue
        mid=seq[1:-1]
        if not len(mid) or not np.all(free[mid]) or not np.all(z.flat[mid]>stage):continue
        if not np.all(shore.flat[mid]|(r[mid]==p)):continue
        d=km(seq,z.shape,origin,True)
        profile=stage+(z.flat[p]-stage)*(1-d[1:-1]/d[-1])
        if np.any(profile>=z.flat[mid]):continue
        test.flat[mid]=np.minimum(test.flat[mid],profile);selected.append(int(p))
    changed=test!=z
    assert np.array_equal(test[t!=0],z[t!=0]) and np.all(test[changed]>stage)
    assert np.array_equal(shore&(z<stage),shore&(test<stage))
    qt,rt,_=native(test,t,lat,J)
    new=free[rt]&~free[r];released=free[r]&~free[rt]
    switch=~free[r]&(t.flat[r]!=t.flat[rt])
    accepted=not (new.any() or switch.any())
    patches=dict(origin=origin,shape=z.shape,at=np.flatnonzero(changed),prior=z[changed],proposal=test[changed],roots=selected,
                 new=np.flatnonzero(new),switched=np.flatnonzero(switch))
    np.savez_compressed(out/f'{name}_{pad}_{mode}.npz',**patches)
    return dict(name=name,pad=pad,mode=mode,stage=stage,shore=int(shore.sum()),capped=int((shore&(z==stage+.1)).sum()),
        outlets=int((shore&(z<stage)).sum()),pits=len(pits),toward=len(profiles),tested=len(selected),
        edits=int(changed.sum()),max_lower=float((z-test).max()),released=int(released.sum()),new=int(new.sum()),
        different=int(switch.sum()),changed_first=int((~free[r]&(r!=rt)).sum()),passed=accepted)
results=[]
for k,name in [(2,'R01'),(5,'island'),(3,'Saral'),(7,'Wuran'),(8,'Osul'),(1,'Carrand')]:
    for pad,mode in [(64,'existing'),(64,'transfer'),(128,'transfer')]:
        results.append(trial(name,k,pad,mode))
        table('lake_trials.csv',results)
