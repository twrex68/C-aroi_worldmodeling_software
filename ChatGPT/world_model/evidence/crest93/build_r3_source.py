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
del first,q0,lat

def grow(target,editable,seed,spacing,grade):
    """Least feasible head to connect to a seed by a graded path above target."""
    assert not np.any(frame(target.shape)&editable)
    h=target.copy()
    h[editable]=np.inf
    prev=np.arange(h.size)
    heap=[]
    for i in np.flatnonzero(seed&nd.binary_dilation(editable,np.ones((3,3)))):
        heappush(heap,(h.flat[i],int(i)))
    edges=[(int(y*h.shape[1]+x),grade*np.hypot(y*spacing[0],x*spacing[1])) for y,x in offset]
    order=[]
    while heap:
        v,i=heappop(heap)
        if v!=h.flat[i]:continue
        if editable.flat[i]:order.append(i)
        for d,rise in edges:
            k=i+d
            if not editable.flat[k]:continue
            new=max(target.flat[k],v+rise)
            if new<h.flat[k]:
                h.flat[k]=new
                prev[k]=i
                heappush(heap,(new,k))
    if len(order)!=editable.sum():raise ValueError('disconnected mask')
    area=np.full(h.size,np.prod(spacing))
    for i in reversed(order):area[prev[i]]+=area[i]
    return h,area.reshape(h.shape),prev,order

def construct(guide,foundation,legacy,range_mask,land,river,spacing):
    # Test a catchment-wide floor budget, then grow crest relief away from
    # drainage passages. The survey supplies no exact generated bed heights.
    budget=guide.copy()
    # Keep the edge compatible with the adjoining relief. Do not project
    # high crest increments to an isolated catchment boundary.
    edge=nd.distance_transform_edt(land|river,sampling=spacing)
    taper=np.clip((edge-max(spacing))/np.sqrt(1000.),0,1)
    taper=taper*taper*(3-2*taper)
    budget[land]+=taper[land]*np.maximum(0,foundation[land]-guide[land])
    # Discover shared passages before imposing any positive range uplift.
    # Bound crest loads by the head available to drain the *whole* rim.
    # Propagate room for uplift downstream before choosing final passages.
    reference,_,parent,order=grow(guide,land,river,spacing,.10)
    rim=land&nd.binary_dilation(~(land|river),np.ones((3,3)))
    cap=np.full(guide.shape,np.inf)
    cap[rim]=reference[rim]
    for i in reversed(order):
        k=parent[i]
        dy,dx=np.subtract(divmod(i,guide.shape[1]),divmod(k,guide.shape[1]))
        head=cap.flat[i]-.10*np.hypot(dy*spacing[0],dx*spacing[1])
        cap.flat[k]=min(cap.flat[k],max(reference.flat[k],head))
    # Reserve local relief on the first step away from the divide.
    p=parent[rim.ravel()]
    cap.flat[p]=reference.flat[p]
    for i in reversed(order):
        k=parent[i]
        if np.isfinite(cap.flat[i]):
            dy,dx=np.subtract(divmod(i,guide.shape[1]),divmod(k,guide.shape[1]))
            cap.flat[k]=min(cap.flat[k],max(reference.flat[k],cap.flat[i]-.10*np.hypot(dy*spacing[0],dx*spacing[1])))
    budget=np.minimum(budget,cap)
    floor,area,_,_=grow(budget,land,river,spacing,.10)
    trunk=(land&(area>=1000))|river
    distance=nd.distance_transform_edt(~trunk,sampling=spacing)
    # A fraction of a catchment width serves as a trial shoulder scale.
    scale=np.sqrt(1000.)
    weight=-np.expm1(-(distance/scale)**2)
    uplift=np.where(range_mask,np.maximum(legacy-budget,0),0)
    goal=budget+taper*weight*nd.gaussian_filter(uplift,10/spacing)
    goal[~land]=guide[~land]
    joint,_,_,_=grow(np.minimum(goal,cap),land,river,spacing,.10)
    return floor,joint,trunk

