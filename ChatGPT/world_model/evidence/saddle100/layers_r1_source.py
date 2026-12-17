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

# Cover complete registered shore, outlets and approaches beyond the old frame.
origin=np.array([1350,2700])
shape=(4650,3550)
cut=tuple(slice(t,t+n) for t,n in zip(o-origin,s.shape))
def here(pts):return np.ravel_multi_index(tuple(pts-origin[:,None]),shape)
def ids(a):return here(to_world(a))
y,x=np.ogrid[:shape[0],:shape[1]]
u=(M[1,0]*(x+origin[1])+M[1,1]*(y+origin[0]))/2+M[1,2]
v=(M[0,0]*(x+origin[1])+M[0,1]*(y+origin[0]))/2+M[0,2]
iy=np.rint(u-box[0]).astype(np.int32);ix=np.rint(v-box[1]).astype(np.int32)
assert iy.min()>=0 and ix.min()>=0 and iy.max()<len(body) and ix.max()<body.shape[1]
stage=body[iy,ix].astype(np.int16)
obsolete=stage==9
stage[obsolete]=0
wet=stage>0
grp=groups[iy,ix].astype(np.int16)
ink=net[iy,ix]&~wet
rim=np.zeros(shape,bool)
iy0=iy+box[0]-fo[0];ix0=ix+box[1]-fo[1]
area=(iy0>=0)&(ix0>=0)&(iy0<floor.shape[0])&(ix0<floor.shape[1])
rim[area]=floor[iy0[area],ix0[area]]
del area,iy0,ix0
baseline=actual[iy,ix].astype(float)
baseline[cut]=s
baseline[wet]=actual[iy[wet],ix[wet]]
population=np.zeros(shape,bool);population[cut]=scope
keep=np.zeros(shape,bool);keep[cut]=mapped
protect=np.zeros(shape,bool);protect[cut]=held
# Native P2 plus projected catchments, with a one-cell undisturbed edge.
pz,pt,porigin,pl,pj=layout('R06')
_,pr,_=native(pz,pt,pl,pj)
with np.load(E/'spills91/guard_r1/out/edits.npz') as f:ph=np.isin(pr,f['held']).reshape(pz.shape)
assert ph.sum()==9560
p2=here(np.array(np.where(ph))+porigin[:,None])
protect.flat[p2]=True
locks=nd.binary_dilation(protect,hood)
frame0=frame(shape)
boundary=nd.binary_dilation(frame0,hood,iterations=3)
spacing=pitch(np.array([1410,3570]),(4340,2330),False)
# Bind verified approaches by coordinate. The fork is a graph node and the
# same channel cannot be split by steepest descent on a scalar surface.
fixed=baseline.copy()
codes={'West':21,'East':22,'Northeast':23,'sea':24,'upstream':25}
ports=np.zeros(shape,np.int8)
arms={}
for name,code in codes.items():
    a=np.array(paths[name]).T
    loc=here(source_to_native(a))
    z0=context[tuple(a-bo[:,None])]
    assert np.all(np.diff(z0)<0)
    assert np.allclose(fixed.flat[loc[ports.flat[loc]>0]],z0[ports.flat[loc]>0])
    fixed.flat[loc]=z0
    ports.flat[loc]=code
    arms[name]=loc
assert arms['West'][0]==arms['sea'][0]==arms['upstream'][-1]
ports.flat[arms['sea'][-1]]=0
assert stage.flat[arms['sea'][-1]]==6
ports.flat[arms['West'][0]]=26
anchors=ports>0
save('before.json',dict(anchors=int(anchors.sum()),water=int((anchors&wet).sum()),floor=int((anchors&rim).sum()),keep_floor=int((keep&rim).sum()),ink_floor=counts(grp[rim&ink]),p2=counts(grp[locks&ink])))
assert not (anchors&(locks|rim|wet)).any()
assert not (keep&rim).any()
connections=read(N/'land_r3/out/controls.json')
# All mapped samples in the previous region and complete adjacent networks.
selected=np.isin(grp,[6,17,37,44,52,82,91,92])&ink&~rim
# Include complete untreated river groups that meet the same receiving
# waters. Exclude partial contacts, special mouths and protected margins.
extra=[]
for item in connections:
    k=item['group']
    if item['outlet'] or item['receiving'] not in (1,4,6):continue
    mask=(grp==k)&ink
    if not mask.any() or (mask&(keep|selected|locks|boundary|rim)).any():continue
    if np.count_nonzero((groups==k)&net)!=item['n']:continue
    qy,qx=np.where((groups==k)&net)
    pts=source_to_native(np.array([qy,qx])+box[:,None])-origin[:,None]
    if (pts<1).any() or (pts>=np.array(shape)[:,None]-1).any():continue
    if nd.label(mask,hood)[1]!=1:continue
    if not (nd.binary_dilation(mask,hood)&(stage==item['receiving'])).any():continue
    selected|=mask;extra.append(k)
