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
declared.require_inside('lp',[3400,3600,5824,5312],root=R)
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


from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric
box=[3400,3600,5824,5312]
y0,x0,y1,x1=box
sl=np.s_[y0:y1,x0:x1]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
prior=np.load(source('parent'),mmap_mode='r')[sl].astype(float)
base=np.load(checked(RF/'cont_elev_lp_rf1.npy','dd36da3654dddf225ad07e858a7a21edb8ab5e9f200db6581389cb329f1ee1cc'),mmap_mode='r')[sl].astype(float)
with np.load(source('partition')) as f:
    cls=f['cls'][sl]; lake=(cls==2)&(f['lake_id'][sl]==4)
with np.load(source('blocks')) as f:blocks=f['instance']
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=D.parents[1]/'obligations/records'
new=read(rec/'lp_r06_20261215/OUTLET.json')
checked(rec/'lp_authored_rivers_20261215/author_map.png',read(rec/'lp_authored_rivers_20261215/registration.json')['source_sha256'])
network=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
lines=[np.asarray(e['native_yx'])-[y0,x0] for e in network['edges'] if e['id'] in ('ink-06-e01','ink-07-e01') and e['flow']['upstream_node']==e['from_node']]
assert len(lines)==2 and new['retired']=='ink-10-e01'
lines.append(np.asarray(new['native_yx'])-[y0,x0])
land=cls>=4
H,W=land.shape
def raster(line):
    p=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(a-b)*4)) for a,b in zip(line,line[1:])])
    r=np.rint(p).astype(int)
    return r[np.r_[True,np.any(np.diff(r,axis=0),axis=1)]]

from world_model.production_research.channel_network import connected_surface
from world_model.evidence.flow74.regional import areas,accumulate
sys.path.insert(0,str(E/'flow74'))
from world_model.evidence.source76.channel import choose
from itertools import groupby
checked(rec/'lp_mega_rivers_20261127/author_map.png','c8924255a18c2c273e13df8bc7f133f5388fa323c885dde90ce93060de135450')
assert np.all(np.isfinite(base[land])) and np.all(np.isfinite(prior[land]))
n=H*W
ids=np.arange(n)
rim=np.zeros_like(land)
rim[[0,-1]]=True
rim[:,[0,-1]]=True
shore=np.array([c['water'] for c in new['contacts']])-[y0,x0]
pool,mouth=shore@np.array([W,1])
assert lake.flat[pool] and cls.flat[mouth]==0
routes=[]
for pts in lines:
    path=raster(pts)
    assert land[tuple(path.T)].all()
    # Collapse revisits to the same native cell at map scale, preserving order.
    order=list(dict.fromkeys((path@np.array([W,1])).tolist()))
    routes.append(np.array(order))
