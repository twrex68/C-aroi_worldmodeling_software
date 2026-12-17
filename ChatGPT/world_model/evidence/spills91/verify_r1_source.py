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

def inventory(name,z,t,origin,lat,J):
    q,r,delta=native(z,t,lat,J)
    free=t.ravel()==0
    pit=np.flatnonzero(free&(q==np.arange(q.size)))
    trapped=free[r]
    lab,labels,reserved=masks(name,origin,z.shape)
    lookup={k:int(((lab==n)&(t>=0)).sum()) for n,k in labels.items() if ((lab==n)&(t>=0)).any()}
    summary=dict(pits=len(pit),trapped=int(trapped.sum()),historical_footprints=lookup,
                 protected_trapped=int((reserved.ravel()&trapped).sum()))
    save(name+'.json',summary)
    if name!='R06':
        assert len(pit)==0
        return
    assert len(pit)==201 and trapped.sum()==927661
    with np.load(E/'shore79/basin_r3/out/regional.npz') as f:ink=(f['stop']&(t==0)).ravel()
    assert ink.sum()==44005 and (ink&trapped).sum()==11508
    with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
        prior=f['base'].astype(float)
        fixed=(t!=0)|nd.binary_dilation(f['cc']==1,hood)
        prior[fixed]=z[fixed]
    old,rr,_=native(prior,t,lat,J)
    oldtraps=free[rr]
    # Independent elevation-only minimax comparison, no imposed epsilon.
    level=fill(z.ravel(),t.ravel(),delta)
    before=fill(prior.ravel(),t.ravel(),delta)
    # Isolate terminals that depend on the extent of the regional crop.
    blocked=t.copy();blocked[blocked==9]=-1
    internal=fill(z.ravel(),blocked.ravel(),delta)
    # All spill candidates, including paths into an adjacent flowing catchment.
    pairs=[]
    ids=np.arange(z.size).reshape(z.shape)
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        i=ids[:z.shape[0]-dy,max(0,-dx):z.shape[1]-max(0,dx)].ravel()
        j=i+dy*z.shape[1]+dx
        m=(r[i]!=r[j])&(trapped[i]|trapped[j])
        pairs.append((i[m],j[m]))
    i,j=[np.concatenate(a) for a in zip(*pairs)]
    zz=z.ravel()
    def length(a,b):
        y,x=np.divmod(a,z.shape[1]);u,v=np.divmod(b,z.shape[1])
        d=J[1,0]*(y-u)+J[1,1]*(x-v)
        l=lat.ravel()
        return 2*metric.RADIUS_KM*np.arcsin(np.sqrt(np.sin((l[a]-l[b])/2)**2+np.cos(l[a])*np.cos(l[b])*np.sin(d/2)**2))
    dist=length(i,j)
    path=length(np.arange(q.size),q)
    links=q.copy()
    while np.any(links!=links[links]):
        path+=path[links]
        links=links[links]
    ridge=np.maximum(zz[i],zz[j])
    def key(a):return (a//z.shape[1]+origin[0])*8192+a%z.shape[1]+origin[1]
    u=key(np.minimum(i,j)).astype('uint64');v=key(np.maximum(i,j)).astype('uint64')
    tie=(u*0x9e3779b97f4a7c15)^(v*0xbf58476d1ce4e5b9)
    def solve(reverse=False,alt=False):
        order=np.lexsort((v,u,~tie if alt else tie,np.round(dist,6),np.round(path[i]+path[j]+dist,6),abs(zz[i]-zz[j]),ridge))
        result=q.copy()
        if reverse:n=connect(result,r,~free,j[::-1].copy(),i[::-1].copy(),len(i)-1-order)
        else:n=connect(result,r,~free,i,j,order)
        assert n==len(pit) and np.array_equal(result[~free],q[~free])
        return result
    routed=solve()
    assert np.array_equal(routed,solve(True))
    alt=ends(solve(alt=True))
    sink=ends(routed)
    assert not free[sink].any()
    assert np.array_equal(sink[~trapped],r[~trapped])
    # Follow actual proposed routes. Higher saddles downstream count as nested.
    local=np.full(z.size,np.inf)
    for side in [i,j]:np.minimum.at(local,r[side],ridge)
    area=abs(np.linalg.det(J))*metric.RADIUS_KM**2*np.cos(lat.ravel())
    def tally(w):return np.bincount(r,weights=w,minlength=r.size)[pit]
    cells=tally(free);a=tally(area*free);marks=tally(ink);prev=tally(oldtraps);protected=tally(reserved.ravel())
    buckets={}
    rows=[];paths={}
    def xy(i):return np.unravel_index(i,z.shape)+origin
    for index,p in enumerate(pit):
        seq=[p]
        while routed[seq[-1]]!=seq[-1]:seq.append(routed[seq[-1]])
        seq=np.array(seq)
        paths[str(p)]=seq
        crest=seq[np.argmax(zz[seq])]
        assert abs(zz[crest]-level[p])<1.e-7
        y,x=xy(p);sy,sx=xy(crest)
        stage=level[p]
        history=('newly_trapped' if prev[index]==0 else 'persistent' if prev[index]==cells[index] else 'mixed')
        # Never infer a naturally closed lake from a depression's size.
        status=('protected_overlap' if protected[index] else 'boundary' if t.flat[sink[p]]==9
                else 'mapped_trace' if marks[index] else history)
        bucket=buckets.setdefault(status,[0,0,0]);bucket[0]+=1;bucket[1]+=int(cells[index]);bucket[2]+=int(marks[index])
        rows.append(dict(id=int(p),y=int(y),x=int(x),status=status,history=history,cells=int(cells[index]),km2=round(a[index],4),
            trace_cells=int(marks[index]),inherited_cells=int(prev[index]),protected=int(protected[index]),
            named=labels.get(lab.flat[p],''),low=zz[p],first_pass=local[p],spill=stage,rise=stage-zz[p],
            prior_rise=before[p]-prior.flat[p],nested=bool(stage>local[p]+1e-8),saddle_y=int(sy),saddle_x=int(sx),
            receiver=int(t.flat[sink[p]]),receiver_y=int(xy(sink[p])[0]),receiver_x=int(xy(sink[p])[1]),
            closed_edge_rise=internal[p]-zz[p],tie_changed=bool(sink[p]!=alt[p]),steps=len(seq)-1,
            reversed_steps=int((np.diff(zz[seq])>0).sum()),peak_step=float(max(0,np.diff(zz[seq]).max()))))
    rows.sort(key=lambda v:-v['cells'])
    with (out/'depressions.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    np.savez_compressed(out/'proposals.npz',**paths)
    np.savez_compressed(out/'changes.npz',at=np.flatnonzero(q!=routed),to=routed[q!=routed])
    summary.update(groups=buckets,over1000km2=int((a>1000).sum()),unprotected_over1000=int(((a>1000)&(protected==0)).sum()),
        nested=sum(int(v['nested']) for v in rows),changed_steps=int((q!=routed).sum()),
        edge_sensitive=int((internal[pit]>level[pit]+1e-8).sum()),prior_trapped=int(oldtraps.sum()),
        tie_receiver_changes=int((t.ravel()[alt[pit]]!=t.ravel()[sink[pit]]).sum()))
    save(name+'.json',summary)
native_controls()
z,t,origin,lat,J=layout('R06')
q,r,delta=native(z,t,lat,J)
free=t.ravel()==0
base=E/'spills91/guard_r1/out'
rows=list(csv.DictReader((base/'inventory.csv').open()))
with np.load(base/'edits.npz') as f:
    proposed=q.copy()
    proposed[f['at']]=f['to']
    held=np.isin(r,f['held'])
assert np.all(held[proposed]==held)
assert np.array_equal(proposed[held],q[held])
protected=ends(proposed)
assert np.array_equal(protected[held],r[held])
assert np.all(t.flat[protected[~held]]>0)
with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
    lake=f['cc']==1;stage=float(f['stage']);wet=f['wet']
    routes={k:f['path'+str(k)] for k in [13,15,18,24,25]}
    shore=nd.binary_dilation(lake,hood)&~wet
with np.load(E/'shore79/basin_r3/out/regional.npz') as f:ink=(f['stop']&(t==0)).ravel()
# Route by physical distance between the low and the fixed lake, only
# where there is positive head and the path remains dry. No depression filling.
test=z.copy()
selected=[]
with np.load(base/'routes.npz') as f:
    assert len(f.files)==198
    for row in rows:
        k=row['id'];p=int(k)
        assert not held[p] or k not in f
        if held[p]:continue
        seq=f[k]
        assert (proposed[seq[:-1]]==seq[1:]).all() and seq[0]==p
        assert np.isclose(z.flat[seq].max()-z.flat[p],float(row['guarded_rise']))
        assert np.all(np.abs(np.diff(np.array(np.unravel_index(seq,z.shape)),axis=1))<=1)
        if t.flat[seq[-1]]!=1 or z.flat[p]<=stage:continue
        mid=seq[1:-1]
        if not len(mid) or not np.all(free[mid]) or not np.all(z.flat[mid]>stage):continue
        if not np.all(shore.flat[mid]|(r[mid]==p)):continue
        y,x=np.unravel_index(seq,z.shape)
        a,b=tr.latlon(y+origin[0],x+origin[1])
        d=np.r_[0.,np.cumsum(metric.gc_km(a[1:],b[1:],a[:-1],b[:-1]))]
        profile=stage+(z.flat[p]-stage)*(1-d[1:-1]/d[-1])
        if np.any(profile>=z.flat[mid]):continue
        test.flat[mid]=np.minimum(test.flat[mid],profile)
        selected.append(p)
changed=test!=z
assert np.all(test[changed]>stage) and not changed.ravel()[held].any() and not changed[t!=0].any()
assert set(np.flatnonzero(shore&(test<stage)))=={routes[24][0],routes[25][0]}
assert np.all(test[lake]==stage)
normal=t.copy();normal[normal>=13]=0
receiver,_,_=native(test,normal,lat,J)
for k,path in routes.items():
    assert (receiver[path[:-1]]==path[1:]).all() and normal.flat[receiver[path[-1]]]==(2 if k>20 else 1)
qt,rt,_=native(test,t,lat,J)
trapped=free[r];now=free[rt]
assert np.array_equal(rt[held],r[held])
stats=dict(selected=selected,changed=int(changed.sum()),peak_cut=float((z-test).max()),newly_trapped=int((now&~trapped).sum()),
    remaining=int(now.sum()),trace_blocked=int((ink&now).sum()),released=int((trapped&~now).sum()),
    changed_class=int((~trapped&(t.flat[r]!=t.flat[rt])).sum()),changed_first=int(((r!=rt)&~trapped).sum()),
    pits=int((free&(qt==np.arange(qt.size))).sum()),recovered_lake=int((trapped&(t.flat[rt]==1)).sum()),
    largest_lake=int(((r==int(rows[0]['id']))&(t.flat[rt]==1)).sum()))
save('local.json',stats)
np.savez_compressed(out/'test_only.npz',cells=np.flatnonzero(changed),trial=test[changed],original=z[changed])
folder=E/'spills91/charts_r1/out'
summary=[]
for k in ['travel2','travel4','relief2','relief4']:
    for row in read(folder/(k+'.json')):
        case=f"{k}_{row['angle']}_{row['phase']}"
        with np.load(folder/(case+'.npz')) as f:
            assert np.all(f['rise']>=0)
            assert int((f['terminal']!=f['native']).sum())==row['different']
            assert len(f['native'])==row['previously_trapped']
            summary.append(row)
with (out/'grids.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
