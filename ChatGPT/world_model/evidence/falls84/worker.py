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

from PIL import ImageDraw,ImageFont
paths={k:np.array(p)-origin for k,p in read(D/'trace_r1/out/paths.json').items()}
prof={k:np.array(p) for k,p in read(D/'grades_r1/out/profiles.json').items()}
g=read(D/'grades_r1/out/grades.json')
names=['West','Northeast','East']
start=lambda k:prof[k][0,1]
end=lambda k:prof[k][-1,1]
checks={}
for k,v in prof.items():
    assert (np.diff(v[:,0])>0).all() and (np.diff(v[:,1])<0).all()
    assert abs(v[-1,0]-chain(paths[k])[-1])<1e-6
    assert np.all(np.diff(v[:,1].astype('f'))<0)
    checks[k]=dict(length_km=v[-1,0],start=start(k),end=end(k),steps=len(v)-1)
    p=paths[k]
    assert np.all(np.max(abs(np.diff(p,axis=0)),axis=1)==1)
    assert np.all(floor[tuple(p.T)]==k.endswith('Floor'))
assert end('sea')==0 and body[tuple(paths['sea'][-1])]==6
assert np.allclose([start('West'),start('sea'),end('upstream')],g['split'][0],rtol=0,atol=1e-9)
assert {tuple(p) for p in paths['West']}&{tuple(p) for p in paths['sea']}=={tuple(paths['West'][0])}
assert np.array_equal(paths['upstream'][-1],paths['sea'][0])
assert np.array_equal(paths['West'][0],paths['sea'][0])
term=read(A/'check_r2/out/sils.json')
seen=set()
for k,row,window,target in zip(names,contacts,['Sil Noxa','Sil Inferma','Sil Arctinis'],[-2500,-2260,-2180]):
    key=k+'Floor'
    assert np.array_equal(paths[k][-1]+origin,row['yx'])
    assert np.array_equal(paths[key][-1],term[window][0])
    assert start(k)-end(k)>=20 and end(k)>start(key) and end(key)==target
    seq=set(map(tuple,paths[key]))
    assert not seen.intersection(seq)
    seen.update(seq)
    checks[k].update(drop_m=end(k)-start(key),range_m=[end(k)+220,end(k)+280],window=window,approach_m=start(k)-end(k),gap_km=chain([paths[k][-1],paths[key][0]])[-1],rim_cut=g[k]['rim']-end(k))
save('checks.json',checks)
# Compare the notch depth assumption, split height and basin floor independently.
rows=[]
for k in names:
    for v in g[k]['trials']:
        for offset in [-30,0,30]:
            for floor_m in (-280,-250,-220):
                pickup=start(k)+offset
                crest=v['crest']
                rows.append([k,v['label'],pickup,crest,floor_m,crest-floor_m,pickup-crest>=20 and crest<g[k]['rim'] and crest>floor_m])
with (out/'sensitivity.csv').open('w',newline='') as h:
    wr=csv.writer(h);wr.writerow(['site','trial','pickup_m','crest_m','floor_m','drop_m','passes']);wr.writerows(rows)
# Analytical elevation diagram
im=Image.new('RGB',(1190,735),'#f8f8f3');dr=ImageDraw.Draw(im)
def draw(x,y,s,size=18,c='#203a44',bold=False,anchor='la'):
    ft=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if bold else '')+'.ttf',size)
    dr.text((x,y),s,font=ft,fill=c,anchor=anchor)
draw(40,24,'Riftlands   /   Three waterfall elevation trials',32,bold=True)
draw(40,75,'Metres above mean sea level   •   Shared elevation scale   •   Schematic distances   •   Nonbinding',19)
Y=lambda z:round(412-z*.37)
for h in [600,400,200,0,-200]:
    dr.line((90,Y(h),1150,Y(h)),fill='#aac2bd' if h else '#738992',width=1)
    draw(78,Y(h),str(h),16,anchor='rm')
for j,k in enumerate(names):
    x=115+j*354
    draw(x,116,k,24,bold=True)
    high=Y(g[k]['rim']);lip=Y(end(k));low=Y(-230)
    dr.line((x,high,x+274,high),fill='#997446',width=3)
    draw(x,high-25,'Rim  %.0f m'%g[k]['rim'],16,'#75512c')
    dr.line([(x,Y(min(start(k),end(k)+75))),(x+112,lip),(x+112,low),(x+277,low+5)],fill='#046b8e',width=5)
    draw(x+125,lip-29,'Crest  %.0f m'%end(k),18,bold=True)
    draw(x+125,(lip+low)//2-14,'%.0f m drop'%checks[k]['drop_m'],21,'#046b8e',True)
    draw(x+125,low+15,'Floor  −230 m',17)
    draw(x,552,checks[k]['window']+'  →  %.0f m'%end(k+'Floor'),17)
dr.rectangle((36,605,1154,703),fill='#e1eee9')
draw(56,619,'Western split    %.1f m'%start('West'),21,bold=True)
draw(56,659,'One branch descends %.1f m to the crest over %.0f km. The other descends to sea over %.0f km.'%(start('West')-end('West'),checks['West']['length_km'],checks['sea']['length_km']),18)
im.save(out/'trials.png')
