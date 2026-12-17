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
source=v13()
folder=RF/'heights_v13_20260920_v3'
bounds=read(E.parent/'profiles/carrand_named_lake_beds_approval_v1.json')['accepted_lakes']
signed=np.zeros(source.shape,bool)
for lake in bounds:
    if lake['lake']!='carrand':continue
    control=lake['control'];payload=lake['payload']
    assert digest(R/payload['path'])==payload['sha256']
    assert digest(R/control['path'])==control['sha256']
    yo,xo=read(R/control['path'])['origin_native_yx']
    with np.load(R/payload['path']) as f:signed[yo+f['cell_y'].astype(int),xo+f['cell_x'].astype(int)]=True
assert signed[3095,4145] and levels[1]==914.4
with np.load(folder/'lp_elev_v13_aux.npz') as f:base=f['base'];plateau=f['plateau_uplift'];ch=f['chan_mask']
with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:owner=f['owner'];mount=f['range_mnt'];alone=f['lone_mnt']|f['amb_mnt']
with np.load(RF/'partition_20260920_v3/lp_partition.npz') as f:passes=f['corridor_id']
z,t,origin,lat,J=layout('R06')
q,r,delta=native(z,t,lat,J)
with np.load(E/'spills91/guard_r1/out/edits.npz') as f:held=np.isin(r,f['held']).reshape(z.shape)
assert held.sum()==9560
# Four matched stages at exact shared controls. Measure the lowest complete way out.
sl=np.s_[3400:5824,3600:5312]
with np.load(E/'relief81/region_r2/out/terrain.npz') as f:prior=f['base'].astype(float)
t[held]=-1
refs=list(csv.DictReader((E/'spills91/guard_r1/out/inventory.csv').open()))
refs=[row for row in refs if row['disposition']=='diagnostic only']
samples=[]
for tag,terrain in [('foundation',base[sl]),('without_ranges',np.where(mount[sl],base[sl],source[sl])),('v13',source[sl]),('smooth',prior),('rebuilt',z)]:
    field=terrain.astype(float)
    field[t!=0]=z[t!=0]
    h=fill(field.ravel(),t.ravel(),delta)
    for row in refs:
        p=int(row['id'])
        rise=h[p]-field.flat[p]
        if tag=='rebuilt':assert abs(rise-float(row['guarded_rise']))<1e-6
        samples.append(dict(stage=tag,id=p,y=row['y'],x=row['x'],low=field.flat[p],pass_m=h[p],rise=rise))
table('history.csv',samples)
sites=[]
for row in sorted(refs,key=lambda a:-float(a['guarded_rise']))[:12]:
    for role,y,x in [('low',int(row['y']),int(row['x'])),('original_saddle',int(row['saddle_y']),int(row['saddle_x']))]:
        pt=y,x
        sites.append(dict(id=row['id'],role=role,y=y,x=x,base=base[pt],plateau=plateau[pt],range_id=owner[pt],
                          range_ink=mount[pt],lone=alone[pt],corridor=passes[pt],channel=ch[pt],v13=source[pt],rebuilt=z[y-3400,x-3600]))
table('sites.csv',sites)
# Use the signed bed only to confirm receiving identity, never to change the drawing.
# Extend north of the old rim on one continuous parent, without concatenating DEMs.
outcomes=[]
for label,box in [('near',(2850,3650,3900,4700)),('wide',(2400,3100,4200,5150))]:
    a,b,u,v=box;sl=np.s_[a:u,b:v];o=np.array([a,b]);shape=(u-a,v-b)
    water,ink,stage=current(o,shape)
    carr=water==1
    land=water==0
    overlap=carr&signed[sl]
    lab,names,exempt=masks('R06',o,shape)
    hold=exempt.copy()
    hold[3400-a:,max(3600-b,0):]=held[:u-3400,max(0,b-3600):v-3600]
    entry=tuple(np.array([3426,4228])-o)
    assert lab[entry]==4670 and land[entry] and not hold[entry]
    start=np.ravel_multi_index(entry,shape)
    delta=offset[:,0]*shape[1]+offset[:,1]
    region=source[sl].astype(float)
    # Same shoreline datum on each test. The unconditioned pass is a lower bound.
    for variant in ('raw','smooth','avoid_ink'):
        field=region.copy()
        if variant!='raw':field=nd.gaussian_filter(field,np.array([6/2.24,6/1.82]),mode='nearest')
        field[carr]=914.4
        interior=land&~hold&~frame(shape)
        if variant=='avoid_ink':interior&=~ink
        assert interior[entry]
        shore=overlap&nd.binary_dilation(interior,hood)&~frame(shape)
        legal=(interior|shore)
        h,prev=minimax(field.ravel(),start,legal.ravel(),delta)
        candidates=np.flatnonzero(shore.ravel()&np.isfinite(h))
        assert candidates.size
        best=h[candidates].min()
        # At equal pass prefer the crossing nearest the historical receiver.
        ends0=candidates[h[candidates]==best]
        y,x=np.unravel_index(ends0,shape)
        end=ends0[np.argmin((y+a-3095)**2+(x+b-4145)**2)]
        seq=path(prev,end)
        # A connected path must terminate on first entering water.
        seq=seq[:np.where(carr.flat[seq])[0][0]+1]
        assert np.all(land.flat[seq[:-1]]) and overlap.flat[seq[-1]] and not hold.flat[seq].any()
        assert field.flat[seq].max()==best
        reverse=fill(field.ravel(),np.where(shore,1,np.where(interior,0,-1)).ravel(),delta)
        assert abs(reverse[start]-best)<1.e-7
        at=seq[np.argmax(field.flat[seq])]
        endpoint=location(seq[-1],shape,o)
        pts=np.array(np.unravel_index(seq,shape)).T+o
        np.savez_compressed(out/f'{label}_{variant}.npz',yx=pts,height=field.flat[seq],ink=ink.flat[seq])
        loc=tuple(np.array([3095,4145])-o)
        outcomes.append(dict(extent=label,variant=variant,point_body=int(water[loc]),start=float(field[entry]),
             pass_m=float(best),rise=float(best-field[entry]),saddle=location(at,shape,o),contact=endpoint,
             contact_z=float(field.flat[seq[-1]]),mapped=int(ink.flat[seq].sum()),cells=len(seq),
             min_y=int(pts[:,0].min()),max_y=int(pts[:,0].max()),land_below_stage=int((field.flat[seq[:-1]]<914.4).sum()),
             edge_distance=int(np.min(np.minimum(pts-o,np.array([u-1,v-1])-pts))),raw_highest_step=float(np.diff(field.flat[seq]).max())))
        save('north.json',outcomes)
