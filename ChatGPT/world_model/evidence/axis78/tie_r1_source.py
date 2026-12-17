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
from scipy.spatial import cKDTree

with np.load(checked(RF/'uplift_field_20260927_v2_lp/lp_uplift_field.npz','e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')) as f:
    start=f['z_start'][sl].astype(float)
assert np.isfinite(start[land]).all()

# Circular azimuthal equidistant charts. Same spherical footprint in each orientation.
def chart(center,angle):
    cy,cx=center
    a,b=tr.latlon(cy+y0,cx+x0)
    u,v=tr.latlon(cy+y0+1,cx+x0+1)
    phi=np.radians(a)
    t=np.radians(angle)
    cs,sn=np.round([np.cos(t),np.sin(t)],14)
    south,east=cs*Y-sn*X,sn*Y+cs*X
    c=rad*step/metric.RADIUS_KM
    f=np.sinc(c/np.pi)*step/metric.RADIUS_KM
    lat=np.arcsin(np.cos(c)*np.sin(phi)-south*f*np.cos(phi))
    lon=np.arctan2(east*f,np.cos(phi)*np.cos(c)+south*f*np.sin(phi))
    yy=cy+np.degrees(lat-phi)/(u-a)
    xx=cx+np.degrees(lon)/(v-b)
    assert ((yy[disc]>1)&(xx[disc]>1)&(yy[disc]<H-2)&(xx[disc]<W-2)).all()
    def sample(z,order=1):
        return nd.map_coordinates(z,[yy,xx],order=order,mode='nearest')
    dry=sample(land,0)&disc
    mask=sample(land.astype(float))
    def project(z):
        return np.where(dry,sample(np.where(land,z,0.))/np.maximum(mask,.01),0.)
    # Pull the oriented grid back to the reference frame only for matched queries.
    pull=np.rint([cs*Y+sn*X+half,-sn*Y+cs*X+half]).astype(int).clip(0,2*half)
    return dry,project,tuple(pull)
step=2.25
half=155
Y,X=np.mgrid[-half:half+1,-half:half+1]
rad=np.hypot(Y,X)
disc=rad<=half
inner=rad<=half*.66
wall=~nd.binary_erosion(disc,np.ones((3,3)))
edges=[]
for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
    edges.append((np.s_[0:len(Y)-dy,max(0,-dx):len(Y)-max(dx,0)],np.s_[dy:len(Y),max(0,dx):len(Y)-max(-dx,0)],step*np.hypot(dy,dx)))
ids=np.arange(Y.size)
def test(z,dry,eps,pull):
    stop=~dry|wall
    surface=connected_surface(z,np.ones_like(dry),stop,np.full_like(z,eps)) if eps else z
    q=choose(surface,edges,stop)
    if angle in (0,90):
        # Identical physical samples. Compare default tie order against world-index order.
        alt=choose(surface[pull],edges,stop[pull])
        order=ids.reshape(Y.shape)[pull].ravel()
        inverse=np.argsort(order)
        canonical=inverse[q[order]]
        key=label+'_'+name+'_'+method
        if angle==0:
            refs[key]=(surface.copy(),canonical)
        else:
            prev,orig=refs[key]
            selected=inner.ravel()&~stop[pull].ravel()
            ties[key]=dict(surface_changed=int((surface[pull]!=prev).sum()),standard=int(((orig!=canonical)&selected).sum()),canonical=int(((orig!=alt)&selected).sum()))
    free=~stop.ravel()
    pit=(q==ids)&free
    r=q.copy()
    for _ in range(Y.size.bit_length()):r=r[r]
    assert np.all(q[r]==r)
    area,affected=accumulate(q,dry.ravel()*step**2,(wall&dry).ravel())
    assert np.isclose(area[q==ids].sum(),dry.sum()*step**2)
    dy,dx=Y.ravel()[q]-Y.ravel(),X.ravel()[q]-X.ravel()
    grade=(surface.ravel()-surface.flat[q])/(step*np.maximum(1,np.hypot(dy,dx)))
    init=free&(area>=50)&((area>=200)|(area*grade**2>=5000))
    stream=(accumulate(q,init.astype(float),np.zeros_like(free))[0]>0)&free
    good=inner.ravel()&free&~affected
    delta=q-ids
    run=free&~pit
    ix=q.copy()
    for _ in range(9):
        run&=(delta==delta[ix])&free[ix]
        ix=q[ix]
    lift=(surface-z).ravel()
    kind=np.where(pit[r],1,np.where(wall.ravel()[r],2,3))
    return {k:a.reshape(Y.shape)[pull] for k,a in dict(ok=good,channel=stream,long=run,kind=kind,lift=lift,angle=np.arctan2(dy,dx),pit=pit).items()}
