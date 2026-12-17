from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib
from scipy import ndimage as nd
from PIL import Image
E=D.parent;T=E/'tracks15'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p



rec=W/'obligations/records'
auth=read(rec/'lp_geography_20261216/scope.json')

from scipy.spatial import cKDTree
import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from numba import njit
from heapq import heappop,heappush
hood=np.ones((3,3),bool)
Y0,X0=760,1200
sl=np.s_[Y0:4050,X0:4710]
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
tr=NativeTransform.from_json(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json')
B=E/'net82'
folder=B/'survey_r1/out'
with np.load(folder/'source.npz') as f:lbl=f['lbl'][sl].copy();wc=f['wc'][sl].copy();ink=f['ink'][sl].copy()
H,W=wc.shape
n=H*W
def native(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return np.rint(y).astype(int),np.rint(x).astype(int)
def sample(a):
    result=np.empty((H,W),a.dtype)
    for t in range(0,H,128):
        y,x=native(np.arange(t,min(t+128,H))[:,None],np.arange(W)[None,:])
        assert y.min()>=0 and x.min()>=0 and y.max()<a.shape[0] and x.max()<a.shape[1]
        result[t:t+128]=a[y,x].reshape(-1,W)
    return result

with np.load(B/'prep_r1/out/input.npz') as f:
    z=f['v13'].astype(float);cls=f['cls'];rift=f['rim']
with np.load(B/'graph_r2/out/graph.npz') as f:
    group=f['group'];body=f['body'];signed=f['signed']
info=read(B/'graph_r2/out/network.json')
level={int(k):v for k,v in info['levels'].items()}
# Local physical sampling on the registered map.
def latlon(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return tr.latlon(y,x)
row=np.arange(H)
lat,lon=latlon(row,W//2)
dy=metric.gc_km(lat,lon,*latlon(row+1,W//2))
dx=metric.gc_km(lat,lon,*latlon(row,W//2+1))
pitch=np.mean([dy,dx])
wet=body>0
frame=np.zeros_like(wet);frame[[0,-1]]=True;frame[:,[0,-1]]=True


rgb=np.asarray(Image.open(checked(R/auth['source'],auth['sha256'])).convert('RGB'))[sl]
def project(yx):
    return np.rint((M@np.array([yx[1]/2,yx[0]/2,1]))[::-1]-[Y0,X0]).astype(int)

A=E/'water83'
origin=np.array([Y0,X0])
contacts=read(A/'verify_r1/out/contacts.json')
h16=np.load(RF/'heights_v16_20260923_v12/lp_elev_v16.npy',mmap_mode='r')
prev=np.load(B/'land_r3/out/terrain.npy',mmap_mode='r')
ref=np.load(A/'outline_r1/out/reference.npz')
floor=np.zeros_like(wet)
y,x=ref['origin_yx']-origin
m=ref['floor']
floor[y:y+m.shape[0],x:x+m.shape[1]]=m
assert floor.sum()==97892
def chain(p):
    a,b=latlon(*np.array(p).T)
    return np.r_[0.,np.cumsum(metric.gc_km(a[1:],b[1:],a[:-1],b[:-1]))]
def sample16(p):
    y,x=native(*np.array(p).T)
    return h16[y,x].astype(float)

F=E/'falls84'
paths={k:np.array(p) for k,p in read(F/'trace_r1/out/paths.json').items()}
prof={k:np.array(p) for k,p in read(F/'grades_r1/out/profiles.json').items()}
sites=['West','Northeast','East']
g=read(F/'grades_r1/out/grades.json')
box=np.array([1410,3300])
shape=(750,860)
lo=box-origin
crop=np.s_[lo[0]:lo[0]+shape[0],lo[1]:lo[1]+shape[1]]
basin=floor[crop]
assert basin.sum()==97892
def values(k):
    return np.interp(chain(paths[k]-origin),*prof[k].T)
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
def noise(shape,seed,scales):
    rng=np.random.default_rng(seed)
    field=0.
    for sigma,w in scales:
        b=nd.gaussian_filter(rng.normal(size=shape),sigma)
        field=field+w*b/b.std()
    return field

from scipy.interpolate import PchipInterpolator
with np.load(D/'grade_r2/out/terrain.npz') as f:reg=f['elevation']
def render(z,spacing):
    u,v=np.gradient(z,spacing)
    s=(.67+.58*v-.47*u)/np.sqrt(1+u*u+v*v)
    s=np.clip(.4+.89*s+.22*(s-nd.gaussian_filter(s,6)),.2,1.4)
    return Image.fromarray(np.stack([np.interp(z,[-300,-100,250,500,680,1300,3300],c)*s for c in ([98,138,175,186,192,181,232],[115,143,176,166,155,143,227],[119,133,135,122,113,121,215])],axis=2).clip(0,255).astype('u1'))
@njit
def condition(z,seed,basin):
    h,w=z.shape
    a=z.copy()
    seen=seed.copy()
    q=[(0.,np.int64(0))]
    heappop(q)
    for i in np.flatnonzero(seed):heappush(q,(a.flat[i],i))
    while q:
        v,i=heappop(q)
        y,x=divmod(i,w)
        for u in range(max(0,y-1),min(h,y+2)):
            for t in range(max(0,x-1),min(w,x+2)):
                j=u*w+t
                if seen.flat[j] or basin.flat[j]!=basin.flat[i]:continue
                seen.flat[j]=True
                a.flat[j]=max(a.flat[j],v+.01)
                heappush(q,(a.flat[j],j))
    return a
# For comparison, split height corrections between lows and their
# downstream obstructions. A strictly descending parent can carry the
# lower half of the correction through an editable sill.
@njit
def balance(z,upper,seed,basin):
    h,w=z.shape
    v=upper.copy()
    floor=z.copy()
    order=np.argsort(upper.ravel())
    parent=np.full(z.size,-1,np.int64)
    for i in order:
        if seed.flat[i]:continue
        y,x=divmod(i,w);a=1e10
        for u in range(y-1,y+2):
            for t in range(x-1,x+2):
                j=u*w+t
                if basin.flat[i]!=basin.flat[j] or upper.flat[j]>=upper.flat[i]:continue
                if floor.flat[j]<a:parent[i]=j;a=floor.flat[j]
        floor.flat[i]=max(a+.005,z.flat[i]-max(3.,.08*abs(z.flat[i])))
        v.flat[i]=max(floor.flat[i],.5*(z.flat[i]+upper.flat[i]))
    for i in order[::-1]:
        j=parent[i]
        if j>=0 and not seed.flat[j]:v.flat[j]=min(v.flat[j],v.flat[i]-.003)
    return v
summary={}
for ix,k in enumerate(sites):
    lip=paths[k][-1]
    ly=lip[0]-Y0
    sc=np.array([dy[ly],dx[ly]])
    unit=.08;N=801;c=N//2
    y,x=np.mgrid[-c:c+1,-c:c+1]*unit
    r0=lip-box
    coords=np.array([r0[0]+y/sc[0],r0[1]+x/sc[1]])
    coarse=nd.map_coordinates(reg,coords,order=1)
    feather=smooth((32-np.maximum(abs(x),abs(y)))/7)
    # Interpolate the signed distance to the corrected edge.
    sdf=nd.distance_transform_edt(~basin,sampling=sc)-nd.distance_transform_edt(basin,sampling=sc)
    sd=nd.map_coordinates(nd.gaussian_filter(sdf,.62),coords,order=3)
    n=noise(x.shape,850+ix,[(30,.75),(12,.4),(5,.2),(2,.1),(1,.045)])
    f=noise(x.shape,580+ix,[(24,.65),(10,.42),(4,.22),(1,.09)])
    # Curved face, broad outer shoulder, alternating resistant bands.
    t=sd+.45*n
    plain=g[k]['plain']; rim=g[k]['rim']
    high=rim+44*n+16*f-125*smooth(t/25)
    base=-249+18*np.tanh(n+f)
    wall=smooth((t+2.8)/5.6)
    raw=base+(high-base)*(.58*wall+.28*smooth((t+.55)/1.1)+.14*smooth((t+2.3)/.52))
    # One connected, arc-length sampled path through the bridge.
    p=np.vstack([paths[k],paths[k+'Floor']])
    s=chain(p-origin);s-=s[len(paths[k])-1]
    gap=s[len(paths[k])]
    loc=(p-lip)*sc
    sy=PchipInterpolator(s,loc[:,0]);sx=PchipInterpolator(s,loc[:,1])
    tt=np.unique(np.r_[np.arange(-62,60,.018),0.,gap])
    line=np.c_[sy(tt),sx(tt)]
    # Round stair steps in the source without moving the two anchors.
    rawline=line.copy()
    line=nd.gaussian_filter1d(line,175,axis=0,mode='nearest')
    sw=tt[:,None]
    line+=np.column_stack((.48*np.sin(.45*tt+ix)+.25*np.sin(1.04*tt),.72*np.sin(.54*tt)+.25*np.sin(1.25*tt+ix)))*smooth(np.abs(sw)/10)
    delta=rawline-line
    for j in range(2):
        line[:,j]+=np.interp(tt,[-60,-14,0,gap,gap+12,59],[0,0,delta[tt==0,j][0],delta[tt==gap,j][0],0,0])
    ids=np.rint(line/unit).astype(int)+c
    keep=((ids>=0)&(ids<N)).all(1)
    ids,tt=ids[keep],tt[keep]
    # Remove duplicate visits and any short loops at raster bends.
    pos={};seq=[]
    for j,q in enumerate(map(tuple,ids)):
        if q in pos:
            m=pos[q]
            while len(seq)>m+1:del pos[tuple(ids[seq.pop()])]
            if min(abs(tt[j]),abs(tt[j]-gap))<min(abs(tt[seq[m]]),abs(tt[seq[m]]-gap)):seq[m]=j
        else:pos[q]=len(seq);seq.append(j)
    ids=ids[seq];tt=tt[seq]
    assert (np.max(np.abs(np.diff(ids,axis=0)),axis=1)==1).all()
    top=values(k)[-1]
    u=np.clip(tt/gap,0,1)
    frac=.12*u+.58*smooth((u-.09)/.13)+.19*smooth((u-.39)/.09)+.11*smooth((u-.66)/.18)
    h=top-(top+230)*frac
    for cond,key,shift in [(tt<0,k,s[0]),(tt>gap,k+'Floor',gap)]:
        h[cond]=np.interp(tt[cond]-shift,*prof[key].T)
    assert np.all(np.diff(h)<0) and 0 in tt and gap in tt
    track=np.zeros(x.shape,bool);track[tuple(ids.T)]=True
    zbed=np.zeros_like(x);zbed[tuple(ids.T)]=h
    d,near=nd.distance_transform_edt(~track,sampling=unit,return_indices=True)
    nearbed=zbed[tuple(near)]
    # Diffuse the cross-section reference over a scale proportional
    # to channel distance instead of copying nearest station steps.
    for sig in [1.2,3,7,14]:
        a=smooth(d/(sig*unit))
        nearbed+=a*(nd.gaussian_filter(nearbed,sig)-nearbed)
    width=(2.3+.8*np.tanh(n)+.45*np.tanh(f))*(1+.5*smooth((sd+5)/12))
    side=nearbed+np.maximum(.35,(9*np.sqrt(d)+d*(35+8*n))*smooth((sd+4)/6)+.7*d)
    w=smooth(d/width)
    cross=raw*w+(1-w)*side
    cross=nd.gaussian_filter(cross,1.7)
    cross=np.maximum(cross,nearbed+(2+18*d)*(1-w)-1200*w)
    # Continue the same subgrid channel through the regional sampling
    # interface. Save the corrected boundary explicitly for neighbors.
    taper=smooth(d/2.8)
    boundary=cross*(1-taper)+coarse*taper
    z=boundary+feather*(cross-boundary)
    margin=nd.maximum_filter(np.where(track,zbed,-1e4),3)
    z=np.where(~track,np.maximum(z,margin+.35),z)
    boundary=np.where(~track,np.maximum(boundary,margin+.35),zbed)
    z[tuple(ids.T)]=h
    # Preserve bed, open edges and inlet controls while draining adjacent cells.
    locked=track.copy()
    locked[[0,-1]]=True;locked[:,[0,-1]]=True
    before=z.copy()
    dummy=np.zeros_like(locked)
    upper=condition(z,locked,dummy)
    z=condition(balance(z,upper,locked,dummy),locked,dummy)
    z=np.where(~track,np.maximum(z,margin+.35),z)
    z=condition(z,locked,dummy)
    np.savez_compressed(out/(k+'.npz'),height=z,center=lip,unit_km=unit,path=ids,station=tt,bed=h,base=coarse,interface=boundary)
    assert abs(z[c,c]-top)<1e-7
    render(z,unit*1000).save(out/(k+'.png'))
    summary[k]=dict(raised=float((z-before).max()),cut=float((before-z).max()),samples=len(ids),gap=gap,drop=top+230,lip=float(z[c,c]),edge_error=float(np.max(abs((z-boundary)[feather==0]))),min=float(z.min()),max=float(z.max()))
save('patches.json',summary)
