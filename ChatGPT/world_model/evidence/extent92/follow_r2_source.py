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
home=E/'extent92'
source=v13()
from cearoi_native_geom_v1 import edt_km_coarse_safe
with np.load(RF/'partition_20260920_v3/lp_partition.npz') as f:cls=f['cls']
with np.load(RF/'heights_v13_20260920_v3/lp_elev_v13_aux.npz') as f:base=f['base'];channels=f['chan_mask']
plain=metric.plains_height_m(edt_km_coarse_safe(cls>1,*tr.mean_step_km())).astype(np.float32)
pts=[(3426,4223),(3426,4228),(3397,4180),(3397,4177),(3598,4210),(3714,4182)]
report=[]
for pt in pts:
    report.append(dict(y=pt[0],x=pt[1],cls=int(cls[pt]),base=float(base[pt]),plain=float(plain[pt]),
        valley=float(plain[pt]+.3*(base[pt]-plain[pt])),channel=bool(channels[pt]),actual=float(source[pt])))
save('attribution.json',report)
del plain,cls,base,channels

with np.load(N/'graph_r2/out/graph.npz') as f:groups=f['group']
actual=np.load(N/'land_r3/out/terrain.npy',mmap_mode='r')
texture=np.load(N/'test_r2/out/texture.npy',mmap_mode='r')
rows=list(csv.DictReader((E/'spills91/guard_r1/out/inventory.csv').open()))
starts=[(x['id'],int(x['y']),int(x['x'])) for x in rows if x['disposition']=='open extent']
starts.append(('P4_ledger',3426,4223))
with np.load(RF/'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz') as f:
    lab=f['labels']
    p4=np.array(np.where(lab==4670))
lat,J=chart(body.shape,np.array([760,1200]),True)
with np.load(E/'spills91/guard_r1/out/edits.npz') as f:heldroots=f['held']
z,t,origin,l,j=layout('R06')
qt,r,_=native(z,t,l,j)
held=np.isin(r,heldroots).reshape(z.shape)
def project(p):return np.rint(M[:,:2]@(p[::-1]/2)+M[:,2,None]).astype(int)[::-1]-np.array([[760],[1200]])
blocked=np.zeros(body.shape,bool)
blocked[tuple(project(np.array(np.where(held))+origin[:,None]))]=True
ts=body.astype(int);ts[frame(body.shape)]=11
delta=offset[:,0]*body.shape[1]+offset[:,1]
# Restore the georeferenced first contact of every former boundary low.
summary=[]
for tag,surface in [('regional',actual),('texture',texture)]:
    q,_=descend(surface.ravel(),ts.ravel(),delta,*(J@offset.T),lat.ravel())
    dest=ends(q)
    pix=np.unique(np.ravel_multi_index(tuple(project(p4)),body.shape))
    catch={}
    for k,y,x in starts:
        p=np.ravel_multi_index(tuple(project(np.array([[y],[x]]))[:,0]),body.shape)
        seq=path(q,p)[::-1]
        assert np.all(np.diff(surface.flat[seq])<0)
        xy=np.array(np.unravel_index(seq,body.shape)).T+[760,1200]
        row=dict(tag=tag,id=k,y=y,x=x,body=int(ts.flat[seq[-1]]),source=float(surface.flat[p]),
            receiver=float(surface.flat[seq[-1]]),steps=len(seq)-1,protected=int(blocked.flat[seq].sum()),
            first_group=next((int(a) for a in groups.flat[seq] if a>0),0),
            terminal_y=xy[-1,0],terminal_x=xy[-1,1])
        summary.append(row)
        if y==3426:
            d=km(seq,body.shape,np.array([760,1200]),True)
            np.savez_compressed(out/f'{tag}_{k}.npz',yx=xy,height=surface.flat[seq],distance=d)
            catch[k]=dict(km=float(d[-1]),first=xy[0].tolist(),last=xy[-1].tolist())
    blocked_count=blocked.ravel().copy()
    for _ in range(24):
        blocked_count|=blocked_count[q]
        if np.array_equal(q,dest):break
        q=q[q]
    counts=np.unique(ts.flat[dest[pix]],return_counts=True)
    catch.update(footprint={int(i):int(n) for i,n in zip(*counts)},cross_P2=int(blocked_count[pix].sum()))
    save(tag+'.json',catch)
    table('receivers.csv',summary)
# Project each aperture onto the larger crop. Compare cells, not total edits.
lake_rows=[]
for k in ('R01','island','Saral','Wuran','Osul','Carrand'):
    def cells(pad):
        with np.load(home/f'lakes_r1/out/{k}_{pad}_transfer.npz') as data:
            at=data['at'];pos=np.array(np.unravel_index(at,data['shape'])).T+data['origin']
            assert np.all(data['prior']>data['proposal']) and not len(data['new']) and not len(data['switched'])
            return {tuple(pt):v for pt,v in zip(pos,data['proposal'])}
    a,b=cells(64),cells(128)
    same=set(a)&set(b)
    lake_rows.append(dict(lake=k,small=len(a),large=len(b),same=len(same),
         max_height_delta=max((abs(a[i]-b[i]) for i in same),default=0.)))
table('shore_repeat.csv',lake_rows)

assert all(abs(v['valley']-v['actual'])<.001 for v in report if v['cls']==8)
assert len(summary)==94
assert all(row['protected']==0 and row['body'] in (1,4,6) for row in summary)
for a,b in zip(summary[:47],summary[47:]):
    assert a['id']==b['id'] and a['body']==b['body']
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:owners=f['owner'];mount=f['range_mnt']
ref=read(E.parent/'profiles/carrand_named_lake_beds_approval_v1.json')['accepted_lakes'][0]
assert ref['lake']=='carrand'
oy,ox=read(R/ref['control']['path'])['origin_native_yx']
signed=np.zeros(source.shape,bool)
with np.load(R/ref['payload']['path']) as f:signed[oy+f['cell_y'].astype(int),ox+f['cell_x'].astype(int)]=True
stats=[]
for k in ('45140','P4_ledger'):
    for tag in ('regional','texture'):
        with np.load(out/f'{tag}_{k}.npz') as f:pts=f['yx'];h=f['height'];d=f['distance']
        assert np.all(np.diff(d)>0) and np.all(np.diff(h)<0) and h[-1]==914.4
        assert np.all(body[tuple((pts[:-1]-[760,1200]).T)]==0)
        assert body[tuple(pts[-1]-[760,1200])]==1
        x,y=2*np.linalg.solve(M[:,:2],pts[:,::-1].T-M[:,2,None])
        ij=np.rint(np.vstack((y,x))).astype(int)
        a,b=tr.latlon(*ij[:,-1]);la,lo=tr.latlon(3095,4145)
        orig=source[tuple(ij)]
        slopes=-np.diff(h)/np.diff(d)
        stats.append(dict(id=k,tag=tag,steps=len(d)-1,start=float(h[0]),total_drop=float(h[0]-h[-1]),km=float(d[-1]),
            m_km=np.percentile(slopes,[0,50,90,100]).tolist(),under_005_fraction=float(np.mean(slopes<.05)),
            old_range4=int(((owners[tuple(ij)]==4)&mount[tuple(ij)]).sum()),max_prior=float(orig.max()),
            largest_prior_lowering=float((orig-h).max()),max_prior_lift=float((h-orig).max()),
            footprint=bool(signed[tuple(ij[:,-1])]),contact_native=ij[:,-1].tolist(),
            offset_from_old_km=float(metric.gc_km(la,lo,a,b))))
save('profiles.json',stats)

