"""Read-only local feasibility probes. No output surface or fitting weights."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from sections import sections
from analysis_grid import route


def probe(z, target, trial, locked, seeds, pad):
    rec = route(z)
    links, src, p, normal, valid, _ = sections(z,rec,seeds,pad,geometry=True)
    def values(h):
        good = valid & (p>pad+400).all(axis=0)
        for s in (-1,1):
            a,b,m,c = [map_coordinates(h,p+s*k*normal,order=1,mode='nearest')
                       for k in (1,3,4,5)]
            good &= (b>a)&(2*b>a+c)&((b+m+c)/3>h.ravel()[src])
        return good
    idx = np.full(z.size,-1)
    idx[src] = np.arange(len(src))
    chain = [idx[src]]
    for _ in range(5):
        chain.append(idx[links[src[chain[-1]]]])
    chain = np.array(chain)
    def passes(h):
        return (chain>=0).all(axis=0) & values(h)[chain].all(axis=0)
    desired = passes(target)
    assert desired.sum()==1417 and passes(z).sum()==221
    lost = np.flatnonzero(desired & ~passes(z) & ~passes(trial))
    used = np.zeros_like(z,dtype=bool)
    cases = []
    for k in np.random.default_rng(5401).permutation(lost):
        stations = chain[:,k]
        q = p[:,stations]
        y,x = q.min(axis=1)-10
        end,stop = q.max(axis=1)+11
        box = np.s_[y:end,x:stop]
        if used[box].any():continue
        used[box]=True
        h = z[box].copy()
        rows,cols = h.shape
        # Constraints use absolute local heights with a common datum removed.
        # Two frozen rings suffice to check every affected outside donor.
        datum = h.mean()
        ref = h.ravel()-datum
        dest = links.reshape(z.shape)[box]
        dest = ((dest//z.shape[1]-y)*cols+dest%z.shape[1]-x).ravel()
        rr,cc,vv,rhs=[],[],[],[]
        def add(items,b):
            for j,v in items:
                rr.append(len(rhs));cc.append(j);vv.append(v)
            rhs.append(b)
        def dist(d):return 1. if abs(d) in (1,cols) else np.sqrt(2.)
        for r in range(1,rows-1):
            for c in range(1,cols-1):
                if seeds[y+r,x+c]:continue
                i=r*cols+c
                j=dest[i]
                add([(j,1.),(i,-1.)],0.)
                for d in (-cols-1,-cols,-cols+1,-1,1,cols-1,cols,cols+1):
                    if i+d==j:continue
                    ratio=dist(j-i)/dist(d)
                    add([(j,1.),(i,ratio-1.),(i+d,-ratio)],0.)
        nflow=len(rhs)
        def point(pos,weight):
            r,c=pos-[y,x]
            return [(a*cols+b,weight*(1-abs(r-a))*(1-abs(c-b)))
                    for a in (int(r),int(r)+1) for b in (int(c),int(c)+1)]
        goal=target[box].ravel()-datum
        for j in stations:
            for sign in (-1,1):
                def sample(step,w):return point(p[:,j]+sign*step*normal[:,j],w)
                for terms in (sample(3,1)+sample(1,-1),
                              sample(3,2)+sample(1,-1)+sample(5,-1),
                              sample(3,1/3)+sample(4,1/3)+sample(5,1/3)+sample(0,-1)):
                    required=sum(goal[i]*v for i,v in terms)
                    assert required>0
                    add([(i,-v) for i,v in terms],-required)
        matrix=coo_matrix((vv,(rr,cc)),shape=(len(rhs),h.size)).tocsr()
        limit=np.array(rhs)
        fixed=locked[box].copy()
        def check(local,weak=False):
            mask=fixed.copy()
            bounds=limit.copy()
            if weak:bounds[nflow:]=np.maximum(bounds[nflow:],-.10)
            if local:
                mask[:2]=mask[-2:]=True
                mask[:,:2]=mask[:,-2:]=True
                bounds[:nflow]=np.minimum(0.,.01*(matrix[:nflow]@ref))
            limits=[(t,t) if freeze else ((t-8.,t+8.) if local else (None,None))
                    for t,freeze in zip(ref,mask.ravel())]
            sol=linprog(np.zeros(h.size),A_ub=matrix,b_ub=bounds,bounds=limits,
                        method='highs',options={'primal_feasibility_tolerance':1.e-9})
            if sol.status==2:return 'infeasible'
            if not sol.success:return 'uncertain'
            if not local:return 'relaxed feasible'
            a=sol.x.reshape(h.shape)+datum
            a[mask]=h[mask]
            if np.max(matrix@(a.ravel()-datum)-bounds)>1.e-7:return 'uncertain'
            keep=~seeds[box].copy()
            keep[[0,-1]]=False
            keep[:,[0,-1]]=False
            if not np.array_equal(route(a)[keep],dest.reshape(h.shape)[keep]):
                return 'rounding'
            return 'exact receivers'
        strict=check(True)
        relaxed=check(False)
        cases.append(dict(start=int(src[k]),bounded=strict,relaxed=relaxed,modest=check(True,True),modest_relaxed=check(False,True)))
        if len(cases)==32:break
    return dict(lost=int(lost.size),cases=cases)
