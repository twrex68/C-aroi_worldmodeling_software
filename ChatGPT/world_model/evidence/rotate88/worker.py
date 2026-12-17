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
            z=f['base'].astype(float)
            rebuild=f['rebuilt']
            fixed=f['marked'].astype(bool)|f['wet'].astype(bool)|nd.binary_dilation(f['cc']==1,hood)
            z[fixed]=rebuild[fixed]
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

def experiment(name,pitch):
    z,t,lines,origin=region(name)
    rift=name!='R06'
    c=(np.array(z.shape)-1)/2
    ll,J=affine(origin+c,rift)
    A=np.diag([-1.,np.cos(ll[0])])@J*metric.RADIUS_KM
    inv=np.linalg.inv(A)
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
    for angle,phase in [(0,0),(22.5,0)]:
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
        conditioned=fill(raw,tg,delta)
        assert conditioned[tg==0].max()<1e7
        plane=(np.round((aspect-angle)/45)*45+angle)%360
        for key,surface in [('raw',raw),('spill',conditioned)]:
            q,direction=descend(surface,tg,delta,dy,dx,lat)
            sinks=q.copy()
            for _ in range(24):
                new=sinks[sinks]
                if np.array_equal(new,sinks):break
                sinks=new
            assert np.all(q[sinks]==sinks)
            labels=tg[sinks[idx]]
            assert np.all(labels>=0)
            if key=='spill':assert np.all(labels>0)
            dirs=direction[idx]
            az=np.where(dirs<0,np.nan,angles[dirs])
            if angle==0 and phase==0:
                if key=='raw':base={}
                base[key]=(labels,az,plane)
            ref,az0,pl0=base[key]
            turn=np.abs((az-az0+180)%360-180)
            if angle==90:
                assert np.array_equal(ref,labels) and np.allclose(np.nan_to_num(turn),0,atol=1e-6)
                assert np.array_equal(np.isnan(az),np.isnan(az0))
            match=(ref!=9)&(labels!=9)
            lift=surface[idx]-raw[idx]
            row=dict(angle=angle,phase=phase,mode=key,n=len(idx),locations=int(np.sum(match)),
                unassigned=int(np.sum(labels==0)),edge=int(np.sum(labels==9)),
                changed=int(np.sum(labels!=ref)),interior_changes=int(np.sum((labels!=ref)&match)),
                turns44=float(np.mean(turn[np.isfinite(turn)]>44.0001)),
                tangent_change=float(np.mean(np.abs((plane[sound]-pl0[sound]+180)%360-180)>1e-6)),
                lifted1=int(np.sum(lift>1)),max_lift=float(lift.max()),
                totals={str(i):int(np.sum(labels==i)) for i in np.unique(labels)})
            results.append(row)
            save(name+str(pitch)+'.json',results)
            np.savez_compressed(out/f'{name}{pitch}_{angle}_{phase}_{key}.npz',station=points,terminal=labels,bearing=az)
    return results


native_controls()
source=E/'rotate88/rotate_r2/out'
summary={}
for pitch in (6,3):
    key='R06'+str(pitch)
    experiment('R06',pitch)
    def get(folder,angle,mode):
        with np.load(folder/f'{key}_{angle}_0_{mode}.npz') as data:
            return data['station'],data['terminal']
    sets=[]
    for folder in [source,out]:
        for angle in [0,22.5]:
            for mode in ['raw','spill']:
                point,t=get(folder,angle,mode)
                if sets:assert np.array_equal(point,prev)
                prev=point
                sets.append(t)
    common=np.all(np.array(sets)!=9,axis=0)
    rebuilt,old=[np.array(d)[:,common] for d in [sets[:4],sets[4:]]]
    def report(t):
        return dict(raw_trapped=float(np.mean(t[0]==0)),raw_rotation=float(np.mean(t[0]!=t[2])),
                    conditioned_rotation=float(np.mean(t[1]!=t[3])))
    summary[key]=dict(n=int(common.sum()),rebuilt=report(rebuilt),original=report(old),
        construction=float(np.mean(rebuilt[1]!=old[1])),construction_rotated=float(np.mean(rebuilt[3]!=old[3])))
    save('contrast.json',summary)
z,t,lines,origin=region('R06')
for k,line in lines.items():t[tuple(line.T)]=1 if k<20 else 2
for edge in [t[0],t[-1],t[:,0],t[:,-1]]:edge[edge==0]=9
delta=offset[:,0]*z.shape[1]+offset[:,1]
h=fill(z.ravel(),t.ravel(),delta)
diff=h-z.ravel()
pos=np.array([3563,4146])-origin
summary['native_control']=dict(peak=float(diff.max()),at_rebuilt_extreme=float(diff.reshape(z.shape)[tuple(pos)]),over100=int((diff>100).sum()))
save('contrast.json',summary)

