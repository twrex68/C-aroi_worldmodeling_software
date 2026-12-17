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
def transport(order,r,flux,s,w,f):
    for i in order[::-1]:
        if i==s:
            flux[w]+=flux[i]*f
            flux[r[i]]+=flux[i]*(1-f)
        elif r[i]>=0:flux[r[i]]+=flux[i]
@njit
def sediment(order,r,z,flux,area,length,locked,acc,s,w,f):
    mind=np.full(z.size,np.inf)
    dep=0.
    for i in order[::-1]:
        j=r[i]
        if j<0:continue
        sl=(z[i]-z[j])/length[i]
        if sl<.004 and not locked[i]:
            supply=max(0.,flux[i]-3.*np.sqrt(acc[i])*sl)
            add=max(0.,min(.32*supply/area[i],.25*(z[i]-z[j]),mind[i]-z[i]-.00001))
            z[i]+=add;dep+=add*area[i];flux[i]-=add*area[i]
        if i==s:
            flux[w]+=flux[i]*f
            flux[j]+=flux[i]*(1-f)
            mind[w]=min(mind[w],z[i])
        else:flux[j]+=flux[i]
        mind[j]=min(mind[j],z[i])
    return dep



import csv
from cearoi_erosion_v4 import incise_implicit
src=E/'test109'
with open(src/'identities.csv',encoding='utf-8-sig') as f:
    hashes={Path(row['file']).name:row['sha256'].lower() for row in csv.DictReader(f) if 'erosion_r3' in row['file']}