def trial(drawing):
    tag='drawing' if drawing else 'native'
    pts=np.array(np.where(watershed))
    def invert(p):return (2*np.linalg.solve(M[:,:2],(p+box[:,None])[::-1]-M[:,2,None]))[::-1]
    if not drawing:pts=invert(pts)
    o=np.floor(pts.min(1)).astype(int)-32
    shape=tuple(np.ceil(pts.max(1)).astype(int)-o+33)
    coords=np.indices(shape).reshape(2,-1)+o[:,None]
    yx=coords if drawing else project(coords)
    uy,ux=yx.reshape(2,*shape)
    ni,nj=(np.rint(invert(coords)).astype(int) if drawing else coords).reshape(2,*shape)
    scope=watershed[uy,ux]
    river=scope&net[uy,ux]
    land=scope&~river
    water=body[uy,ux]
    held_here=protected[uy,ux]
    assert not (held_here&scope).any()
    old=source[ni,nj].astype(float)
    foundation=base[ni,nj].astype(float)
    ranges=mount[ni,nj].astype(bool)
    start=box+o if drawing else o
    lt,jac=chart(shape,start,drawing)
    spacing=np.array([km(np.array([0,i]),shape,start,drawing)[1] for i in (shape[1],1)])
    guide=actual[uy,ux].astype(float)
    if not drawing:
        # Resample continuously on land. Resolve repeated samples inside
        # a stroke by the smallest positive grade, preserving lake heights.
        smooth=nd.map_coordinates(actual,((M[:,:2]@(coords[::-1]/2)+M[:,2,None])[::-1]-box[:,None]).reshape(2,*shape),order=1)
        guide[(water==0)&~net[uy,ux]]=smooth[(water==0)&~net[uy,ux]]
    ctl=water.astype(int)
    ctl[frame(shape)]=11
    pix=np.unique(np.ravel_multi_index(tuple((project(p4) if drawing else p4)-o[:,None]),shape))
    assert scope.flat[pix].all()
    test=np.array([[3426,3426],[4228,4223]])
    seeds=np.ravel_multi_index(tuple((project(test) if drawing else test)-o[:,None]),shape)
    original=guide.copy()
    if not drawing:
        guide,_,_,_=grow(guide,river,water==1,spacing,.01)
        # Transfer bank height constraints to all adjacent dry subcells.
        high=nd.maximum_filter(np.where(river,guide,-np.inf),3)
        guide[land]=np.maximum(guide[land],high[land]+.10*min(spacing))
        # Prevent bilinear interpolation across the bank and divide from
        # creating false channels in the neighbouring terrain.
        edge=nd.binary_dilation(scope,np.ones((3,3)))&~scope&(water==0)&~net[uy,ux]
        guide[edge]=np.maximum(actual[uy[edge],ux[edge]],high[edge]+.10*min(spacing))
    fixed=guide.copy()
    floor,joint,trunk=construct(guide,foundation,old,ranges,land,river,spacing)
    prior=guide.copy()
    prior[land]=old[land]
    np.savez_compressed(out/(tag+'.npz'),origin=start,original=original,guide=guide,prior=prior,floor=floor,joint=joint,
        ctl=ctl,scope=scope,river=river,held=held_here,pix=pix,seeds=seeds,trunk=trunk,ranges=ranges,old=old)
    for kind,s in [('regional',original),('legacy_land',prior),('budget',floor),('joint',joint)]:
        if kind!='regional':assert np.array_equal(s[~scope],fixed[~scope])
        q,dest,_=native(s,ctl,lt,jac)
        hit=held_here.ravel().copy()
        jump=q.copy()
        while not np.array_equal(jump,dest):
            hit|=hit[jump];jump=jump[jump]
        hit|=hit[dest]
        delivered=ctl.flat[dest]==1
        for ix,p in enumerate(seeds):
            seq=path(q,p)[::-1]
            h=s.flat[seq]
            ds=np.diff(km(seq,shape,start,drawing))
            grade=-np.diff(h)/ds
            assert (grade>0).all()
            row=dict(grid=tag,kind=kind,id=int(ix),p4=len(pix),arrived=int(delivered[pix].sum()),cross=int(hit[pix].sum()),
                scope=int(scope.sum()),failed=int(np.sum(~delivered[scope.ravel()])),ink_miss=int(np.sum(~delivered[river.ravel()])),
                ink_delta=float(np.max(np.abs(s[river]-original[river]))),pits=int(np.sum(scope.ravel()&(q==np.arange(q.size)))),
                source=h[0],end=h[-1],body=ctl.flat[seq[-1]],km=ds.sum(),under005=np.mean(grade<.05) if len(ds) else None,
                maxgrade=max(grade,default=None),range90=np.percentile(s[ranges&land],90),peak=np.max(s[ranges&land]),
                relief90=np.percentile((nd.maximum_filter(s,size=tuple(np.ceil(20/spacing).astype(int)))-nd.minimum_filter(s,size=tuple(np.ceil(20/spacing).astype(int))))[land],90),
                max_lift=np.max(s[land]-original[land]),max_cut=np.max(original[land]-s[land]))
            row['first_out']=int(np.sum(scope.ravel()&~scope.flat[q]&(ctl.flat[q]!=1)))
            row['exit_ink']=int(np.sum(river.ravel()&~river.flat[q]&(ctl.flat[q]!=1)))
            row['dryflat']=float(np.mean(grade[land.flat[seq[:-1]]]<.05)) if land.flat[seq[:-1]].any() else None
            records.append(row)
            table('results.csv',records)
records=[]
for drawing in [True,False]:trial(drawing)


