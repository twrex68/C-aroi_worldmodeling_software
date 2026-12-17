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

def solve_panels(h,edit,anchors,grade,width,overlap,reverse):
    # Iterate boundary values until neither side can improve any receiver.
    # Every panel uses fixed wet and channel stages and the same target.
    assert not (edit&anchors).any() and not frame(h.shape)[edit].any()
    result=h.copy()
    result[edit]=np.inf
    starts=list(range(0,len(h),width))
    if reverse:starts.reverse()
    delta=offset[:,0]*h.shape[1]+offset[:,1]
    rise=grade*np.linalg.norm(offset*sp,axis=1)
    counts=[]
    for _ in range(len(starts)*3):
        changed=0
        for start in starts:
            sl=slice(max(0,start-overlap),min(len(h),start+width+overlap))
            domain=edit[sl].copy()
            domain[[0,-1]]=False
            contact=(edit[sl]&~domain&np.isfinite(result[sl]))|anchors[sl]
            seed=nd.binary_dilation(domain,hood)&contact
            assert not seed[:,[0,-1]].any()
            source=h[sl].copy()
            source[seed]=result[sl][seed]
            part=head(source.ravel(),domain.ravel(),seed.ravel(),delta,rise).reshape(source.shape)
            take=domain&(part<result[sl])
            changed+=int(take.sum())
            result[sl][take]=part[take]
        counts.append(changed)
        if changed==0:return result,counts
    raise ValueError('overlap did not converge')

def assess(surf):
    q,dest,_=native(surf,ctl,lt,jac)
    hit=held.ravel().copy()
    jump=q
    while not np.array_equal(jump,dest):
        hit|=hit[jump];jump=jump[jump]
    hit|=hit[dest]
    d=ctl.flat[dest].reshape(s.shape)
    out={}
    for name,mask in [('four',four),('all',scope),('mapped',river),('p4group',scope&(labels==62))]:
        out[name]=dict(n=int(mask.sum()),end=counts(d[mask]),changed=int(np.sum(mask&np.isin(d,[1,6])&(d!=exp))),
            protected=int(hit[mask.ravel()].sum()))
    out.update(p4=counts(d.flat[pix]),ink_leaves=int(np.sum(river.ravel()&~river.flat[q]&(ctl.flat[q]==0))))
    return out

def trial(surf,edit,anchors,tag):
    assert not np.any(edit&nd.binary_dilation(held,hood))
    ref=connect_surface(surf,edit,anchors,sp,.10)
    r=assess(ref)
    for width,pad,reverse in [(512,24,False),(384,48,True)]:
        panels,iterations=solve_panels(surf,edit,anchors,.10,width,pad,reverse)
        r[str(width)]=dict(changes=iterations,disagree=int(np.sum(ref!=panels)))
        assert np.array_equal(panels,ref)
    delta=ref-surf
    r.update(lifted=int((delta>0).sum()),largest=delta.max(),over10=int((delta>10).sum()),over100=int((delta>100).sum()))
    save(tag+'.json',r)
    np.savez_compressed(out/(tag+'.npz'),idx=np.flatnonzero(delta),height=ref[delta!=0])
    return ref

# Only independent inflowing groups with complete shore contact. Other
# stages, outlet groups and provisional falls remain fixed.
with np.load(E/'shared94/build_r5/out/drawing.npz') as f:
    O=f['origin'];H=f['joint'];I=f['river'];L=f['labels'];C=f['ctl']
