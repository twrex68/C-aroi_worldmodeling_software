"""Nonbinding resolution-independent drainage. Grid sampling as in rotate88."""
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
            if visited[j]:continue
            visited[j]=True
            h[j]=max(z[j],level+.0005)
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

# Native network data and geographic attachment. All inferred links are test data.
def ends(q):
    root=q.copy()
    for _ in range(24):
        nxt=root[root]
        if np.array_equal(nxt,root):return root
        root=nxt
    raise ValueError("cyclic or incomplete network")

@njit
def accumulate(order,q,area):
    for i in order:
        if q[i]!=i:area[q[i]]+=area[i]

def make_network(name):
    z,t,lines,origin=region(name)
    rift=name!='R06'
    c=(np.array(z.shape)-1)/2
    ll,J=affine(origin+c,rift)
    paths={}
    if rift:
        with np.load(E/'erode86/context_r1/out/terrain.npz') as data:
            box=data['origin_yx'];fraction=float(data['west_fraction'])
        job,tag=('trial','free') if name=='travel' else ('floor','relief')
        terrain=np.load(E/f'valley87/{job}_r1/out/{tag}_mid.npy')
        traced=read(E/'falls84/trace_r1/out/paths.json')
        crossings=read(E/'split85/rim_r1/out/joins.json')
        for k in ('upstream','sea','West','Northeast','East'):
            p=np.array(traced[k]+crossings.get(k,[])[1:])
            paths[k]=np.column_stack((p-origin,terrain[tuple((p-box).T)]))
        assert np.array_equal(paths['upstream'][-1],paths['West'][0])
        assert np.array_equal(paths['sea'][0],paths['West'][0])
        splits={'upstream':{'West':fraction,'sea':1-fraction}}
    else:
        for k,p in lines.items():
            t[tuple(p.T)]=1 if k<20 else 2
            paths[str(k)]=np.column_stack((p,z[tuple(p.T)]))
        for side in [t[0],t[-1],t[:,0],t[:,-1]]:side[side==0]=9
        # A lake is a reservoir node, never a pair of independent lakes.
        splits={'lake':{'24':.5,'25':.5}}
    assert all((np.diff(p[:,2])<0).all() for p in paths.values())
    z[t<0]=1.e8
    y,x=np.ogrid[:z.shape[0],:z.shape[1]]
    lat=ll[0]+J[0,0]*(y-c[0])+J[0,1]*(x-c[1])
    q,_=descend(z.ravel(),t.ravel(),offset[:,0]*z.shape[1]+offset[:,1],*(J@offset.T),lat.ravel())
    root=ends(q)
    terminal=t.ravel()[root]
    area=abs(np.linalg.det(J))*metric.RADIUS_KM**2*np.cos(lat.ravel())*(t.ravel()==0)
    total=area.sum()
    accumulate(np.argsort(z.ravel())[::-1],q,area)
    assert np.isclose(area[np.unique(root)].sum(),total)
    # Keep reaches above one physical-area threshold, never recalculate it in grid pixels.
    # Unknown lows and edge exits remain unresolved. Do not invent a connection.
    keep=(area>=250)&(terminal>0)&(terminal!=9)&(t.ravel()==0)
    if rift:
        for k in crossings:
            i=np.ravel_multi_index(tuple(paths[k][-1,:2].astype(int)),z.shape)
            assert t.flat[i]==0 and terminal[i]>0
            while q[i]!=i:
                keep[i]=True
                i=q[i]
    nodes=np.flatnonzero(keep)
    nxt=q[nodes]
    assert np.all(keep[nxt]|(t.ravel()[nxt]>0))
    assert (z.flat[nodes]>z.flat[nxt]).all()
    pins=np.array(np.unravel_index(nodes,z.shape))
    ns=np.array(np.unravel_index(nxt,z.shape))
    # Store separate directed links even if they share one display cell.
    np.savez_compressed(out/(name+'_network.npz'),origin=origin,shape=z.shape,center=c,
        radian_origin=ll,radian_step=J,node=nodes,receiver=nxt,bed=z.flat[nodes],
        downstream=z.flat[nxt],basin=terminal[nodes],area=area[nodes],**{'line_'+k:p for k,p in paths.items()})
    save(name+'_links.json',dict(splits=splits,nodes=len(nodes),unresolved=int(((t.ravel()==0)&(terminal==0)).sum()),
        outlets={k:int(terminal[np.ravel_multi_index(tuple(paths[k][-1,:2].astype(int)),z.shape)]) for k in crossings} if rift else {}))
    return dict(z=z,q=q,terminal=terminal,paths=paths,splits=splits,at=pins,to=ns,ids=nodes)

