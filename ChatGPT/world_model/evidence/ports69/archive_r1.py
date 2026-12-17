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
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib


from scipy import ndimage as nd
from world_model.evidence.ja21.verify import Readback,route_saved
from world_model.evidence.fc21.verify import resolve_terminals,pack
from world_model.evidence.e024rake47.trace_network import count
E=D.parent
box=[4048,3734,4113,3764]
declared.require_inside('lp',box,root=R)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p
checked(E/'grade62/build_r2/out/surface.npz','86a95d06ae2fcf31c0aff162b624b7f724dd0dab0e54fc4c74131e44a3f17ae8')
pins=read(E/'ja21/PREFLIGHT.json')['pinned']
def saved(name):
    return checked(R/'ChatGPT/world_model/evidence'/name,pins['ChatGPT/world_model/evidence/'+name])
bound=read(saved('rc21/bind_r1/out/C2.json'))
def primary(k):
    src=bound['sources'][k]
    return checked(R/src['path'],src['sha256'])
chart=pack(saved('rc21/chart_r2/out/CHART.npz'))
native=pack(saved('rc21/bind_r1/out/NATIVE.npz'))
ext=pack(saved('rc21/verify_r3/out/OUTSIDE.npz'))
reader=Readback(bound,native,chart,ext,primary('parent'),primary('sinks'),read(E/'rc21/APPROVAL_SCOPE.json'))
z=np.load(checked(R/'ChatGPT/world_model/evidence/jn21/candidate_r1/out/TERRAIN.npy','e81ee1142873a202361877eb1f3068c376ae78f946bf25a1c07955041d7b503d'))
H,W=z.shape
split=reader.split
ids=reader.chart_indices((0,H,0,W))
def summarize(h):
    report,q,*_=route_saved(reader,h)
    records=reader.obligations(q)
    tests={k:sum(r['terminal_pass'] for r in v) for k,v in records.items()}
    assert all(tests[k]==len(v) for k,v in records.items()),tests
    assert report['sanctioned_cells']==h.size and report['sanctioned_sinks']==43 and report['outgoing_arcs_same_as_input']
    assert q[ids[2856,389]]==ids[2856,390]
    save('routing.json',dict(report=report,donors=tests))
    return q


P=D/'bind_r1/out'
manifest=read(checked(P/'manifest.json','db90c8cf207cd5f64c16cc89097fcd952e8ce92b1f21b95a58ee179af36a0147'))
def table(name):
    k=name+'.npz'
    return dict(np.load(checked(P/k,manifest['hashes'][k])))
plan=table('plan')
q=summarize(z)
lock=plan['lock']
def verify(h,next_ids):
    hh=np.full(q.size,np.nan)
    hh[ids]=h;hh[ext['node']]=ext['height_m']
    dest=resolve_terminals(next_ids)
    assert np.array_equal(dest[ids],plan['end'])
    for row in manifest['tables']:
        data=table(row['group'])
        a,b=data['source'],data['receiver']
        assert np.array_equal(next_ids[a],b) and np.array_equal(dest[a],data['outlet'])
        assert np.array_equal(hh[a],data['source_m']) and np.array_equal(hh[b],data['receiver_m'])
        assert np.all(hh[a]>hh[b])
verify(z,q)
from world_model.evidence.slope64.valley_sides import shape
from world_model.evidence.overlap66.relief_limit import limit
local=plan['local'].ravel()
prop=shape(z,local,plan['area'],lock,50.)
y,x=np.where(~lock)
region=np.s_[y.min():y.max()+1,x.min():x.max()+1]
h,info=limit(z,prop,local,(local==np.arange(z.size)).reshape(z.shape),np.zeros_like(lock),[region])
test=q.copy()
for n in range(20):
    halo=reader.base.copy();halo[1:-1,1:-1]=h
    reader.set_local(test,halo,(0,H,0,W))
    bad=test[ids]!=q[ids]
    if not bad.any():break
    patch=nd.maximum_filter(bad,3)
    h[patch]=z[patch]
assert np.array_equal(q,test) and np.array_equal(z[lock],h[lock])
np.save(out/'relief.npy',h)
saved_h=np.load(out/'relief.npy')
fresh=summarize(saved_h)
verify(saved_h,fresh)
from world_model.evidence.overlap66.relief_limit import medians
drift=float(abs(medians(h,np.zeros_like(lock),[region])/np.array(info['before'])-1).max())
assert drift<.01 and np.array_equal(fresh,q)
save('result.json',dict(changed=int((h!=z).sum()),regions=len(np.unique(plan['end'][h!=z])),iterations=n,maximum_m=float(abs(h-z).max()),drift=drift))
