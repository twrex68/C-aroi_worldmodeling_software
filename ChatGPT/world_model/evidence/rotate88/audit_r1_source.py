"""Rotation and phase controls for regional drainage. No terrain writes."""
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
            if j<0 or j>=z.size or visited[j]:continue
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


source=E/"rotate88"/'rotate_r2/out'
from itertools import product
keys=['travel4','travel2','relief4','relief2','R066','R063']
rows={key:read(source/(key+'.json')) for key in keys}
def samples(key):
    assert len(rows[key])==12
    data={}
    for r in rows[key]:
        a,p,m=r['angle'],r['phase'],r['mode']
        with np.load(source/f'{key}_{a}_{p}_{m}.npz') as f:
            y,x=f['station']
            idx=y*100000+x
            assert np.all(np.diff(idx)>0)
            t=f['terminal'];b=f['bearing']
            assert len(t)==r['n'] and int(np.sum(t==0))==r['unassigned']
            assert np.sum(t==9)==r['edge']
            if m=='spill':assert np.all(t>0)
            if a==90:
                u,v=data[0,0,m]
                assert np.array_equal(u,t) and np.allclose((v+360)%360,(b+360)%360,equal_nan=True)
            data[a,p,m]=t,b
    return idx,data
def pct(v):return round(100*float(np.mean(v)),3)
for group in [keys[:4],keys[4:]]:
    panel={k:samples(k) for k in group}
    common=panel[group[0]][0]
    for idx,data in panel.values():common=np.intersect1d(common,idx)
    stable=np.ones(len(common),bool)
    frames={}
    for k,(idx,data) in panel.items():
        take=np.searchsorted(idx,common)
        frames[k]={s:(t[take],b[take]) for s,(t,b) in data.items()}
        for t,b in frames[k].values():stable&=t!=9
    assert stable.sum()>500
    metrics={}
    for k,sets in frames.items():
        base=sets[0,0,'spill'][0]
        item=dict(common=len(common),interior=int(stable.sum()))
        for (a,p,m),(t,b) in sets.items():
            ref,refdir=sets[0,0,m]
            u=stable&np.isfinite(b)&np.isfinite(refdir)
            turn=abs((b[u]-refdir[u]+180)%360-180)
            item[f'{a}_{p}_{m}']=dict(switch=pct(t[stable]!=ref[stable]),pits=pct(t[stable]==0),turn44=pct(turn>44),
                from_raw=pct(t[stable]!=sets[a,p,'raw'][0][stable]),settled=int((stable&(t>0)).sum()))
        item['resolution_or_surface']={k2:pct(base[stable]!=v[0,0,'spill'][0][stable]) for k2,v in frames.items()}
        metrics[k]=item
    save(group[0]+'_summary.json',metrics)
    np.savez_compressed(out/(group[0]+'_support.npz'),common=common,stable=stable)

# No interpolation. Count raw inland traps and measure cost of reaching a terminal.
native_controls()
stats={}
for key in ('travel','relief','R06'):
    z,t,lines,origin=region(key)
    for k,line in lines.items():
        t[tuple(line.T)]=k if key!='R06' else (1 if k<20 else 2)
    if key=='R06':
        border=np.zeros(t.shape,bool)
        border[[0,-1]]=True
        border[:,[0,-1]]=True
        t[(t==0)&border]=9
    z[t<0]=1e8
    c=(np.array(t.shape)-1)/2
    ll,J=affine(origin+c,key!='R06')
    dy,dx=J@offset.T
    delta=offset[:,0]*z.shape[1]+offset[:,1]
    lat=ll[0]+J[0,0]*(np.arange(t.shape[0])[:,None]-c[0])+J[0,1]*(np.arange(t.shape[1])[None,:]-c[1])
    q,direction=descend(z.ravel(),t.ravel(),delta,dy,dx,lat.ravel())
    sinks=q.copy()
    for _ in range(23):
        new=sinks[sinks]
        if np.array_equal(new,sinks):break
        sinks=new
    ordinary=t.ravel()==0
    trapped=ordinary&(t.ravel()[sinks]==0)
    h=fill(z.ravel(),t.ravel(),delta)
    diff=h-z.ravel()
    worst=int(np.argmax(diff))
    pos=np.array(np.unravel_index(worst,t.shape))
    report=dict(ordinary=int(ordinary.sum()),pits=int((ordinary&(q==np.arange(q.size))).sum()),
        trapped=int(trapped.sum()),negative=int((ordinary&(z.ravel()<0)).sum()),
        lift=float(diff.max()),where=(origin+pos).tolist(),original=float(z.flat[worst]),
        after=float(h[worst]),above100=int((diff>100).sum()),above1=int((diff>1).sum()))
    if key=='R06':
        with np.load(E/'relief81/region_r2/out/terrain.npz') as f:
            report['pre_rebuild']=float(f['base'].flat[worst])
            report['above100_negative']=int(((diff>100)&(z.ravel()<0)).sum())
            report['above100_source_negative']=int(((diff>100)&(f['base'].ravel()<0)).sum())
            report['negative_terminals']=int(((t>0)&(z<0)).sum())
    else:
        contacts=read(E/'split85/rim_r1/out/joins.json')
        report['dest']={k:int(t.flat[sinks[np.ravel_multi_index(tuple(np.array(v[-1])-origin),t.shape)]]) for k,v in contacts.items()}
    stats[key]=report
    save('native.json',stats)