save('extra.json',extra)
face=nd.binary_dilation(rim,hood)&~rim&~anchors
outside=nd.binary_propagation(frame0|anchors,structure=hood,mask=~(face|rim))
face|=~(outside|rim)
strokes=(keep|selected|anchors)&~face
save('edge.json',dict(samples=int(face.sum()),former_ink=counts(grp[face&ink]),original=int((face&keep).sum()),in_population=int((face&population).sum()),protected=int((face&locks).sum())))
assert not (face&locks).any()
assert not (strokes&(locks|boundary)).any()
# Blend the local relief prior across its entire physical support, keeping the
# old unmodified comparison as a separate run. No rectangular cliff at its edge.
inside=(u>=bo[0])&(v>=bo[1])&(u<bo[0]+len(context)-1)&(v<bo[1]+context.shape[1]-1)
guide=baseline.copy()
def integrate_prior():
    vv=v[inside]-bo[1];uu=u[inside]-bo[0]
    prior=nd.map_coordinates(context,[uu,vv],order=1)
    edge=np.minimum.reduce([uu,vv,len(context)-1-uu,context.shape[1]-1-vv])
    w=np.clip(edge/48,0,1)
    guide[inside]+=w*w*(3-2*w)*(prior-guide[inside])
integrate_prior()
# Fit native stroke width outward from the common directed graph. Keep
# surveyed water and contact heights fixed even at edge samples.
for k in [37,44,52,6,17,82,91,92]+extra:
    mask=selected&(grp==k)&~anchors&~face
    if k in (37,44,52):
        route_to=anchors&np.isin(ports,{37:[21,24,25,26],44:[23],52:[22]}[k])
        fixed[mask]=context[iy[mask]+box[0]-bo[0],ix[mask]+box[1]-bo[1]]
        grade=.01
    else:
        info=next(r for r in connections if r['group']==k)
        route_to=stage==info['receiving']
        grade=.001 if info['outlet'] else .04
    if k in (91,92):
        # A repeated low drawing cell can touch the lake multiple times.
        # Rank these samples by unobstructed distance to the sea on stroke.
        contact=mask&nd.binary_dilation(stage==4,hood)
        # A wide outlet can run parallel to the shore. Construct the
        # submerged interior lane first, then designate one lake opening.
        lane=mask&~contact
        dist=connect_surface(np.where(lane,0.,fixed),lane,route_to,spacing,1.)
        nearshore=lane&nd.binary_dilation(contact,hood)
        level=levels[4]
        upstream=dist[nearshore].max()
        fixed[lane]=np.minimum(fixed[lane],level-.04-grade*np.maximum(0,upstream-dist[lane]))
        fixed=connect_surface(fixed,lane,route_to,spacing,grade)
        lane_height=nd.minimum_filter(np.where(lane,fixed,np.inf),3)
        first=np.flatnonzero(contact)[np.argmin(lane_height[contact])]
        fixed[contact]=level+.0001
        fixed.flat[first]=level-.01
        assert lane_height[contact].max()<level-.01
    else:
        fixed=connect_surface(fixed,mask,route_to,spacing,grade)
save('controls97.json',dict(n=int(strokes.sum()),p2=int(protect.sum()),rim=int(rim.sum()),
    inside=int((strokes&rim).sum()),wet=int((anchors&wet).sum()),old=int(keep.sum()),
    groups=counts(grp[strokes]),old_lost=counts(grp.flat[ids(lost)])))




# Only rebuild connected dry land in the surrounding receiving basins.
# No terminal label is prescribed to an editable point.
del pl,pj,pr,pz,pt,lt
def domain():
    ll,j=chart(body.shape,box,True)
    ctrl=body.astype(int);ctrl[frame(body.shape)]=11
    q,_,_=native(actual,ctrl,ll,j)
    q[net.ravel()]=np.flatnonzero(net)
    dest=ends(q)
    gy=groups.ravel()[dest].reshape(body.shape)
    valid=np.isin(gy,np.unique(grp[strokes]))|((gy==0)&np.isin(ctrl.flat[dest].reshape(body.shape),[1,4,6,9]))
    # Reject partial external paths before selecting support. The full
    # native comparison population is still tested without masking it.
    bad=np.ones(body.shape,bool)
    bad[iy,ix]=False
    np.logical_or.at(bad,(iy,ix),boundary|locks)
    bad|=net&~np.isin(groups,np.unique(grp[strokes]))
    bad=bad.ravel()
    while not np.array_equal(q,dest):
        bad|=bad[q]
        q=q[q]
    bad|=bad[dest]
    return (valid&~bad.reshape(body.shape))[iy,ix]
support=domain()|population|nd.binary_dilation(strokes,hood)
land=~(wet|rim|face|locks|ink|strokes|boundary)
eligible=support&land
cc,_=nd.label(eligible,hood)
permitted=strokes|np.isin(stage,[1,4,6])
touch=np.unique(cc[nd.binary_dilation(permitted,hood)])
edit=eligible&np.isin(cc,touch)
del cc,support,eligible
# Do not let R06 acquire unmarked additional shoreline exits.
bank=nd.maximum_filter(np.where(strokes|wet,fixed,-np.inf),3)+.10*min(spacing)
base=baseline.copy()
base[strokes]=fixed[strokes]
# Keep the interior floor from the verified context and measure actual
# cross-rim flow rather than installing a drainage wall.
base[rim]=guide[rim]
ctrl=stage.copy()
ctrl[rim]=10;ctrl[frame0]=11;ctrl[protect]=12
ctrl[anchors]=ports[anchors]
ll,jac=chart(shape,origin)


