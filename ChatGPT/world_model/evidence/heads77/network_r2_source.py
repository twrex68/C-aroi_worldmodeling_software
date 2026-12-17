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
def run(name,z):
    z=np.where(land,z,0.)
    field=connected_surface(z,np.ones_like(land),terminal,np.full_like(z,.0005))
    q=choose(field,edges,terminal)
    assert np.all(field.ravel()[free.ravel()]>field.flat[q[free.ravel()]])
    q=connect(q)
    area,uncertain=accumulate(q,weights,(nd.maximum_filter(rim,3)&land).ravel())
    outlet=ends(q)
    assert np.all(outlet[allmarks]==mouth) and (outlet[lake.ravel()]==mouth).all()
    assert np.all(q[allmarks]==connect(ids.copy())[allmarks])
    assert np.count_nonzero(lake.ravel()&~lake.flat[q])==1
    for route in routes:assert (np.diff(area[route])>0).all()
    length=metric.gc_km(lat.ravel(),lon.ravel(),lat.flat[q],lon.flat[q])
    slope=np.maximum(0.,field.ravel()-field.flat[q])/np.maximum(length,.001)
    region=(outlet==mouth)&free.ravel()
    data=dict(contributors=int(region.sum()),drained_km2=float(area[mouth]),at_lake=float(area[pool]),inflows=[float(area[p[-1]]) for p in routes[:2]],truncated=bool(uncertain[mouth]),routing_fill=int(((field>z)&free).sum()),fill_p99=float(np.percentile((field-z)[free],99)),max_lift=float((field-z)[free].max()))
    # Hypotheses, not authored initiation thresholds. Test stability over fourfold area.
    stats=[]
    for threshold in (100,200,400):
        # Slope-assisted onset, with forced onset for large low-gradient basins.
        starts=free.ravel()&(area>=threshold/4)&((area>=threshold)|(area*slope**2>=threshold*25))
        count,_=accumulate(q,starts.astype(float),np.zeros(n,bool))
        ch=(count>0)&free.ravel()
        donors=np.bincount(q[ch],minlength=n)
        head=ch&(donors==0)
        use=ch&region
        sources=head&region
        assert sources.any()
        near=nd.distance_transform_edt(~ch.reshape(H,W))[tuple(obsxy.T)]
        # Direction and extent of exact straight chains on unforced ground.
        i=np.flatnonzero(use)
        step=q[i]-i
        prev=i-step
        valid=(prev>=0)&(prev<n)
        prev=prev.clip(0,n-1)
        first=i[~(valid&use[prev]&(q[prev]==i))]
        runs=[]
        for k in first:
            j=k
            d=q[j]-j
            while use[j] and q[j]-j==d:j=q[j]
            runs.append((k,j))
        a,b=np.array(runs).T
        runs=metric.gc_km(lat.flat[a],lon.flat[a],lat.flat[b],lon.flat[b]).tolist()
        stats.append(dict(km2=threshold,heads=int(sources.sum()),median_head_m=float(np.median(z.ravel()[sources])),confluences=int((use&(donors>=2)).sum()),length_km=float(length[use].sum()),longest_km=max(runs),straight_over_20=sum(v>=20 for v in runs),ink_median_cells=float(np.median(near)),ink_within_5=float(np.mean(near<=5)),ink_within_12=float(np.mean(near<=12)),all_channel_km=float(length[ch].sum()),crop_heads=int(head.sum())))
        if threshold==200:
            np.savez_compressed(out/(name+'.npz'),q=q.astype(np.int32),ch=ch,region=region,head=head)
    data['scales']=stats
    save(name+'.json',data)
    return q,region
def relief(sig):
    return nd.gaussian_filter(np.where(land,base,0.),sig)/np.maximum(1.e-6,nd.gaussian_filter(land.astype(float),sig))
from world_model.evidence.e024rake47.survey import drainage
raw=drainage(prior)
raw[terminal.ravel()]=ids[terminal.ravel()]
connect(raw)
save('legacy.json',dict(unresolved=int(((raw==ids)&free.ravel()).sum())))
np.save(out/'raw.npy',raw.astype(np.int32))
old,om=run('inherited',prior)
fresh,fm=run('relief',relief(5.))
run('matched',nd.gaussian_filter(np.where(land,prior,0.),5.)/np.maximum(1.e-6,nd.gaussian_filter(land.astype(float),5.)))
again,am=run('sensitivity',relief(10.))
save('comparison.json',dict(changed_free=int(((fresh!=old)&free.ravel()).sum()),eligible=int(free.sum()),same_basin_iou=float((om&fm).sum()/(om|fm).sum()),scale_iou=float((am&fm).sum()/(am|fm).sum())))
