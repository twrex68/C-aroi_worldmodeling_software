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
box=np.array([1330,3200])
shape=(1260,1040)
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

S=E/'split85'
sea=np.load(B/'land_r3/out/water.npy')[crop]==6
shore=sea&~nd.binary_erosion(sea,hood)
y,x=np.indices(shape)
ry=y+lo[0];rx=x+lo[1]
wy,wx=native(ry,rx)
guide=h16[wy,wx].reshape(shape).astype(float)
base=prev[crop].copy()
sx=dx[crop[0]];sy=dy[crop[0]]
geo=np.array([sy.mean(),sx.mean()])
old=rift[crop]
groups=group[crop]
rows=read(A/'check_r2/out/sils.json')
windows={name:tuple(np.array(rows[name][0])-lo) for name in rows if name.startswith('Sil')}
frame=np.zeros(shape,bool);frame[[0,-1]]=True;frame[:,[0,-1]]=True
edge=~basin&nd.binary_dilation(basin,hood)
trunk=np.zeros(shape,bool)
bed=np.zeros(shape)
for k in ['upstream','sea']+sites:
    p=tuple((paths[k]-box).T)
    trunk[p]=True;bed[p]=values(k)
bridges=read(S/'rim_r1/out/joins.json')
toe=np.zeros(shape,bool)
for k in sites:
    p=tuple((np.array(bridges[k])-box).T)
    bed[p]=np.linspace(g['chosen'][k],-230,len(p[0]))
    trunk[p]=True;toe[p[0][-1],p[1][-1]]=True

from PIL import ImageDraw,ImageFont
import importlib.util
src=D/'erode_r3/out'
with np.load(src/'terrain.npz') as f:
    z=f['height'];pairs=f['pairs'];split=int(f['split']);west=int(f['west']);ocean=int(f['sea']);acc=f['area'];q=f['receiver'].ravel();locked=f['control'];assert np.array_equal(f['mask'],basin)
pilot=np.load(D/'divide_r2/out/restored.npy')
assert np.array_equal(z[locked],pilot[locked]) and acc.min()>0
sil=np.zeros(shape,bool)
for p in windows.values():sil[p]=True
stop=frame|np.isin(body[crop],[1,2,3,4,5,6,7,8])|sil
lat,lon=latlon(ry,rx)
lat=lat.reshape(shape);lon=lon.reshape(shape)
def reroute(z):
    ids=np.arange(z.size).reshape(shape)
    r=np.full(shape,-1,int)
    best=np.zeros(shape)
    for a in [-1,0,1]:
        for b in [-1,0,1]:
            if not (a or b):continue
            step=lambda f:np.roll(f,(-a,-b),(0,1))
            slope=(z-step(z))/(1000*metric.gc_km(lat,lon,step(lat),step(lon)))
            win=slope>best
            r[win]=step(ids)[win];best[win]=slope[win]
    r[stop]=-1
    return r.ravel()
raw=reroute(z)
flat=lambda p:np.ravel_multi_index(tuple((p-box).T),shape)
r=raw.copy();r[pairs[:,0]]=pairs[:,1];r[split]=ocean
assert np.array_equal(r,q)
def trace(t,r):
    seq=[t]
    while r[t]>=0:
        assert z.flat[t]>z.flat[r[t]]
        t=r[t];seq.append(t)
    return np.array(seq)
old={}
with np.load(S/'grade_r2/out/terrain.npz') as f:oldz=f['elevation']
core=np.s_[80:830,100:960]
ans=dict(pits=int(((raw<0)&~stop.ravel()).sum()),overrides=int((raw!=q).sum()),paths={},separate={},raw_upstream_split=bool(split in trace(flat(paths['upstream'][0]),raw)))
routes={}
for k in ['upstream','sea']+sites:
    a=flat(paths[k]);seq=trace(a[0] if k!='West' else west,q)
    hits=np.isin(a,seq)
    end=np.unravel_index(seq[-1],shape)
    dest=next((name for name,p in windows.items() if p==end),'sea' if sea[end] else 'other')
    ans['paths'][k]=dict(hit=bool(hits[-1]),missed=int((~hits).sum()),to=dest,steps=len(seq),raw_hit=bool(a[-1] in trace(a[0] if k!='West' else west,raw)))
    if k in sites and hits[-1]:
        tail=seq[np.where(seq==a[-1])[0][0]:]
        toeid=flat(paths[k+'Floor'][0])
        ans['paths'][k]['toe']=bool(toeid in tail)
        if toeid in tail:
            route=tail[np.where(tail==toeid)[0][0]:]
            routes[k]=(np.array(np.unravel_index(route,shape)).T+box).tolist()
    if k=='upstream':seq=seq[:np.where(seq==split)[0][0]+1] if split in seq else seq
    old[k]=seq
