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
from shared_valley import solve
assert read(D/'test_r1/out/tests.json')['passed']
assert sha(D/'shared_valley.py')=='31d1389f1225efd5d524a270f3fa348bb8c83145ec000904fc600691573a0b90'
from collections import defaultdict
a,b=np.divmod(route(np.pad(h,1,constant_values=np.inf))[1:-1,1:-1],N+2)
oldrec=((a-1)*N+b-1).ravel()
groups=defaultdict(list)
taken=np.zeros(h.size,np.int64)
taken[prefix]=-1
controls={}
prior={}
for i,d in rows.items():
    u=ports[i];v=goal(d)
    assert h.flat[u]==d['level']==d['target_m'] and h.flat[v]<h.flat[u]
    controls[u]=d['level'];controls[v]=float(h.flat[v])
    seq=[u]
    while seq[-1]!=v:
        t=int(oldrec[seq[-1]])
        assert t!=seq[-1] and len(seq)<5000
        seq.append(t)
    prior[i]=seq
    groups[v].append(i)
    idx=seq[1:-1]
    assert np.isin(taken[idx],[0,v+1]).all()
    taken[idx]=v+1
# Prefer existing relative lows within C-057. Outside, use broad C2 relief.
parent=nd.map_coordinates(z,24+(np.stack([Y,X])-mid)*50/step[:,None,None],order=3)
trend=nd.gaussian_filter(parent,28)
potential=parent-trend
potential[old]+=(ref-parent)[old]-nd.gaussian_filter((ref-parent)[old],20)
from world_model.production_research.valley_landscape import fabric
# A spatially correlated traversal penalty, independent of heights.
resistance=fabric(r.shape,50.,np.random.default_rng(581),[(710.,.37),(260.,.64),(95.,.65),(44.,.38)])
cost=np.exp(np.clip(potential/23+resistance,-3,3))
obstacle=pinned|wet|H['exits']|(r==760)
cost[obstacle]=np.inf
network={};height=controls.copy();errors={}
# Reserve unprocessed exits and their proven corridors against capture.
original=taken.copy()
locked=np.zeros(h.size,bool)
locked[list(controls)]=True
locked[prefix]=True
locked|=(wet|pinned).ravel()
shore=nd.maximum_filter(wet,3).ravel()
anchors={}
for v,ids in sorted(groups.items(),key=lambda x:(-len(x[1]),x[0])):
    inside=rows[ids[0]]['inward']
    assert all(rows[i]['inward']==inside for i in ids)
    allowed=(r<760 if inside else r>760).ravel()
    free=allowed&((taken==0)|(taken==v+1))
    # Separate unlike trunks even diagonally. Retain access to the original
    # contact where an established wet edge has no isolated approach.
    foreign=locked|(original!=0)&(original!=v+1)|((taken!=0)&(taken!=v+1))
    foreign[v]=False
    for i in ids:foreign[ports[i]]=False
    near=nd.maximum_filter(foreign.reshape(r.shape),3).ravel()
    access=free&~near
    for i in ids:
        idx=prior[i][1:-1]
        access[idx]=free[idx]
    scores=np.where(access.reshape(r.shape),cost,np.inf)
    starts={ports[i]:controls[ports[i]] for i in ids}
    try:
        # Bind the shortest proven approach through the wet neighborhood.
        # Stop the variable cost solve at a dry predecessor with available head.
        suffix=[v]
        if wet.flat[v]:
            options=[]
            for i in ids:
                leg=prior[i]
                k=len(leg)-2
                while k>1 and shore[leg[k]]:k-=1
                if h.flat[leg[k]]<min(starts.values()) and not shore[leg[k]]:
                    options.append(leg[k:])
            if options:
                suffix=min(options,key=lambda p:(len(p),float(h.flat[p[0]]),p[0]))
                scores.flat[shore]=np.inf
                scores.flat[suffix]=np.inf
        anchor=suffix[0]
        anchors[v]=suffix
        paths,levels=solve(scores,starts,anchor,float(h.flat[anchor]))
        for u in paths:paths[u].extend(suffix[1:])
        levels.update((j,float(h.flat[j])) for j in suffix)
    except ValueError as e:
        errors[v]=[ids,str(e)]
        continue
    taken[taken==v+1]=0
    for u,path in paths.items():
        network[lookup[u]]=path
        taken[path[1:-1]]=-1
    height.update(levels)
assert not errors
# Trace steepest descent on the sparse union, not just along proposed edges.
# Keep the original approach on conflicts, making every such exclusion explicit.
from collections import Counter
hold={};attempts=[]
while True:
    sparse=np.full_like(h,np.inf)
    sparse[wet|pinned]=ref[wet|pinned]
    sparse.flat[prefix]=h.flat[prefix]
    for i,path in network.items():
        if goal(rows[i]) in hold:
            path=prior[i]
            sparse.flat[path]=h.flat[path]
        else:
            sparse.flat[path]=[height[u] for u in path]
    aa,bb=np.divmod(route(np.pad(sparse,1,constant_values=np.inf))[1:-1,1:-1],N+2)
    nextid=((aa-1)*N+bb-1).ravel()
    resolved={};bad={}
    for i,d in rows.items():
        path=[ports[i]];target=goal(d)
        while path[-1]!=target:
            j=int(nextid[path[-1]])
            if (j==path[-1] or (j!=target and (wet.flat[j] or pinned.flat[j] or r.flat[j]==760 or H['exits'].flat[j]))):
                bad[i]=[path[-1],j,target]
                break
            path.append(j)
            assert len(path)<10000
        resolved[i]=path
    attempts.append(bad)
    if not bad:break
    before=len(hold)
    for i in bad:
        hold[goal(rows[i])]=groups[goal(rows[i])]
    if len(hold)==before:
        # A neighbor can pull a retained approach into a proposed path.
        owner={u:i for i,path in network.items() for u in path[1:-1]}
        for i,(u,j,_) in bad.items():
            if j in owner:
                v=goal(rows[owner[j]])
                hold[v]=groups[v]
    assert len(hold)>before,(bad,hold)
network=resolved
height={u:float(sparse.flat[u]) for path in network.values() for u in path}
save('contacts.json',dict(held=hold,attempts=attempts,anchors=anchors))
save('status.json',dict(input=len(rows),solved=len(network),groups=len(groups),errors=errors,unique=len(height),module=sha(D/'shared_valley.py')))
save('links.json',network)
np.savez_compressed(out/'profiles.npz',cell=np.array(sorted(height)),level=np.array([height[u] for u in sorted(height)]))
save('identity.json',{k:sha(out/k) for k in ['profiles.npz','links.json']})
assert not errors
