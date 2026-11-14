"""Temporary analytical proof of interval path choice, no terrain artifact.

REUSE CHECK: drainage_contracts closes intervals on a supplied forest;
erosion_v4.fill_epsilon supplies the flood/heap pattern but has no upper
bounds or physical variable grades. Extend these in place after this proof.
"""
import argparse, heapq, json
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
from world_model.drainage_contracts import _inward_up

def flood(lo,hi,roots,edges):
    z=np.full(len(lo),np.inf);r=np.full(len(lo),-1);q=[];done=set()
    for i in roots:z[i]=lo[i];heapq.heappush(q,(z[i],i))
    while q:
        value,i=heapq.heappop(q)
        if i in done:continue
        done.add(i)
        for n,drop in edges[i]:
            if n in done or n in roots:continue
            level=max(lo[n],float(_inward_up(np.float32(value),drop)))
            if level<=hi[n] and level<z[n]:
                z[n]=level;r[n]=i;heapq.heappush(q,(level,n))
    return z,r

def oracle(lo,hi,roots,edges):
    # Synchronous relaxation of every path up to N-1 edges, no heap/order.
    z=np.full(len(lo),np.inf);z[roots]=lo[roots]
    for _ in range(len(lo)):
        old=z.copy()
        for parent in range(len(lo)):
            if not np.isfinite(old[parent]):continue
            for child,drop in edges[parent]:
                if child in roots:continue
                exact=old[parent]+drop;v=np.float32(exact)
                if v<exact:v=np.nextafter(v,np.float32(np.inf))
                if v<=old[parent]:v=np.nextafter(np.float32(old[parent]),np.float32(np.inf))
                value=max(lo[child],float(v))
                if value<=hi[child]:z[child]=min(z[child],value)
        if np.array_equal(old,z):break
    return z

rng=np.random.default_rng(37);cases=0;impossible=0
for _ in range(160):
    n=12;lo=rng.integers(-5,10,n).astype(float);hi=lo+rng.integers(0,12,n)
    roots=np.array([0,11]);hi[roots]=lo[roots]
    edges=[[] for i in range(n)]
    for i in range(n):
        for k in range(n):
            if i!=k and (abs(i-k)==1 or rng.random()<.15):edges[i].append((k,float(rng.choice([.125,.25,.5,1.]))))
    z,r=flood(lo,hi,roots,edges);np.testing.assert_array_equal(z,oracle(lo,hi,roots,edges))
    cases+=1;impossible+=int(not np.isfinite(z).all())
# Competing fixed anchors: upper-bound refusal of the shorter route must
# not prevent the alternate route, including an edge uphill in the baseline.
lo=np.array([0.,2.,1.,3.,4.]);hi=np.array([0.,2.,5.,8.,4.])
edges=[[(1,.5),(2,.25)],[(3,2.5)],[(3,.5)],[(4,.5)],[]]
z,r=flood(lo,hi,[0],edges);np.testing.assert_array_equal(z,[0,2,1,3,4]);assert r[3]==2
# Removing the alternative makes the fixed height 4 physically impossible.
edges[2]=[];z,r=flood(lo,hi,[0],edges);assert not np.isfinite(z[4])
(a.out/'PROOF.json').write_text(json.dumps(dict(passed=True,random_graph_cases=cases,impossible_cases=impossible,
    comparison='independent synchronous path relaxation',fixed_anchor_alternate_route=True,
    upper_conflict_refused=True,saved_terrain=False,layouts=0),indent=2)+'\n',encoding='utf-8')
