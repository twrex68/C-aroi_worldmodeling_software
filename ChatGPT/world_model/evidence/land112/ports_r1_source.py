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

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
base=E/'nest110/nested_r1/out'
reference=read(base/'inputs.json')
@njit
def grade_field(goal,h,locked,nb,D):
    z=np.full(len(h),np.inf)
    heap=[(0.,np.int64(0))];heappop(heap)
    for i in np.flatnonzero(locked):
        z[i]=h[i];heappush(heap,(z[i],i))
    while heap:
        v,i=heappop(heap)
        if v!=z[i]:continue
        for k in range(8):
            j=nb[i,k]
            if j<0 or locked[j]:continue
            candidate=max(goal[j],v+.00004*D[i,k])
            if candidate<z[j]:
                z[j]=candidate;heappush(heap,(candidate,j))
    return z


rows=[]
def test(data,p,sink,info,f,mode):
    y,x,h,a,pin=data
    route,nb,D=geometry(data,f,sink)
    z=h.copy();runoff=a.copy();runoff[p]+=info['water']
    rate=np.full(len(z),7.5)
    total=deposited=received=exported=0.
    banks=adjacent(y,x,offset*f)
    ii=np.arange(len(z))
    def section(ids,direction):
        cross=offset[direction][:,::-1]*[-1,1]
        left=(cross[:,None]==offset).all(2).argmax(1)
        sides=banks[ids[:,None],np.stack([left,7-left],1)]
        diff=z[sides]-z[ids,None]
        assert sides.min()>=0
        u=(z[nb[:,6]]-z[nb[:,1]])/(D[:,6]+D[:,1])
        v=(z[nb[:,4]]-z[nb[:,3]])/(D[:,4]+D[:,3])
        light=np.clip((.65+.59*v-.48*u)/np.sqrt(1+u*u+v*v),0,1)
        good=(nb[sides]>=0).all((1,2))
        return dict(n=len(ids),both1=float(np.mean(diff.min(1)>=1)),positive=float(np.mean(diff.min(1)>0)),paired=float(diff.mean()),contrast=float(abs(np.diff(light[sides[good]],axis=1)).mean()))
    for t in range(11):
        r,L,d=route(z);order=np.argsort(z)
        acc=runoff.copy();transport(order,r,acc,-1,-1,0.)
        assert abs(acc[sink]-info['km2'])<1e-6
        if t in (0,10):
            ids=np.flatnonzero((acc>=10)&(acc<=100)&(~pin)&(banks>=0).all(1))
            if t==0:
                initial=r.copy()
                if f==1:info['sites']=ids.tolist();info['dirs']=d[ids].tolist()
            for group,sites,dirs in [('fixed',np.array(info['sites']),np.array(info['dirs'])),('mobile',ids,d[ids])]:
                rows.append(dict(source=info['source'],factor=f,mode=mode,step=t,group=group,**section(sites,dirs),reroutes=int((r!=initial).sum()),gross=total,inflow=received,deposited=deposited,outflow=exported,median_spacing_m=float(np.median(D[:,4]))))
        if t==10:break
        before=z.copy()
        incise_implicit(order,r,z,acc,L,pin,rate,.45,1.)
        flux=(before-z)*a;total+=flux.sum()
        if mode!='local':
            flux[p]+=info['sediment'][t];received+=sum(info['sediment'][t])
        stable=pin.copy()
        stable[r[pin&(r>=0)]]=True;stable[initial[pin&(initial>=0)]]=True
        if mode=='bypass':transport(order,r,flux,-1,-1,0.)
        else:deposited+=sediment(order,r,z,flux,a,L,stable,acc,-1,-1,0.)
        exported+=flux[sink]
        assert abs(total+received-deposited-exported)<1e-5
        assert np.array_equal(z[pin],h[pin]) and (z[r>=0]>z[r[r>=0]]).all()
    table('results.csv',rows)
    np.savez_compressed(out/f"{info['source']}_{f}_{mode}.npz",z=z,r=r,acc=acc)