def table(name,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def subtree(r,k,order):
    keep=np.zeros(len(r),bool);keep[k]=True
    for i in order:
        if r[i]>=0 and keep[r[i]]:keep[i]=True
    return keep
def setup(file):
    assert digest(file)==hashes[file.name]
    with np.load(file) as data:
        m=data['members'];h=data['before'];lock=data['locked'];r=data['initial'];area=data['area']
    order=np.argsort(h)
    count=np.ones(len(m))
    transport(order,r,count,-1,-1,0.)
    k=np.argmin(abs(count-5500))
    group=subtree(r,k,order)
    idx=np.flatnonzero(group)
    u=np.searchsorted(idx,r[idx]);u[idx==k]=-1
    assert np.all(idx[u[u>=0]]==r[idx[u>=0]])
    y,x=np.divmod(m[idx],6250);y+=1140;x+=750
    lat,lon=tr.latlon(y,x)
    length=1000*metric.gc_km(lat,lon,lat[u],lon[u]);length[u<0]=1
    a=area[idx];b=h[idx].copy();fixed=lock[idx].copy();fixed[u<0]=True
    seq=np.argsort(b)
    count=count[idx]
    local=np.ones(len(idx),bool);cuts=[]
    for i in np.argsort(abs(count-.17*len(idx))):
        if count[i]<.04*len(idx) or count[i]>.27*len(idx) or not local[i] or u[i]<0:continue
        take=subtree(u,i,seq)
        if not local[take].all() or take[u[cuts]].any() or u[i] in u[cuts]:continue
        cuts.append(i);local[take]=False
        if len(cuts)==2:break
    assert len(cuts)==2 and local[u[cuts]].all()
    # Two upstream subtrees deliver to fixed stage ports. Remaining cells
    # discharge into the same downstream anchor at every refinement.
    ports=u[cuts]
    fixed[ports]=True
    acc=a.copy();transport(seq,u,acc,-1,-1,0.)
    assert abs(a[local].sum()+acc[cuts].sum()-a.sum())<1e-6
    pin=fixed|local
    supply=[]
    for t in range(10):
        prior=b.copy()
        incise_implicit(seq,u,b,acc,length,pin,np.full(len(b),7.5),.45,1.)
        mass=(prior-b)*a;total=mass.sum()
        stored=sediment(seq,u,b,mass,a,length,pin,acc,-1,-1,0.)
        assert abs(total-stored-mass[cuts].sum())<1e-6
        supply.append(mass[cuts].copy())
    p=np.searchsorted(np.flatnonzero(local),ports)
    sink=np.flatnonzero(u[local]<0).item()
    info=dict(source=file.stem,cells=len(idx),local=int(local.sum()),km2=float(a.sum()),water=acc[cuts].tolist(),sediment=np.array(supply).tolist(),ports=np.stack([y[ports],x[ports]],1).tolist(),outlet=[int(y[u<0][0]),int(x[u<0][0])],stage=float(b[u<0][0]))
    return (y[local],x[local],b[local],a[local],fixed[local]),p,sink,info

def adjacent(y,x,delta):
    key=y*100000+x
    j=np.argsort(key)
    target=key[:,None]+delta[:,0]*100000+delta[:,1]
    ix=j[np.searchsorted(key[j],target).clip(max=len(y)-1)]
    return np.where(key[ix]==target,ix,-1)
def refine(data):
    y,x,h,a,pin=data
    i,d=np.where((nb:=adjacent(y,x,offset[4:]))>=0)
    j=nb[i,d]
    # One diagonal through each face. Keep the lower endpoint to preserve
    # descent for the competing high corners. No imposed channel cuts.
    my=y[i]+y[j];mx=x[i]+x[j];key=my*100000+mx
    rank=np.lexsort((h[i]+h[j],np.minimum(h[i],h[j]),key))
    take=rank[np.r_[True,np.diff(key[rank])!=0]]
    i=i[take];j=j[take]
    def build(i,j):
        return np.r_[2*y,y[i]+y[j]],np.r_[2*x,x[i]+x[j]],np.r_[h,(h[i]+h[j])/2]
    Y,X,H=build(i,j)
    nb=adjacent(Y,X,offset)
    ok=((nb>=0)&(H[nb]<H[:,None])).any(1)[len(h):]
    # Omit unsupported level midpoints before splitting the parent areas.
    assert np.all(h[i[~ok]]==h[j[~ok]])
    i=i[ok];j=j[ok]
    Y,X,H=build(i,j)
    part=a/(1+.5*np.bincount(np.r_[i,j],minlength=len(h)))
    A=np.r_[part,.5*(part[i]+part[j])]
    assert abs(A.sum()-a.sum())<1e-6
    return Y,X,H,A,np.r_[pin,pin[i]&pin[j]]
def geometry(data,factor,sink):
    y,x,h,a,pin=data
    nb=adjacent(y,x,offset)
    lat,lon=tr.latlon(y/factor,x/factor)
    D=1000*metric.gc_km(lat[:,None],lon[:,None],lat[nb],lon[nb])
    D[nb<0]=np.inf
    assert D.min()>0
    def route(z):
        grade=(z[:,None]-z[nb])/D
        d=grade.argmax(1);ii=np.arange(len(z));r=nb[ii,d]
        assert np.array_equal(np.flatnonzero(grade[ii,d]<=0),[sink])
        r[sink]=-1
        return r,D[ii,d],d
    return route,nb,D
inputs={}
paths=[src/'erosion_r3/out'/f'{n}.npz' for n in ('s173a5_4','s173a5_2','s173a5_6','s461a20_4','s461a20_2')]

def light(a):
    u,v=np.gradient(a,geo[0]*1000,geo[1]*1000)
    return np.clip((.65+.59*v-.48*u)/np.sqrt(1+u*u+v*v),0,1)
def shaded(a):
    b=light(a)
    exposure=np.clip(.34+b+2.5*(b-(nd.gaussian_filter(b*support,5)/nd.gaussian_filter(support.astype(float),5).clip(min=1e-10))),.27,1.32)
    out=np.stack([exposure*np.interp(a,[-300,-210,200,550,950,2600,3850],c) for c in ([94,133,173,181,174,158,231],[114,147,180,158,139,150,226],[122,141,139,121,117,146,218])],axis=2).clip(0,255).astype('u1')
    return Image.fromarray(out)



from PIL import Image
base=E/'nest110/nested_r1/out'
work=E/'slope111/form_r1/out'
rows=[]
for name,info in read(base/'inputs.json').items():
    for f in (2,4):
        with np.load(base/f'{name}_{f}_base.npz') as b:
            y,x,h,a,pin=[b[k] for k in ['y','x','h','a','pin']]
        lat,lon=tr.latlon(y/f,x/f)
        Y=y-y.min();X=x-x.min()
        occupied=np.zeros((Y.max()+1,X.max()+1),bool)
        occupied[Y,X]=True
        support=nd.binary_erosion(occupied,hood)
        nearest=nd.distance_transform_edt(~occupied,return_distances=False,return_indices=True)
        nb=adjacent(y,x,offset*f)
        ports=[np.flatnonzero((y==i*f)&(x==j*f)).item() for i,j in info['ports']]
        supply=a.copy();supply[ports]+=info['water']
        for mode in ('shared','uplift317','uplift853','ridges317','ridges853'):
            stem=f'{name}_{f}_{mode}'
            parent=base if mode=='shared' else work
            initial=h if mode=='shared' else np.load(parent/(stem+'.npy'))
            with np.load(parent/(stem+'.npz')) as b:
                z,r,acc=[b[k] for k in ['z','r','acc']]
            sink=np.flatnonzero(r<0).item();good=r>=0
            assert z[sink]==info['stage'] and np.array_equal(z[pin],h[pin])
            assert np.all(z[good]>z[r[good]])
            assert np.allclose(acc,supply+np.bincount(r[good],acc[good],minlength=len(z)),rtol=1e-10)
            assert abs(acc[sink]-info['km2'])<1e-6
            with open(parent/'results.csv') as fp:
                record,=[v for v in csv.DictReader(fp) if v['step']=='10' and v['mode']==mode and v['group']=='mobile' and v['source']==name and int(v['factor'])==f]
            assert abs((initial-z)@a+np.sum(info['sediment'])-float(record['outflow']))<1e-5
            # Same light and exposure as valley87. Nearest extension only
            # supports the filter. Mask the one-cell gradient rim.
            grid=np.zeros_like(occupied,float);grid[Y,X]=z
            geo=[np.median(metric.gc_km(lat,lon,*tr.latlon((y+i)/f,(x+j)/f))) for i,j in [(1,0),(0,1)]]
            image=shaded(grid[tuple(nearest)])
            image.paste((38,43,47),mask=Image.fromarray((~support).astype('uint8')*255))
            image.save(out/(stem+'.png'))
            rgb=np.asarray(image)[Y,X,:3].astype(float)
            valid=support[Y,X]
            ids=np.flatnonzero((acc>=10)&(acc<=100)&~pin&valid&(nb>=0).all(1))
            dy=y[r[ids]]-y[ids];dx=x[r[ids]]-x[ids]
            d=(offset[None,:,:]==np.stack([-dx,dy],1)[:,None,:]).all(2).argmax(1)
            sides=nb[ids[:,None],np.stack([d,7-d],1)]
            keep=valid[sides].all(1)
            ids=ids[keep];sides=sides[keep]
            both=np.zeros(len(z),bool)
            both[ids]=(z[sides].min(1)-z[ids]>=1.)
            length=metric.gc_km(lat,lon,lat[r],lon[r])
            span=np.zeros(len(z))
            for i in np.argsort(z):
                if both[i] and both[r[i]]:span[i]=span[r[i]]+length[i]
            contrast=np.abs(np.diff(rgb[sides],axis=1)).mean((1,2))
            rows.append(dict(source=name,factor=f,mode=mode,n=len(ids),both=float(both[ids].mean()),continuous2km=float(np.mean(span[ids]>=2)),median_rgb=float(np.median(contrast)),p90_rgb=float(np.percentile(contrast,90)),distinct=float(np.mean(contrast>=3))))
            table('check.csv',rows)


