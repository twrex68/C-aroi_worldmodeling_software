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
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
from scipy import ndimage as nd
import hashlib
files=[('relief50/build_r3','c37892e38b33683e8386c0c8be942546923e3a43939a46002c7b3f2e00c6d31a'),('sides51/build_r2','c7979d0b232aa4bbee028a9c6e7b45307637241af888126647296f05e8cb16b2'),('profiles53/build_r2','f4779a79c2ad0e31ff8dcb10c84314e7d763bc4b021c79345572f469d5c5147e')]
report={}
for k,(name,digest) in enumerate(files):
    p=D.parent/name/'out/SURFACE.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
    with np.load(p) as z:
        h=z['ground'];wet=z['wet'];edge=z['edge'];fixed=wet|edge
        w=h.shape[1]
        assert h.shape==(1281,1281) and float(z['spacing_m'])==50 and np.isfinite(h).all()
        ids=np.arange(h.size,dtype=np.int32)
        rec=route(h).ravel()
        rec[fixed.ravel()]=ids[fixed.ravel()]
        assert (h.ravel()[rec[~fixed.ravel()]]<h[~fixed]).all()
        area,n=count(rec,np.ones(h.size,bool),fixed.ravel())
        assert n==h.size and int(area[fixed.ravel()].sum())==h.size
        if not k:
            baseline={a:z[a] for a in z.files if a not in ('ground','proposal')}
            links=rec.copy();seed=fixed.copy();base=h.copy();areas=area.copy()
        controls={a:bool(a in z.files and np.array_equal(v,z[a])) for a,v in baseline.items()}
        report[name]=dict(sha256=digest,fields=controls,links_changed=int((links!=rec).sum()),area_changed=int((areas!=area).sum()),terminal_height_changes=int((base[seed]!=h[seed]).sum()),donor_height_changes=int((base.flat[baseline['donors']]!=h.flat[baseline['donors']]).sum()))
save('readback.json',report)
wet=baseline['wet'].ravel()
dry=~seed.ravel()
roots=np.flatnonzero(dry&wet[links])
parent=links.copy()
parent[roots]=roots
for _ in range(24):
    nxt=parent[parent]
    if np.array_equal(nxt,parent):break
    parent=nxt
assert np.array_equal(parent[parent],parent)
a=np.bincount(parent,minlength=h.size)
assert np.array_equal(a[roots],areas[roots])
label=parent.reshape(h.shape)
y,x=np.indices(h.shape)
margin=np.minimum.reduce([x,y,w-1-y,w-1-x])
bad=np.unique(label[margin<40])
cy=np.bincount(parent,weights=y.ravel(),minlength=h.size)
cx=np.bincount(parent,weights=x.ravel(),minlength=h.size)
eligible=roots[~np.isin(roots,bad)]
eligible=eligible[np.argsort(-a[eligible],kind='stable')]
def se(i):return cy[i]>640*a[i] and cx[i]>640*a[i]
meta=dict(tributaries=len(roots),interior=len(eligible),dry=int(dry.sum()),wet_bound=int(a[roots].sum()),other=int(dry.sum()-a[roots].sum()),se=sum(int(se(i)) for i in eligible),selected={})
def point(i):return list(map(int,divmod(int(i),w)))
masks={}
for kind in ['primary','comparison']:
    for i in eligible:
        if se(i)!=(kind=='primary'):continue
        if kind=='comparison' and ('primary' not in masks or i in excluded):continue
        m=label==i
        r,c=np.where(m)
        rim=np.flatnonzero(m.ravel()&~m.ravel()[links])
        assert rim.tolist()==[i] and not np.any(~m.ravel()&m.ravel()[links])
        if kind=='primary':
            excluded=set(np.unique(label[nd.distance_transform_edt(~m)<=80]))
        masks[kind]=m
        box=[int(r.min()),int(c.min()),int(r.max()+1),int(c.max()+1)]
        meta['selected'][kind]=dict(cells=int(a[i]),km2=float(a[i]*0.0025),outlet=point(i),receiver=point(links[i]),box=box,minimum_margin_m=int(margin[m].min()*50),protected_donors=int(np.count_nonzero(m.ravel()[baseline['donors']])))
        break
save('basins.json',meta)
np.savez_compressed(out/'masks.npz',**masks)

