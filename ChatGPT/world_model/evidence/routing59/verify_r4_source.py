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
declared.require_inside('lp',[5740,5112,5929,5342],root=R)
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
for p,d in read(D/'inputs.json').items():
    checked(D/p,d)
# Require clearance of the whole test support in both registered observation layers.
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
sight={}
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        yy,xx=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([xx,yy])-M[:,2,None])[::-1].T*2
        margin=np.max(abs(p-[5844,5316])*np.array(read(E/'plain48/build_r3/out/NATIVE.json')['step']),axis=1)
        sight[name]=dict(inside=int((margin<=48025).sum()),clearance_m=float(margin.min()-48025))
save('INK.json',sight)
assert not any(v['inside'] for v in sight.values()),'Potential authored river contact'
from world_model.evidence.e024rake47.survey import drainage
from world_model.evidence.e024rake47.check import route
from world_model.production_research.channel_network import connected_surface,forest
from world_model.evidence.e024rake47.trace_network import count
g=dict(np.load(E/'basin57/build_r3/out/SURFACE.npz'))
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
cy,cx=center
box=np.s_[cy-24:cy+25,cx-24:cx+25]
z=np.load(source('parent'),mmap_mode='r')[box].astype(float)
assert (np.load(source('partition'))['cls'][box]>=4).all()
N=1921;mid=960
old=np.s_[200:-200,200:-200];cut=np.s_[320:-320,320:-320]
wet=np.pad(g['wet'],200)
ref=np.pad(g['ground'],200,mode='reflect')
Y,X=np.indices(ref.shape)
r=np.maximum(abs(Y-mid),abs(X-mid))
mask=np.zeros_like(wet)
masks=dict(np.load(T/'basin_r1/out/masks.npz'))
for b in masks.values():mask[cut]|=b
pinned=nd.maximum_filter(mask,5)
points=(np.indices(z.shape).reshape(2,-1).T-24)*step/50+mid
radius=np.abs(points-mid).max(1)
rec=drainage(z)
def edges(rad):return np.flatnonzero((radius<=rad)!=(radius[rec]<=rad))
def xy(p):return tuple(p.T)

S=E/'shared58';Q=S/'verify_r3/out'
rows={d['id']:d for d in read(Q/'crossings.json')}
assert set(rows)==set(edges(760)) and len(rows)==103
ports={i:d['row']*N+d['col'] for i,d in rows.items()}
lookup={u:i for i,u in ports.items()}
tail=read(Q/'continuation.json')
first=next(j for j in tail if j in lookup)
prefix=tail[:tail.index(first)]
H=dict(np.load(S/'build_r1/out/surface.npz'))
h=H['ground']
assert np.array_equal(wet,H['wet']) and np.array_equal(h[wet|pinned],ref[wet|pinned])
def goal(d):
    order=d['expected_order']
    return ports[order[1]] if len(order)>1 else d['end'][0]*N+d['end'][1]