def projected(graph,index,sh,tg,raw,B):
    # Station samples are interpolated on real edges. Do not interpolate across
    # the terminal jump into a Sil or a water body.
    a,b=graph['at'],graph['to']
    ids=graph['ids']
    z,rec=graph['z'].ravel(),graph['q']
    start=z[ids]
    drop=start-z[rec[ids]]
    last=rec[rec[ids]]==rec[ids]
    drop[last]=0
    rank=graph['terminal'][ids]
    n=max(2,int(np.ceil(2*np.linalg.norm(np.linalg.inv(B),ord=2)*np.sqrt(2))))
    cells=[];levels=[];which=[]
    for step in range(n):
        f=step/n
        cell=np.ravel_multi_index(index(a+(b-a)*f),sh)
        bed=start-drop*f
        ok=(tg[cell]==0)&(bed<=raw[cell])
        cells.append(cell[ok]);levels.append(bed[ok]);which.append(np.flatnonzero(ok))
    cells=np.concatenate(cells);levels=np.concatenate(levels);which=np.concatenate(which)
    # Two competing receivers inside one footprint are not a confluence.
    lo=np.full(len(tg),127,np.int8);hi=np.zeros(len(tg),np.int8)
    np.minimum.at(lo,cells,rank[which]);np.maximum.at(hi,cells,rank[which])
    conflict=lo<hi
    order=np.lexsort((which,levels,cells))
    first=order[np.r_[True,np.diff(cells[order])!=0]]
    chosen=first[~conflict[cells[first]]]
    return cells[chosen],levels[chosen],which[chosen],int(conflict.sum())

def chain_test(graph,back,c,radius,phase,sh):
    # Keep subcell coordinates and true bed levels. Grid addresses are lookup
    # keys, never node identifiers. External feeders use the same unbounded frame.
    chains={}
    for k,p in graph['paths'].items():
        xy=back@(p[:,:2].T-c[:,None])+radius[:,None]-phase
        ij=np.rint(xy).astype(int)
        assert np.allclose(np.linalg.solve(back,xy-radius[:,None]+phase)+c[:,None],p[:,:2].T,rtol=0,atol=1e-8)
        chains[k]=dict(samples=len(p),collapsed=int(np.all(np.diff(ij)==0,axis=0).sum()),
                       outside=int(np.any((ij<0)|(ij>=np.array(sh)[:,None]),axis=0).sum()))
    return chains
from handoff import audit_handoff,assign_channels,partition,ACCEPTED
source=E/'network90/network_r2/out'
def recover(name):
    z,t,lines,origin=region(name)
    data=np.load(source/f'{name}_network.npz')
    assert np.array_equal(origin,data['origin'])
    ids=data['node'];nxt=data['receiver']
    assert np.all(np.diff(ids)>0)
    assert (z.flat[ids]==data['bed']).all() and (z.flat[nxt]==data['downstream']).all()
    assert (z.flat[ids]>z.flat[nxt]).all()
    assert (np.abs(np.array(np.unravel_index(ids,z.shape))-np.array(np.unravel_index(nxt,z.shape)))<=1).all()
    q=np.arange(z.size)
    q[ids]=nxt
    # Independent reconstruction by gathering labels in elevation order.
    if name=='R06':
        for k,line in lines.items():t[tuple(line.T)]=1 if k<20 else 2
    terminal=t.ravel().copy()
    propagate(ids[np.argsort(z.flat[ids])],q,terminal)
    assert (terminal[ids]>0).all() and np.array_equal(terminal[ids],data['basin'])
    paths={k[5:]:data[k] for k in data.files if k.startswith('line_')}
    manifest=read(source/(name+'_links.json'))
    def walk(k,amount):
        p=paths[k]
        assert np.all(np.diff(p[:,2])<0) and amount>0
        assert np.max(abs(np.diff(p[:,:2],axis=0)))<=1
        return amount
    if name=='R06':
        with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
            stage=float(f['stage'])
            wet=f['cc']
            for k,p in paths.items():
                assert np.array_equal(lines[int(k)],p[:,:2]) and np.array_equal(z[tuple(lines[int(k)].T)],p[:,2])
                y,x=lines[int(k)][-1]
                if int(k)<20:assert p[-1,2]>stage and (wet[y-1:y+2,x-1:x+2]==1).any()
                else:assert stage>p[0,2] and (wet[y-1:y+2,x-1:x+2]==3).any()
        inflow=sum(walk(k,1.) for k in ('13','15','18'))
        for f in (.1,.5,.9):
            assert np.isclose(walk('24',inflow*f)+walk('25',inflow*(1-f)),inflow)
    else:
        splits=manifest['splits']['upstream']
        for k in ('West','sea'):assert np.array_equal(paths[k][0],paths['upstream'][-1])
        for f in (.1,splits['West'],.9):
            inflow=walk('upstream',1.)
            assert np.isclose(walk('West',f*inflow)+walk('sea',(1-f)*inflow),inflow)
        for k,receiver in manifest['outlets'].items():
            walk(k,1.)
            i=np.ravel_multi_index(tuple(paths[k][-1,:2].astype(int)),z.shape)
            assert q[i]!=i and terminal[i]==receiver
    return dict(ids=ids,q=q,z=z,paths=paths,terminal=terminal)

