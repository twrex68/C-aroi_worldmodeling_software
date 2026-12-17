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

q=summarize(z)
sel=np.zeros(q.size,bool);sel[ids]=True
# Count the regional contributors through the pinned exterior and all reentries.
assert reader.known[q[reader.known]].all()
area,n=count(q,reader.known,q==np.arange(q.size))
assert n==int(reader.known.sum())
assert area[reader.known&(q==np.arange(q.size))].sum()==n
r,c=np.divmod(q[ids],reader.context_w)
r-=reader.cy;c-=reader.cx
inside=(r>=0)&(c>=0)&(r<H)&(c<W)
cross=inside&((np.arange(W)<split)!=(c<split))
assert cross.sum()==2856
yy,xx=np.where(cross)
lock=chart['fixed'].copy()
lock[:,:split]=True
lock[yy,xx]=True;lock[r[cross],c[cross]]=True
lock[[0,-1]]=True;lock[:,[0,-1]]=True
lock|=(q[ids]==ids)|~inside
a=E/'atlas14/ink_r1/out'
M=np.array(read(a/'registration.json')['map_xy1_to_source_xy'])
cloud={}
with np.load(a/'observations.npz') as f:
    for k in ('source_mask','source_unfiltered'):
        y,x=np.where(f[k]);cloud[k]=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
cloud['D112']=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(np.subtract(b,a)))) for e in doc['edges'] for a,b in zip(e['native_yx'],e['native_yx'][1:])])
from scipy.spatial import cKDTree
P=np.moveaxis(np.indices((65,30)),0,-1)+box[:2]
margin=read(E/'ms27/register_r3/out/REGISTRATION.json')['sheets']['lp']['locator_margin_native_px']
with np.load(R/'v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz') as f:bar=f['range_id'][4048:4113,3734:3764]!=0
from world_model.lp_level_plain_bindings import AcceptedPlains
for m in AcceptedPlains().window(box)[0].values():bar|=m
measures={}
for k,pts in cloud.items():
    dist=cKDTree(pts).query(P)[0]
    hit=dist<=margin+2
    measures[k]=dict(minimum=float(dist.min()),excluded=int(hit.sum()))
    bar|=hit
lock|=bar.repeat(45,0).repeat(39,1)
save('protection.json',dict(measures=measures,margin=margin,free=int((~lock).sum()),near=int((~lock[:,390:490]).sum()),count=int(cross.sum()),context=q.size,largest=int(area[ids].max())))

from receiving import bind
end=resolve_terminals(q)
heights=np.full(q.size,np.nan)
heights[ext['node']]=ext['height_m']
heights[ids]=z
assert np.array_equal(heights[ext['receiver']],ext['receiver_height_m'])
free=~lock
# A second interface surrounds the mobile cells inside the protected chart.
change=np.zeros(q.size,bool);change[ids]=free
interface=reader.known&(change!=change[q])
ports=[]
for name,start in [('district',ids[cross]),('exterior',ids[~inside]),('reentry',ext['node'][sel[ext['receiver']]]),('mobile',np.flatnonzero(interface))]:
    table=bind(start,q[start],heights,end)
    np.savez_compressed(out/(name+'.npz'),**table)
    ports.append(dict(group=name,count=len(start),outlets=len(np.unique(end[start])),min_drop=float(np.min(heights[start]-heights[q[start]]))))
    change[start]=False
    change[q[start]]=False
lock=~change[ids]
local=np.arange(z.size).reshape(z.shape)
local[inside]=r[inside]*W+c[inside]
np.savez_compressed(out/'plan.npz',lock=lock,local=local,area=area[ids],end=end[ids])
save('manifest.json',dict(tables=ports,free=int((~lock).sum()),editable_outlets=len(np.unique(end[ids[~lock]])),hashes={p.name:sha(p) for p in out.glob('*.npz')}))