old=E/'basin97/trial_r6/out'
window=np.s_[60:4400,870:3200]
original=np.zeros(shape,bool)
with np.load(old/'input.npz') as f:
    original[window]=f['edit']
    assert np.array_equal(population[window],f['population'])
    assert np.array_equal(fixed[window][f['strokes']],f['fixed'])
    assert strokes[window][f['strokes']].all()
    assert np.array_equal(protect[window],f['protected'])
    assert np.array_equal(ctrl[window],f['ctrl']) or np.array_equal(ctrl[window][1:-1,1:-1],f['ctrl'][1:-1,1:-1])
assert land[original].all()
edit|=original
save('coverage.json',dict(original=int(original.sum()),new=int(edit.sum()),strokes=int(strokes.sum()),shape=shape))
del u,v,iy,ix


dist=nd.distance_transform_edt(~(rim|anchors|obsolete|np.isin(grp,[44,52])&ink),sampling=spacing)
hybrid=baseline+np.cos(np.minimum(1.,dist/120.)*(np.pi/2))**2*(guide-baseline)
def build(target):
    request=base.copy()
    request[edit]=np.maximum(target[edit],bank[edit])
    sol=connect_surface(request,edit,permitted,spacing,.04)
    adjacent=nd.maximum_filter(np.where(~(face|rim),sol,-np.inf),3)
    sol[face]=np.maximum(guide[face],adjacent[face]+1.)
    return sol
def stalled(sol):
    _,dest,_=native(sol,ctrl,ll,jac)
    dest=dest.reshape(shape)
    codes=ctrl.flat[dest]
    stops=np.unique(dest[edit&(codes==0)])
    basin=np.zeros(shape,bool);basin.flat[stops]=True
    affected=basin.flat[dest]
    add=affected&~edit&land
    info=dict(stops=len(stops),starts=int((affected&edit).sum()),new=int(add.sum()),ink=counts(grp.flat[stops[ink.flat[stops]]]),edge=int(boundary.flat[stops].sum()),locked=int(locks.flat[stops].sum()),edit=counts(codes[edit]),prior=counts(codes[original]))
    return add,info


shared=E/'divide98/wide_r1/out'
with np.load(shared/'input.npz') as f:
    for name,arr in [('ctrl',ctrl),('edit',edit),('fixed',fixed[strokes]),('strokes',strokes),('locks',locks),('population',population)]:
        assert np.array_equal(f[name],arr),name
reference=np.load(shared/'regional.npy',mmap_mode='r')
assert np.array_equal(build(guide),reference)
# Independent random fields at common physical scales, paired amplitudes.
def field(seed):
    rng=np.random.default_rng(seed)
    a=np.zeros(shape)
    for step in (60.,240.):
        coarse=np.ceil((np.array(shape)-1)*spacing/step).astype(int)+1
        field=nd.zoom(rng.standard_normal(coarse),np.array(shape)/coarse,order=3,mode='reflect')
        a+=field/np.std(field[edit])
    return (a-np.mean(a[edit]))/np.std(a[edit])


au=E/'relief99/audit_r1/out'
def code(k):return np.load(au/(k+'_class.npy'))
ref=code('regional')
prectrl=ctrl.copy()
prectrl[strokes]=ref[strokes]
assert (prectrl[strokes]>0).all()
def layer(name,target):
    h=base.copy()
    h[edit]=np.maximum(bank[edit],target[edit])
    final=reference if name=='regional' else np.load(E/'relief99/vary_r1/out'/(name+'.npy'),mmap_mode='r')
    assert np.array_equal(build(target),final)
    np.save(out/(name+'.npy'),h[edit])
    _,dest,_=native(h,prectrl,ll,jac)
    c=prectrl.flat[dest].reshape(shape).astype(np.int8)
    c[c==24]=6;c[np.isin(c,[21,22,23])]=10;c[c==26]=25
    result=code(name)
    lift=final-h
    assert (lift[edit]>=0).all()
    report={}
    for key,mask in [('editable',edit),('Ertu',edit&(ref==4)&(result==6)),('fork',edit&(ref!=25)&(result==25)),('Carrand',population&(ref==1)&(result==0))]:
        if not mask.any():continue
        report[key]=dict(n=int(mask.sum()),prior=counts(c[mask]),after=counts(result[mask]),raised=int((lift[mask]>1e-6).sum()),peak=float(lift[mask].max()),bank=int((h[mask]>target[mask]).sum()),in_context=int(inside[mask].sum()))
    return report
np.savez_compressed(out/'membership.npz',inside=inside,ink=ink,boundary=boundary,land=land)
rows={'regional':layer('regional',guide)}
for seed in (173,307,461):
    dz=field(seed)
    for amp in (5,20):
        name=f's{seed}a{amp}'
        rows[name]=layer(name,guide+amp*dz)
        save('report.json',rows)