from collections import Counter
folder=D/'route_r4/out'
for k,digest in read(folder/'identity.json').items():checked(folder/k,digest)
net={int(i):path for i,path in read(folder/'links.json').items()}
with np.load(folder/'profiles.npz') as f:level=dict(zip(f['cell'].tolist(),f['level'].tolist()))
with (Q/'shared_elevations.csv').open() as fp:ledger={int(v['id']):v for v in csv.DictReader(fp)}
assert set(net)==set(ledger)==set(rows)
nextcell={};provenance={};used=Counter()
def insert(a,b):
    assert max(abs(a//N-b//N),abs(a%N-b%N))==1
    assert nextcell.setdefault(a,b)==b and level[a]>level[b]
for u in prefix:level[u]=float(h.flat[u])
for u,v in zip(prefix,prefix[1:]+[first]):insert(u,v)
for i,seq in net.items():
    d=rows[i];p=ports[i]
    assert seq[0]==p and seq[-1]==goal(d) and len(set(seq))==len(seq)
    assert float(ledger[i]['target_m'])==level[p]==h.flat[p]
    assert level[seq[-1]]==h.flat[seq[-1]]
    assert all((r.flat[j]<760 if d['inward'] else r.flat[j]>760) for j in seq[1:-1])
    assert not (pinned.flat[seq]|wet.flat[seq[:-1]].any()).any()
    for u,v in zip(seq,seq[1:]):
        insert(u,v);used[u]+=1
        provenance.setdefault(u,i)
assert not pinned.flat[list(level)].any()
def follow(u):
    seq=[u]
    while seq[-1] in nextcell:
        seq.append(nextcell[seq[-1]])
        assert len(seq)<=len(nextcell)+1
    return seq
assert follow(prefix[0])[-1]==goal(rows[lookup[first]])
a,b=np.divmod(route(np.pad(h,1,constant_values=np.inf))[1:-1,1:-1],N+2)
oldrec=((a-1)*N+b-1).ravel()
def straight(seq):
    longest=run=prev=0
    for u,v in zip(seq,seq[1:]):
        delta=v-u
        run=(run if delta==prev else 0)+50*np.hypot(u//N-v//N,u%N-v%N)
        longest=max(run,longest);prev=delta
    return float(longest)
records=[];before=set()
for i,d in rows.items():
    path=follow(ports[i])
    assert [lookup[u] for u in path if u in lookup]==d['expected_order']
    assert list(divmod(path[-1],N))==d['end']
    assert wet.flat[path[-1]] if d['expected']=='water' else H['exits'].flat[path[-1]]
    oldpath=[ports[i]]
    while oldpath[-1]!=goal(d):
        oldpath.append(int(oldrec[oldpath[-1]]));assert len(oldpath)<5000
    before.update(oldpath[:-1])
    records.append(dict(id=i,stage=level[ports[i]],endpoint=path[-1],order=d['expected_order'],shared_steps=sum(used[u]>1 for u in net[i][:-1]),old_steps=len(oldpath)-1,steps=len(net[i])-1,old_straight_m=straight(oldpath),straight_m=straight(net[i]),provisional=d['protected_approach']))
# Check whether sparse channel slopes alone would imply a competing D8 link.
# The reference upper/lower wet sets are one downstream network but distinct contacts.
# Reconstruct receivers independently after pruning any skipped sparse nodes.
fixed=dict(level)
fixed.update((int(j),float(ref.flat[j])) for j in np.flatnonzero(wet|pinned))
risks=[];diagonals=[]
for u,v in nextcell.items():
    y,x=divmod(u,N);a,b=divmod(v,N)
    if y!=a and x!=b:
        m=y*N+b;n=a*N+x
        if (nextcell.get(m)==n or nextcell.get(n)==m)  :
            diagonals.append(sorted([u,v,m,n]))
    rate=(level[u]-level[v])/np.hypot(y-a,x-b)
    best=rate;j=v
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not(0<=x+dx<N and 0<=y+dy<N):continue
            k=u+dy*N+dx
            if k==u or k not in fixed:continue
            s=(level[u]-fixed[k])/np.hypot(dy,dx)
            if s>best:best=s;j=k
    if j!=v:
        end1=follow(u)[-1];end2=follow(j)[-1]
        risks.append([u,v,j,end1,end2,provenance.get(u)])
# Exact tie order on the exposed channel and control samples only.
sparse=np.full_like(h,np.inf)
sparse.flat[list(fixed)]=list(fixed.values())
aa,bb=np.divmod(route(np.pad(sparse,1,constant_values=np.inf))[1:-1,1:-1],N+2)
actual=((aa-1)*N+bb-1).ravel()
ties=[int(u) for u,v in nextcell.items() if actual[u]!=v]
for d in records:
    p=net[d['id']]
    d['links_changed']=sum(int(oldrec[u]!=v) for u,v in zip(p,p[1:]))
    d['held']=any(d['id'] in g for g in read(folder/'contacts.json')['held'].values())
save('risk.json',dict(readback_differences=ties,stronger=risks,crossing=diagonals))
with (out/'register.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
save('audit.json',dict(readback_differences=len(ties),changed_intervals=sum(d["links_changed"]>0 for d in records),old_over_km=sum(d["old_straight_m"]>=1000 for d in records),complete=len(records),wet=int(wet.sum()),protected=[int(b.sum()) for b in masks.values()],shared=sum(v>1 for v in used.values()),sharing=sum(d['shared_steps']>0 for d in records),old_unique=len(before),new_unique=len(used),old_longest=max(d['old_straight_m'] for d in records),new_longest=max(d['straight_m'] for d in records),over_km=sum(d['straight_m']>=1000 for d in records),diagonal_crossings=len(set(map(tuple,diagonals))),competing=len(risks),other_endpoint=sum(d[3]!=d[4] for d in risks),at_risk=sorted({d[5] for d in risks if d[3]!=d[4] and d[5] is not None})))