seq=[int(v) for v,g in groupby(blocks[(routes[2]//W+y0)//96,(routes[2]%W+x0)//96])]
assert seq==new['district_sequence']
allmarks=np.concatenate(routes)
assert len(np.unique(allmarks))==len(allmarks)
marks=np.zeros_like(land)
marks.flat[allmarks]=True
dist=nd.distance_transform_edt(~marks)
terminal=rim|~land|marks
lat,lon=tr.latlon(np.arange(y0,y1)[:,None],np.arange(x0,x1)[None,:])
weights=areas(tr,metric.RADIUS_KM,np.arange(y0,y1+1)-.5,np.arange(x0,x1+1)-.5)*land.ravel()
edges=[]
for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
    a=np.s_[0:H-dy,max(0,-dx):W-max(dx,0)]
    b=np.s_[dy:H,max(0,dx):W-max(-dx,0)]
    edges.append((a,b,metric.gc_km(lat[a],lon[a],lat[b],lon[b])))
# Signals beyond the three registered branches are an independent coverage screen.
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
with np.load(E/'atlas14/ink_r1/out/observations.npz') as obs:
    oy,ox=np.where(obs['source_mask'])
obsxy=np.rint(np.linalg.solve(M[:,:2],np.array([ox,oy])-M[:,2,None])[::-1].T*2-[y0,x0]).astype(int)
obsxy=np.unique(obsxy[((obsxy>12)&(obsxy<[H-12,W-12])).all(axis=1)],axis=0)
obsxy=obsxy[land[tuple(obsxy.T)]&(dist[tuple(obsxy.T)]>12)]
save('controls.json',dict(districts=seq,branches=[len(a) for a in routes],supplemental_ink=len(obsxy),shape=[H,W]))
def connect(q):
    # Abstract water transfers only, not inferences of bed or shoreline elevations.
    q[lake.ravel()]=pool
    q[pool]=routes[2][0]
    for i,route in enumerate(routes):
        q[route[:-1]]=route[1:]
        q[route[-1]]=pool if i<2 else mouth
    return q
def ends(q):
    r=q.copy()
    for _ in range(n.bit_length()):
        new=q[r] if _==0 else r[r]
        if np.array_equal(new,r):break
        r=new
    assert (q[r]==r).all()
    return r
free=land&~terminal
# Same boundary proxy in both arms. No old paths or water grades are hard-coded.
# Bound all routing outside the authored graph at first water or the crop edge.

from scipy.spatial import cKDTree
from world_model.evidence.e024rake47.survey import drainage
with np.load(checked(RF/'uplift_field_20260927_v2_lp/lp_uplift_field.npz','e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')) as f:
    start=f['z_start'][sl].astype(float)
assert np.isfinite(start[land]).all()
dense=routes
def thin(path):
    # Keep ends and both sides of every district crossing. Pins every ~10 native cells.
    district=blocks[(path//W+y0)//96,(path%W+x0)//96]
    changes=np.flatnonzero(np.diff(district))
    return path[np.unique(np.r_[0,len(path)-1,np.arange(0,len(path),10),changes,changes+1])]
sparse=list(map(thin,dense))
def blur(z):
    return nd.gaussian_filter(np.where(land,z,0.),5.)/np.maximum(1.e-6,nd.gaussian_filter(land.astype(float),5.))
def analyze(name,z,paths,legacy=False):
    global routes
    routes=paths
    pins=np.concatenate(paths)
    mask=np.zeros_like(land)
    mask.flat[pins]=True
    sinks=mask|~land|rim
    natural=~land|rim
    dry=~sinks.ravel()
    support=np.where(land,z,0.)
    if legacy:
        q=drainage(prior)
        q[~dry]=ids[~dry]
        field=support
    else:
        field=connected_surface(support,np.ones_like(land),natural,np.full_like(z,.0005))
        q=choose(field,edges,natural)
    # Fully delineate free flow and initiation before intersecting map vectors.
    rawarea,edge=accumulate(q,weights,(nd.maximum_filter(rim,3)&land).ravel())
    km=metric.gc_km(lat.ravel(),lon.ravel(),lat.flat[q],lon.flat[q])
    ss=np.maximum(0.,field.ravel()-field.flat[q])/np.maximum(.001,km)
    source=(~natural.ravel())&(rawarea>=50)&((rawarea>=200)|(rawarea*ss**2>=5000))
    stream=accumulate(q,source.astype(float),np.zeros(n,bool))[0]>0
    h=stream&(np.bincount(q[stream],minlength=n)==0)&~edge&free.ravel()
    connect(q)
    assert (q[paths[2][:-1]]==paths[2][1:]).all()
    assert np.count_nonzero(lake.ravel()&~lake.flat[q])==1
    assert [int(v) for v,g in groupby(blocks[(paths[2]//W+y0)//96,(paths[2]%W+x0)//96])]==seq
    target=ends(q)
    assert (target[pins]==mouth).all() and (target[lake.ravel()]==mouth).all()
    area,edgeflag=accumulate(q,weights,(nd.maximum_filter(rim,3)&land).ravel())
    # Stop before following the three marked branches to identify first contact.
    first=q.copy(); first[~dry]=ids[~dry]
    landings=ends(first)
    kind=np.zeros(n,np.int8)
    kind[lake.ravel()]=4
    for number,path in enumerate(paths,1):kind[path]=number
    which=kind[landings]
    local=(target==mouth)&dry
    lift=field.ravel()-support.ravel()
    affected=(lift>.001)&dry
    # Trace dependency on a spill edit anywhere downstream before first authored contact.
    probe=first.copy()
    probe[affected]=ids[affected]
    changed=affected[ends(probe)]
    distkm=metric.gc_km(lat.ravel(),lon.ravel(),lat.flat[q],lon.flat[q])
    slope=np.maximum(0.,field.ravel()-field.flat[q])/np.maximum(.001,distkm)
    scale=200.
    origin=dry&(area>=scale/4)&((area>=scale)|(area*slope**2>=scale*25))
    channels,_=accumulate(q,origin.astype(float),np.zeros(n,bool))
    channel=(channels>0)&dry
    degree=np.bincount(q[channel],minlength=n)
    heads=channel&(degree==0)&local
    ok=free.ravel()&~edgeflag
    # Exclude historical/experimental channel pixels, not unmarked sources.
    test=heads&ok
    unresolved=(q==ids)&dry
    summary=dict(pins=len(pins),unresolved=int(unresolved.sum()),ends_in_pit=int((unresolved[target]&dry).sum()),area_km2=float(area[mouth]),rim=bool(edgeflag[mouth]),heads=int(heads.sum()),screened=int(test.sum()),above_fill=int((test&changed).sum()),filled=int((affected&local).sum()),size=int(local.sum()),inflow_area=[float(area[p[-1]]) for p in paths[:2]],median_source=float(np.median(support.ravel()[test])),branch_counts=np.bincount(which[test],minlength=5).tolist())
    summary.update(free_heads=int(h.sum()),free_heads_local=int((h&local).sum()),retained=int((h&local&test).sum()))
    save(name+'.json',summary)
    np.savez_compressed(out/(name+'.npz'),channel=channel,heads=heads,basin=local,kind=which,ok=ok,changed=changed)
    return local,which,test,ok,changed
def compare(a,b):
    common=a[3]&b[3]
    same=common&a[0]&b[0]
    def j(mask):
        return float((mask&a[0]&b[0]).sum()/max(1,(mask&(a[0]|b[0])).sum()))
    def nearest(src,dest):
        def coords(m):
            ii=np.flatnonzero(m&common)
            return np.column_stack(np.divmod(ii,W))
        x=coords(src);y=coords(dest)
        d=cKDTree(y).query(x)[0]
        return [len(x),float(np.median(d)),float(np.mean(d<=5))]
    return dict(shared_cells=int(same.sum()),overlap=j(common),no_spill_overlap=j(common&~a[4]&~b[4]),same_receiver=float((a[1][same]==b[1][same]).mean()),a_nearest_b=nearest(a[2],b[2]),b_nearest_a=nearest(b[2],a[2]))

a=analyze('old',prior,dense)
b=analyze('regional',blur(start),dense)
c=analyze('equal',blur(prior),dense)
def stored(name):
    with np.load(D/'control_r1/out'/(name+'.npz')) as f:
        return tuple(f[k] for k in ('basin','kind','heads','ok','changed'))
save('results.json',dict(main=compare(a,b),matched=compare(c,b),legacy=compare(stored('native'),b),old_effect=compare(stored('inherited'),a),new_effect=compare(stored('start'),b)))
from PIL import ImageDraw,ImageFont
im=Image.new('RGB',(1536,1270),'#f9f8f3')
draw=ImageDraw.Draw(im)
def label(x,y,t,size,bold=False):
    draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size),fill='#193644')
label(36,14,'R06    /    Drainage before channel design',38,True)
label(36, 70,'Blue-green   contributing land      ·      Teal   tributaries      ·      Orange   mapped branches      ·      Blue   test water',23)
for j,(k,title) in enumerate([('old','Inherited relief'),('regional','Regional starting relief')]):
    x=36+744*j
    label(x,116,title,28,True)
    with np.load(out/(k+'.npz')) as f:
        bsn=f['basin'].reshape(H,W)
        ch=f['channel'].reshape(H,W)&bsn
    rgb=np.full((H,W,3),[231,228,219],np.uint8)
    rgb[~land]=[170,205,227]
    rgb[bsn]=[167,217,204]
    rgb[nd.maximum_filter(ch,2)&bsn]=[12,87,100]
    rgb[nd.maximum_filter(marks,6)]=[205,77,22]
    im.paste(Image.fromarray(rgb).resize((720,1019),Image.Resampling.LANCZOS),(x,165))
label(36,1204,'Same extent and initiation rule. The map links are schematic. Shore gaps and catchments at the frame remain open.',22)
im.save(out/'overview.png')