coord=np.indices(s.shape).reshape(2,-1)+o[:,None]
uv=(M[:,:2]@(coord[::-1]/2)+M[:,2,None])[::-1]-np.array([[760],[1200]])
iy,ix=np.rint(uv).astype(int).reshape(2,*s.shape)
ink=net[iy,ix]
del coord,uv
assert not np.any(ink&halo)
avoid=nd.binary_dilation(held|frame(s.shape)|np.isin(ctl,[4,9]),hood,iterations=2)
contacts=read(N/'land_r3/out/controls.json')
external=np.zeros_like(ink)
h=s.copy()
for row in contacts:
    if row['outlet'] or row['receiving'] not in (1,6):continue
    mask=(labels==row['group'])&ink&~river
    if not mask.any():continue
    # Reject partial groups, including strokes split by the frame.
    if (mask&avoid).any() or not nd.binary_dilation(mask,hood)[ctl==row['receiving']].any():continue
    cc,n=nd.label(mask,hood)
    if n!=1:continue
    h=connect_surface(h,mask,ctl==row['receiving'],sp,.04)
    external|=mask
# Construct both banks before asserting an external mapped route is usable.
allowed=(wet|river|external)
eligible=(ctl==0)&~avoid&~ink&np.isin(exp,[1,6])
# Require an in-domain regional continuation before admitting a slope.
# This avoids treating unrelated truncated watersheds as new headwaters.
coarse=(iy+760-O[0],ix+1200-O[1])
la,j=chart(H.shape,O,True)
fq,fd,_=native(H,C,la,j)
bad=np.ones(H.shape,bool)
bad[coarse]=avoid|(ink&~(river|external))
np.logical_or.at(bad,coarse,avoid|(ink&~(river|external)))
bad|=np.isin(C,[4,9,11])
bad=bad.ravel()
while not np.array_equal(fq,fd):
    bad|=bad[fq]
    fq=fq[fq]
bad|=bad[fd]
supported=~bad.reshape(H.shape)[coarse]
editable=eligible&(supported|nd.binary_dilation(allowed,hood))
# Preserve the existing interior and admit connected dry support.
# Require positive shore clearance and retain the downhill river receiver.
# A steep reach does not require the next downstream bank to match the
# elevation of the highest upstream sample in the stencil.
def bank_floor():
    floor=nd.maximum_filter(np.where(wet,h,-np.inf),3)+.10*min(sp)
    ids=np.flatnonzero(river|external)
    y,x=np.unravel_index(ids,s.shape)
    lat,lon=tr.latlon(y+o[0],x+o[1])
    best=np.zeros(len(ids))
    arr=[]
    for dy,dx in offset:
        nbr=ids+dy*s.shape[1]+dx
        lat2,lon2=tr.latlon(y+o[0]+dy,x+o[1]+dx)
        dist=metric.gc_km(lat,lon,lat2,lon2)
        best=np.maximum(best,np.where(allowed.flat[nbr],(h.flat[ids]-h.flat[nbr])/dist,0))
        arr.append((nbr,dist))
    assert np.all(best>0)
    for nbr,dist in arr:
        floor.flat[nbr]=np.maximum(floor.flat[nbr],h.flat[ids]-.95*best*dist+.10*min(sp))
    return floor
bank=bank_floor()
h[editable]=np.maximum(h[editable],bank[editable])
cc,n=nd.label(editable,hood)
touch=np.unique(cc[nd.binary_dilation(allowed,hood)])
edit=editable&np.isin(cc,touch)
def checks(ref,tag):
    q,r,_=native(ref,ctl,lt,jac)
    wrong=external&(ctl.flat[r].reshape(s.shape)!=exp)
    stats=dict(extra=counts(labels[external]),wrong=counts(labels[wrong]),bank_leaks=counts(labels.flat[np.flatnonzero(external.ravel()&~external.flat[q]&(ctl.flat[q]==0))]),
        occupied=int((edit&scope).sum()),excess=counts(labels[(ref-s>100)&(halo|scope)]),
        uplift=float(np.max(ref-s)),inner=float(np.max((ref-s)[scope])),over100=int(np.sum(ref-s>100)),
        ink_delta=float(np.max((ref-s)[external])),bank_max=float(np.max(h-s)))
    save(tag+'.json',stats)
ref=trial(h,edit,allowed,'extended')
checks(ref,'support')
np.savez_compressed(out/'pre.npz',idx=np.flatnonzero(h!=s),height=h[h!=s],external=np.flatnonzero(external))