@njit
def propagate(order,q,labels):
    for i in order:labels[i]=labels[q[i]]

def experiment(name,pitch):
    z,t,lines,origin=region(name)
    rift=name!='R06'
    c=(np.array(z.shape)-1)/2
    ll,J=affine(origin+c,rift)
    A=np.diag([-1.,np.cos(ll[0])])@J*metric.RADIUS_KM
    inv=np.linalg.inv(A)
    graph=shared[name]
    # Same source stations in all orientations. Exclude contacts, borders and window pits.
    protected=t!=0
    for line in lines.values():protected[tuple(line.T)]=True
    valid=nd.distance_transform_edt(~protected,sampling=np.linalg.norm(A,axis=0))>pitch*3
    iy,ix=np.indices(z.shape)
    valid&=(iy>12)&(ix>12)&(iy<z.shape[0]-13)&(ix<z.shape[1]-13)
    points=np.array(np.where(valid&((iy%3)==1)&((ix%3)==1)))
    del iy,ix
    assert points.shape[1]>500
    # Isolate angular discretisation by holding the local tangent plane fixed.
    grad=np.linalg.solve(A.T,np.stack([v[tuple(points)] for v in np.gradient(z)]))
    aspect=np.degrees(np.arctan2(grad[1],grad[0]))
    sound=np.hypot(*grad)>1e-6
    # Normalize over ordinary ground so deep terminals cannot bleed into the samples.
    weight=(t==0).astype(float)
    field=np.where(t==0,z,0.)
    corners=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])*c
    results=[]
    for angle,phase in [(0,0),(90,0),(0,.5),(11.25,0),(22.5,0),(33.75,0)]:
        a=np.radians(angle)
        co,si=np.round([np.cos(a),np.sin(a)],14)
        rot=np.array([[co,-si],[si,co]])
        B=inv@rot*pitch
        back=rot.T@A/pitch
        radius=np.ceil(np.max(np.abs(corners@back.T),axis=0)).astype(int)+4
        sh=tuple(2*radius+1)
        def index(pts):
            return tuple(np.rint(back@(pts-c[:,None])+radius[:,None]-phase).astype(int))
        y,x=np.ogrid[-radius[0]:radius[0]+1,-radius[1]:radius[1]+1]
        y=y+phase;x=x+phase
        yy=np.round(c[0]+(B[0,0]*y+B[0,1]*x),8)
        xx=np.round(c[1]+(B[1,0]*y+B[1,1]*x),8)
        def sample(f,order=1,fill=0):
            return nd.map_coordinates(f,[yy,xx],order=order,cval=fill)
        target=sample(t,0,-1).astype(np.int16)
        h=sample(field)/np.maximum(sample(weight),1e-12)
        contact=target>0
        h[contact]=sample(z,0)[contact]
        # A tributary hitting the mapped network hands off to its native graph.
        for k,line in lines.items():
            pos=index(line.T)
            target[pos]=k if rift else (1 if k<20 else 2)
            np.minimum.at(h,pos,z[tuple(line.T)])
        if not rift:
            boundary=(target==0)&nd.binary_dilation(target<0,hood)
            target[boundary]=9
        # Treat exterior as absent. The floor drains through Sil windows only.
        h[target<0]=1e8
        lat=(ll[0]+J[0,0]*(yy-c[0])+J[0,1]*(xx-c[1])).ravel()
        del yy,xx
        order=np.lexsort(np.round((rot@offset.T)[::-1],12))
        steps=offset[order]
        delta=steps[:,0]*sh[1]+steps[:,1]
        dy,dx=J@B@steps.T
        angles=np.degrees(np.arctan2(*(rot@steps.T)[::-1]))
        idx=np.ravel_multi_index(index(points),sh)
        tg=target.ravel()
        assert np.all(tg[idx]==0)
        raw=h.ravel()