def counts(m,x):
    use=m&x['channel']
    return dict(n=int(m.sum()),pits=int(x['pit'][m].sum()),interior=int((x['kind'][m]==1).sum()),edge=int((x['kind'][m]==2).sum()),water=int((x['kind'][m]==3).sum()),lifted=int((x['lift'][m]>.001).sum()),max_lift=float(x['lift'][m].max()),streams=int(use.sum()),long=int(x['long'][use].sum()))
def pair(m,x,y,ang):
    both=m&x['channel']&y['channel']
    diff=x['angle']-y['angle']+np.radians(ang)
    moving=m&~x['pit']&~y['pit']
    return dict(shared=int(both.sum()),union=int((m&(x['channel']|y['channel'])).sum()),switch=int((m&(x['kind']!=y['kind'])).sum()),moving=int(moving.sum()),turn=int((moving&(np.cos(diff)<np.cos(np.radians(44)))).sum()))
refs={};ties={};results={}
for label,center in dict(north=(405,494),west=(608,300),lower=(1745,1350)).items():
    for name,parent in [('inherited',prior),('regional',start)]:
        data={}
        for angle in (0,22.5,90):
            dry,project,pull=chart(center,angle)
            z=project(parent)
            for method,eps in [('raw',0),('spill',.0005),('small',.000005)]:
                data[method,angle]=test(z,dry,eps,pull)
        m=np.logical_and.reduce([v['ok'] for v in data.values()])
        assert m.sum()>5000
        rows={k+str(a):counts(m,v) for (k,a),v in data.items()}
        for k in ['raw','spill','small']:
            for a in [22.5,90]:
                rows[k+'rot'+str(a)]=pair(m,data[k,0],data[k,a],a)
        for k in ['raw','small']:
            rows[k+'VsSpill']=pair(m,data[k,0],data['spill',0],0)
        results[label+'_'+name]=rows
        save('metrics.json',results)

save('tie.json',ties)
# Check the source exports independently, in their original coordinates.
sources=read(D/'maps_r1/out/sources.json')
folder=R/'Review/Cearoi reference images/Current Authoritative'
rows={}
for file,h in sources.items():
    p=checked(folder/file,h)
    if file.endswith('.pdn'):
        rows[file]=dict(header=p.read_bytes()[:120].decode('ascii',errors='replace'))
        continue
    Image.MAX_IMAGE_PIXELS=140000000
    im=Image.open(p)
    scale=im.width/tr.world_shape[1]
    def pix(y,x):
        return np.rint((np.array(tr.world_yx(y,x))+.5)*scale-.5).astype(int)
    top,left=pix(y0,x0)
    bot,right=pix(y1,x1)
    rgb=np.array(im.crop((left,top,right,bot)).convert('RGB')).astype(int)
    red,g,blue=rgb.transpose(2,0,1)
    wet=(blue>red+50)&(blue>g+25)&(blue>160)
    cc,num=nd.label(wet,np.ones((3,3)))
    labels=np.argsort(np.bincount(cc.ravel())[1:])[::-1][:5]+1
    comps=[]
    for i in labels:
        yy,xx=np.where(cc==i)
        comps.append([int(i),int(len(yy)),int(yy.min()),int(xx.min()),int(yy.max()),int(xx.max())])
    d,idx=nd.distance_transform_edt(~wet,return_indices=True)
    contacts=[]
    for path in routes:
        y,x=pix(path//W+y0,path%W+x0)-np.array([[top],[left]])
        contacts.append(dict(ends=[[int(y[j]),int(x[j]),round(float(d[y[j],x[j]]),2),int(cc[tuple(idx[:,y[j],x[j]])])] for j in [0,-1]],wet_samples=int(wet[y,x].sum())))
    rows[file]=dict(scale=scale,components=comps,contacts=contacts)
save('mapcheck.json',rows)
