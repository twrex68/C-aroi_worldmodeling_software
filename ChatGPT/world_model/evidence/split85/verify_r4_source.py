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

from PIL import ImageDraw,ImageFont
from scipy.spatial import cKDTree
def render(z,spacing):
    u,v=np.gradient(z,spacing)
    s=(.67+.58*v-.47*u)/np.sqrt(1+u*u+v*v)
    s=np.clip(.4+.89*s+.22*(s-nd.gaussian_filter(s,6)),.2,1.4)
    return Image.fromarray(np.stack([np.interp(z,[-300,-100,250,500,680,1300,3300],c)*s for c in ([98,138,175,186,192,181,232],[115,143,176,166,155,143,227],[119,133,135,122,113,121,215])],axis=2).clip(0,255).astype('u1'))
panel=Image.new('RGB',(1540,740),'#f8f8f3')
draw=ImageDraw.Draw(panel)
def title(x,y,t,size=18,b=False):
    draw.text((x,y),t,fill='#18373d',font=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',size))
title(25,15,'Riftlands    /    Three waterfall approaches',32,True)
title(25,65,'64 km square per view    •    80 m sampling    •    North up    •    Shared lighting    •    Experimental terrain')
result={}
for i,k in enumerate(sites):
    folder=D/'patch_r3/out'
    with np.load(folder/(k+'.npz')) as f:
        z=f['height'];p=f['path'];t=f['station'];unit=float(f['unit_km']);boundary=f['interface'];base=f['base']
    with np.load(D/'join_r3/out'/(k+'.npz')) as r:
        z=r['height'];channel=r['channel'];ex=r['extension']
    p=p+150
    art=render(z[150:-150,150:-150],unit*1000)
    art.save(out/(k+'.png'))
    h,w=z.shape
    idx=np.arange(z.size).reshape(z.shape)
    edge=np.zeros_like(z,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    q=idx.copy();best=np.zeros_like(z)
    for a in (-1,0,1):
        for b in (-1,0,1):
            if not(a or b):continue
            slope=(z-np.roll(z,(-a,-b),(0,1)))/np.hypot(a,b)
            win=slope>best
            best[win]=slope[win];q[win]=idx[win]+a*w+b
    # Boundary inlets must participate. Disable wrap instead of freezing all edges.
    for y0,x0 in np.argwhere(edge):
        win=(0.,int(idx[y0,x0]))
        for j in range(max(0,y0-1),min(h,y0+2)):
            for l in range(max(0,x0-1),min(w,x0+2)):
                if (j,l)==(y0,x0):continue
                val=(z[y0,x0]-z[j,l])/np.hypot(j-y0,l-x0)
                if val>win[0]:win=(val,int(idx[j,l]))
        q[y0,x0]=win[1]
    pits=int(((q==idx)&~edge).sum())
    seq=idx[tuple(p.T)]
    trace=[seq[0]]
    while not edge.flat[trace[-1]] and len(trace)<len(seq)*2:
        j=q.flat[trace[-1]]
        if j==trace[-1]:break
        trace.append(j)
    zline=z.flat[seq]
    target=values(k)[-1]
    lip=np.flatnonzero(t==0)[0]
    toe=int(np.argmin(abs(t-read(F/"verify_r2/out/checks.json")[k]["gap_km"])))
    d=chain(paths[k]-origin)
    cut=t<=0
    ref=paths[k]-paths[k][-1]
    sc=np.array([dy[paths[k][-1,0]-Y0],dx[paths[k][-1,0]-Y0]])
    off=(p[cut]-w//2)*unit-np.column_stack([np.interp(t[cut],d-d[-1],col) for col in (ref*sc).T])
    result[k]=dict(toe_m=float(zline[toe]),pits=pits,downhill=bool(np.all(np.diff(zline)<0)),crest=float(zline[lip]),drop=float(zline[lip]-zline[toe]),exit=bool(edge.flat[trace[-1]]),last_exit=bool(trace[-1]==ex[-1]),ontrack=bool(channel.flat[trace].all()),hits_lip=bool(seq[lip] in trace),hits_toe=bool(seq[toe] in trace),steps=len(trace),max_offset_km=np.max(abs(off),0).tolist(),height_error=float(abs(zline[lip]-target)))
    result[k]['bypass_km']=min(np.linalg.norm(np.array(np.unravel_index(trace,z.shape)).T-p[lip],axis=1))*unit
    l=25+505*i
    title(l,115,k,23,True)
    panel.paste(art.resize((480,480),Image.Resampling.LANCZOS),(l,155))
    title(l,653,'Crest %.1f m    /    Total drop %.1f m'%(target,target+230),19,True)
    title(l,688,'Bed descends toward '+read(F/'verify_r2/out/checks.json')[k]['window'])
save('readback.json',result)
panel.save(out/'approaches.png')

with np.load(D/'grade_r2/out/terrain.npz') as f:z=f['elevation'];assert np.array_equal(f['mask'],basin)
u,v=np.gradient(z,4012,2825)
sh=np.clip(.55+(.53+.55*v-.4*u)/np.sqrt(1+u*u+v*v)+1.2*(v-u),.4,1.38)
a=np.stack([np.interp(z,[-290,-100,270,560,950,3700],c)*sh for c in ([99,150,171,183,172,225],[116,155,177,157,139,220],[119,145,133,117,118,209])],axis=2).clip(0,255).astype('u1')
im=Image.fromarray(a)
d=ImageDraw.Draw(im)
for k,p in paths.items():
    d.line([(int(x),int(y)) for y,x in p-box],fill='#15547c',width=2)
for k in sites:
    y,x=paths[k][-1]-box
    d.ellipse((x-5,y-5,x+5,y+5),fill='white',outline='#173d52',width=2)
    d.text((x+10,y+5),k,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16),fill='#183947',stroke_width=2,stroke_fill='white')
im.save(out/'region.png')