# Verify all projected links and test transfer without changing a single height.
        f=np.load(source/f'{name}{pitch}_{angle}_{phase}.npz')
        assert np.array_equal(f['station'],points) and np.array_equal(f['shape'],sh)
        cells,links,levels=f['cell'],f['link'],f['bed_z']
        assert np.all(np.diff(cells)>0) and np.all(tg[cells]==0)
        assert np.all(raw[cells]>=levels)
        assert np.all(np.isin(links,graph['ids']))
        z0=z.ravel()
        assert np.all(levels<=z0[links]) and np.all(levels>=z0[graph['q'][links]])
        # Check that every stored link actually crosses its assigned footprint.
        a=np.array(np.unravel_index(links,z.shape))
        b=np.array(np.unravel_index(graph['q'][links],z.shape))
        o=back@(a-c[:,None])+radius[:,None]-phase
        r=back@(b-a)
        center=np.array(np.unravel_index(cells,sh))
        d=center-o
        lower=np.zeros(len(cells));upper=np.ones(len(cells))
        for axis in range(2):
            vel=r[axis];active=np.abs(vel)>1e-10
            assert (np.abs(d[axis,~active])<=.500001).all()
            lo=(d[axis,active]-.500001)/vel[active];hi=(d[axis,active]+.500001)/vel[active]
            lower[active]=np.maximum(lower[active],np.minimum(lo,hi))
            upper[active]=np.minimum(upper[active],np.maximum(lo,hi))
        assert np.all(lower<=upper)
        q,_=descend(raw,tg,delta,dy,dx,lat)
        assert np.array_equal(tg[ends(q)[idx]],f['raw'])
        q,labels=assign_channels(q,tg,cells,graph['terminal'][links])

        root=ends(q)[idx]
        untouched=labels[root]
        assert np.array_equal(h.ravel(),raw)
        status,delivery=audit_handoff(f['native'],untouched)
        assert np.array_equal(untouched,np.load(E/'network90/verify_r1/out'/f'{name}{pitch}_{angle}_{phase}.npz')['untouched'])
        assert np.all(delivery[status!=ACCEPTED]==-1)
        assert np.all(delivery[status==ACCEPTED]==f['native'][status==ACCEPTED])
        if name=='R06':
            for fractions in [[.1,.9],[.5,.5],[.9,.1]]:
                pulse=partition(np.sum(delivery==1),fractions)
                assert np.all(pulse>0) and np.isclose(pulse.sum(),np.sum(delivery==1))
        views={k:f[k] for k in ['raw','bed','shared']}
        views['untouched']=untouched
        expected=f['native']
        good=(expected>0)&(expected!=9)
        unknown=expected==0
        prefix=name+str(pitch)
        if angle==0 and phase==0:base=views
        for key,answer in views.items():
            if angle==90:assert np.array_equal(base[key],answer)
            if phase==0 and angle==0:zero[key]=answer
            keep=good&(answer!=9)&(base[key]!=9)
            rows.append(dict(region=name,pitch_km=pitch,angle=angle,shift=phase,method=key,
                locations=len(idx),native_known=int(good.sum()),native_unresolved=int(unknown.sum()),
                trapped=int((answer==0).sum()),trapped_known=int(((answer==0)&good).sum()),
                matched=int(((expected==answer)&good).sum()),edge_known=int(((answer==9)&good).sum()),
                changed_known=int((good&(answer!=expected)&(answer!=0)&(answer!=9)).sum()),
                assigned_unknown=int((unknown&(answer>0)&(answer!=9)).sum()),
                orientation_pairs=int(keep.sum()),orientation_changes=int((keep&(answer!=base[key])).sum())))
        np.savez_compressed(out/f'{prefix}_{angle}_{phase}.npz',untouched=untouched,station=points,status=status,delivery=delivery)
        with (out/'stations.csv').open('w',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
import csv
rows=[]
native_controls()
for name,pitches in [('travel',[4,2]),('relief',[4,2]),('R06',[6,3])]:
    shared={name:recover(name)}
    for pitch in pitches:
        zero={}
        experiment(name,pitch)