save('routes.json',routes)
def ends(r):
    t=np.where(r<0,np.arange(r.size),r)
    for it in range(23):t=t[t]
    return t
w=ends(q)
ans['floor_sinks']={k:int(np.sum((w==np.ravel_multi_index(v,shape))&basin.ravel())) for k,v in windows.items()}
# Count exterior leakage separately from the wall's own immediate drainage.
cross=(~basin.ravel())&(q>=0)&basin.ravel()[q]
cut=q.copy();cut[cross]=-1
donor=ends(cut)
nongate=cross&~trunk.ravel()
ans['rim']=dict(cross=int(cross.sum()),other_donors=int(((~basin&~edge).ravel()&nongate[donor]).sum()),max_rim_catchment=int(np.max(np.bincount(donor,minlength=z.size)[nongate])))
ans['other_cross_details']=[(int(i),int(j),int(np.bincount(donor,minlength=z.size)[i*shape[1]+j])) for i,j in np.argwhere(nongate.reshape(shape)&(np.bincount(donor,minlength=z.size).reshape(shape)>1))[:12]]
save('audit.json',ans)

def light(a):
    u,v=np.gradient(a,geo[0]*1000,geo[1]*1000)
    return np.clip((.65+.59*v-.48*u)/np.sqrt(1+u*u+v*v),0,1)
def shaded(a):
    b=light(a)
    exposure=np.clip(.34+b+2.5*(b-nd.gaussian_filter(b,5)),.27,1.32)
    out=np.stack([exposure*np.interp(a,[-300,-210,200,550,950,2600,3850],c) for c in ([94,133,173,181,174,158,231],[114,147,180,158,139,150,226],[122,141,139,121,117,146,218])],axis=2).clip(0,255).astype('u1')
    return Image.fromarray(out)
def metrics(a):
    b=light(a)
    # physical cross-sections perpendicular to major drawn approaches
    depth=[]
    for k in sites:
        p=paths[k]-box-[80,100]
        for i in range(4,len(p)-4):
            t=(p[i+3]-p[i-3])*geo
            d=np.round(18*np.array([t[1],-t[0]])/np.linalg.norm(t)/geo).astype(int)
            depth.append(.5*(a[tuple(p[i]+d)]+a[tuple(p[i]-d)])-a[tuple(p[i])])
    return dict(depth_m=float(np.median(depth)),brightness=float((b-nd.gaussian_filter(b,4)).std()))
def straight(paths):
    stats=[]
    for p in paths:
        a=np.diff(p,axis=0)
        pts=np.r_[0,np.where(np.any(np.diff(a,axis=0)!=0,axis=1))[0]+1,len(a)]
        stats.extend(np.linalg.norm(np.diff(p[pts],axis=0)*geo,axis=1)*1000)
    return dict(straight=int((np.array(stats)>30000).sum()),longest_m=float(max(stats)))
before=metrics(oldz);after=metrics(z[core]);control=metrics(pilot[core])
before.update(straight([paths[k+'Floor'] for k in sites]))
if routes:after.update(straight([np.array(p) for p in routes.values()]))
sys.path.insert(0,str(E/'flow74'))
import upstream
flags=upstream.check(before,after,matched_depth_change=after['depth_m']-before['depth_m'],ancestry={'inherited':int(trunk.sum())},coverage=None,protected=all(x['hit'] for x in ans['paths'].values()),holdout=False)
save('review.json',dict(before=before,pre=control,after=after,flags=flags))
def plot(im,offset,lines):
    d=ImageDraw.Draw(im)
    for k,p in lines.items():
        d.line([(int(x),int(y)) for y,x in p-offset],fill='#18496a',width=2)
    for k in sites:
        y,x=paths[k][-1]-offset
        d.ellipse((x-5,y-5,x+5,y+5),fill='white',outline='#163e57',width=2)
        d.text((x+9,y+6),k,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16),fill='#153951',stroke_width=2,stroke_fill='white')
    return im
im=shaded(z)
im.save(out/'height.png')
plot(im,box,{k:np.array(np.unravel_index(v,shape)).T+box for k,v in old.items()}).save(out/'basins.png')
pic=Image.new('RGB',(1770,840),'#faf9f3')
draw=ImageDraw.Draw(pic)
for i,(a,label,ls) in enumerate([(oldz,'Earlier prescribed paths',paths),(z[core],'Eroded regional terrain',{k:np.array(np.unravel_index(v,shape)).T+box for k,v in old.items()})]):
    x=18+875*i
    draw.text((x,20),label,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25),fill='#193942')
    pic.paste(plot(shaded(a),box+[80,100],ls),(x,68))
pic.save(out/'compare.png')