@njit
def contributing(z,stop,area,dy,dx):
    # Provisional catchments span all donor, receiver and adjacent land.
    m,n=z.shape;flat=z.ravel();seen=stop.ravel().copy()
    queue=[(0.,np.int64(0))];heappop(queue)
    for i in np.flatnonzero(seen):heappush(queue,(flat[i],i))
    g=flat.copy()
    while queue:
        h,i=heappop(queue)
        for v in range(max(-1,-i//n if i>=n else 0),min(2,m-i//n)):
            for u in range(max(-1,-(i%n)),min(2,n-i%n)):
                j=i+n*v+u
                if not seen[j]:
                    g[j]=max(flat[j],h+.0001)
                    seen[j]=True
                    heappush(queue,(g[j],j))
    q=np.full(g.size,-1,np.int64)
    for i in np.flatnonzero(~stop.ravel()):
        best=0.
        for v in range(-1,2):
            for u in range(-1,2):
                j=i+n*v+u
                if g[j]>=g[i]:continue
                slope=(g[i]-g[j])/np.hypot(v*dy,u*dx)
                if slope>best:best=slope;q[i]=j
        assert q[i]>=0
    transport(np.argsort(g),q,area,-1,-1,0.)
    return area.reshape(z.shape)

def interfluves(z,mobile,spacing,a,crest):
    stop=mobile<.5
    stop[[0,-1]]=True;stop[:,[0,-1]]=True
    discharge=contributing(z,stop,a.copy(),spacing[0],spacing[1])
    channels=(discharge>=10)&~stop
    dist=nd.distance_transform_edt(~channels,sampling=spacing)
    sides=5*np.tanh(dist/2.5)**1.3*(1+.18*crest)
    return nd.gaussian_filter(sides,.55)*mobile

def extend_adjustment(field,mask,change,weight,f):
    # Extend the change along the outer normal over a native-cell halo.
    outside=~mask
    distance,ix=nd.distance_transform_edt(outside,return_indices=True)
    tmp=np.zeros_like(field);tmp[mask]=change
    extension=tmp[tuple(ix)]
    blend=nd.gaussian_filter(extension,.65*f)
    t=(distance/(2.5*f)).clip(0,1)
    taper=1-t*t*(3-2*t)
    amount=(extension*(1-t)+blend*t)*taper*weight
    field[outside]+=amount[outside]

@njit
def fit_residual(v,fixed,active,iterations):
    # Relax curvature around the full set of constraints. Work on the
    # residual only, so free terrain keeps its independent fine structure.
    w=v.shape[1];u=v.ravel();anchor=fixed.ravel()
    for it in range(iterations):
        for j in active:
            if anchor[j]:continue
            cross=u[j+1]+u[j-1]+u[j+w]+u[j-w]
            diag=u[j+1+w]+u[j+1-w]+u[j-1+w]+u[j-1-w]
            far=u[j+2]+u[j-2]+u[j+2*w]+u[j-2*w]
            u[j]=(8*cross-2*diag-far+.8*cross)/23.2
    return v

regions=E/'land112/regions_r1/out'
def terrain(name,data,p,sink,info,f,number):
    y,x,h,a,pin=data
    with np.load(regions/(name+'.npz')) as b:
        raw=b['z'];o=b['origin'];control=b['lock']
        dy,dx=b['donory']-o[0],b['donorx']-o[1]
    assert np.array_equal(raw[y-o[0],x-o[1]],h)
    # Attribute the remaining artifact to old generated perimeter samples.
    # Preserve real controls, ports, terminal and all protected P4 starts.
    with np.load(E/'divide98/wide_r1/out/input.npz') as g:
        gy,gx=np.unravel_index(g['p4'],g['edit'].shape);gy+=g['origin'][0];gx+=g['origin'][1]
    must=control[y-o[0],x-o[1]]|np.isin(y*100000+x,gy*100000+gx)
    must[p]=True;must[sink]=True
    assert pin[must].all()
    pin=must
    local=np.zeros_like(raw,bool);local[y-o[0],x-o[1]]=True
    upstream=np.zeros_like(local);upstream[dy,dx]=True;upstream[local]=False
    assert upstream.sum()+len(h)==info['cells']
    # One global physical field, no local extent, sample order or outlet phase.
    shape=tuple((np.array(raw.shape)-1)*f+1)
    iy,ix=np.indices(shape)
    lat,lon=tr.latlon(iy.ravel()/f+o[0],ix.ravel()/f+o[1])
    phi=np.radians(lat);theta=np.radians(lon)
    point=metric.RADIUS_KM*np.stack((np.cos(phi)*np.cos(theta),np.cos(phi)*np.sin(theta),np.sin(phi)))
    rng=np.random.default_rng(number)
    def component(scale):
        w=rng.normal(size=(10,3));w/=np.linalg.norm(w,axis=1)[:,None]
        w*=2*np.pi*rng.uniform(.8,1.35,(10,1))/scale
        v=np.zeros(point.shape[1])
        for u,phase in zip(w,rng.uniform(0,2*np.pi,len(w))):v+=np.sin(u@point+phase)
        return (v/np.sqrt(5.)).reshape(shape)
    broad=component(15);fine=component(5)
    def sample(z):
        return nd.map_coordinates(z,[iy/f,ix/f],order=3,mode='reflect')
    # Remove drawing-pixel terraces before subdivision. Limit bleed from
    # nonland. Retain fixed controls exactly on their registered nodes.
    mobile=(~control).astype(float)
    def blur(z):return nd.gaussian_filter(z,1.15)
    smooth=blur(raw*mobile)/blur(mobile).clip(min=1e-12)
    smooth[control]=raw[control]
    substrate=sample(smooth)
    mobility=sample(mobile).clip(0,1)
    rise=2.5*(1+np.tanh(.8*broad+.35*fine))
    field=substrate+rise*mobility
    field[::f,::f][control]=raw[control]
    pitch=[np.median(metric.gc_km(lat,lon,*tr.latlon((iy.ravel()+j)/f+o[0],(ix.ravel()+k)/f+o[1]))) for j,k in [(1,0),(0,1)]]
    field+=interfluves(field,mobility,pitch,tr.cell_area_km2(lat),np.tanh(broad))
    field[::f,::f][control]=raw[control]
    # Partition full cells by the native footprint, including tied edge
    # points. Keep every original center first for fixed transect indices.
    parent=np.full(raw.shape,-1,int);parent[y-o[0],x-o[1]]=np.arange(len(h))
    owner=np.full(shape,-1,int)
    for j in range(-f//2,f//2+1):
        for k in range(-f//2,f//2+1):
            owner[(y-o[0])*f+j,(x-o[1])*f+k]=np.arange(len(y))
    mask=owner>=0
    extra=np.flatnonzero(mask&((iy%f!=0)|(ix%f!=0)))
    I=np.r_[(y-o[0])*f,iy.flat[extra]];J=np.r_[(x-o[1])*f,ix.flat[extra]]
    assert len(I)==mask.sum()
    Y=I+o[0]*f;X=J+o[1]*f
    par=owner[I,J];part=tr.cell_area_km2(lat.reshape(shape)[I,J])
    A=part*a[par]/np.bincount(par,part)[par]
    assert np.allclose(np.bincount(par,A),a)
    locked=np.r_[pin,np.zeros(len(extra),bool)]
    # Only the initial escape chain from an immutable height needs
    # certification. Fill every other level sample by the shared solve.
    route,_,_=geometry(data,1,sink);r=route(h)[0]
    keep=pin.copy()
    for i in np.argsort(h)[::-1]:
        if keep[i] and r[i]>=0:keep[r[i]]=True
    chain=np.flatnonzero(keep&(r>=0))
    cap=np.full(shape,np.inf)
    for t in range(f):
        j=r[chain]
        U=I[chain]+(y[j]-y[chain])*t;V=J[chain]+(x[j]-x[chain])*t
        assert mask[U,V].all()
        np.minimum.at(cap,(U,V),h[chain]+(h[j]-h[chain])*t/f)
    cap[I[sink],J[sink]]=h[sink]
    frozen=np.isfinite(cap[I,J])
    goal=field[I,J].copy()
    anchors=cap[I,J]
    # A smooth residual around retained paths avoids a vertical seam.
    hit=np.isfinite(cap)
    def filt(v):return nd.gaussian_filter(v,1.05*f)
    residual=filt(np.where(hit,cap-field,0.))/filt(hit.astype(float)).clip(min=.035)
    block=hit.copy();block[::f,::f]|=control
    residual*=mobility
    residual[::f,::f][control]=0.
    residual[hit]=cap[hit]-field[hit]
    free=nd.distance_transform_edt(~hit)<4*f
    free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
    field+=fit_residual(residual,block,np.flatnonzero(free),4*f*f)
    field[::f,::f][control]=raw[control]
    field[hit]=cap[hit]
    before=field[I,J]
    route,nb,D=geometry((Y,X,before,A,locked),f,sink)
    z=grade_field(before,anchors,frozen,nb,D)
    route(z)
    # Refit interfluves on the connected local pilot, before final grade.
    pilot=field.copy();pilot[I,J]=z
    relief=interfluves(pilot,mobility,pitch,tr.cell_area_km2(lat),np.tanh(fine))
    taper=nd.distance_transform_edt(~hit,sampling=pitch)
    relief*=np.tanh(taper/1.3)**1.3
    field+=relief
    field[::f,::f][control]=raw[control]
    before=field[I,J]
    z=grade_field(before,anchors,frozen,nb,D)
    route(z)
    boundary=mask&~nd.binary_erosion(mask,hood)
    shared=locked|boundary[I,J]
    change=np.zeros_like(field);change[I,J]=z-before
    extend_adjustment(field,mask,change[mask],mobility,f)
    field[::f,::f][control]=raw[control]
    assert np.isfinite(field).all() and np.isfinite(z).all() and np.array_equal(z[locked],h[pin])
    assert np.array_equal(field[::f,::f][control],raw[control])
    return (Y,X,z,A,shared),dict(required=locked,field=field,origin=o,raw=raw,control=control,local=local,upstream=upstream,substrate=substrate[I,J],pre=before,frozen=frozen)
for file in paths:
    data,p,sink,info=setup(file)
    name=file.stem
    for k,v in info.items():assert v==reference[name][k]
    info=reference[name]
    for f in [2,4]:
        for seed in (317,853):
            result,meta=terrain(name,data,p,sink,info,f,seed)
            y,x,h,a,pin=result
            mode='land'+str(seed)
            np.savez_compressed(out/f'{name}_{f}_{mode}_base.npz',y=y,x=x,h=h,a=a,pin=pin,**meta)
            test(result,p,sink,info,f,mode)




