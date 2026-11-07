"""Add a source-gradient join to the existing Stage F producer.

REUSE CHECK: v21 owns actual-source adaptation; source-support v19 owns raw
feature trees. Seam-grade/integrity operate on already built terrain, not on
source slope constraints. Searches for Poisson/sparse Laplacian/gradient-domain
joins found no reusable fitting kernel. Extend Stage F, preserving every parent
function and its production HOLD. See earth_feature_adaptation_v1.md.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v21.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='1c501b96ed229b52910902e01abb8d3104e1a0b91521e6ea4481428ca0d0bdd2'
addition=r'''


def join_earth_gradients(base_m, valid, held, east_difference_m, south_difference_m,
                         east_conductance, south_conductance, *, rtol=1e-10,
                         atol=1e-9, maxiter=4000):
    """Least-squares source-gradient fit with exact supplied held heights.

    ALL terrain families must start and stop with 6-12 varied qualified fine
    GIS/scientific-image references per subclass. This static fitting kernel
    neither admits a bank nor certifies morphology/drainage or generates an
    assignment. Positive conductances and oriented height differences are
    explicit inputs; no seam is flattened and no unrelated noise is introduced.
    """
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import cg
    base=np.asarray(base_m);v=np.asarray(valid);fixed=np.asarray(held)
    if base.ndim!=2 or min(base.shape)<2 or base.dtype.kind!='f':raise ValueError('Join base registration/type')
    if v.shape!=base.shape or fixed.shape!=base.shape or v.dtype.kind!='b' or fixed.dtype.kind!='b':
        raise ValueError('Join mask registration/type')
    if not v.any() or not np.isfinite(base[v]).all():raise ValueError('Join valid heights')
    if not (np.isfinite(rtol) and np.isfinite(atol) and 0<rtol<1 and atol>=0 and isinstance(maxiter,int) and maxiter>0):
        raise ValueError('Join convergence controls')
    h,w=base.shape;n=base.size;free=v&~fixed
    lab,nlab=ndimage.label(v,ndimage.generate_binary_structure(2,1))
    anchored=np.zeros(nlab+1,bool);anchored[lab[v&fixed]]=True
    if np.any(~anchored[lab[free]]):raise ValueError('Unanchored connected join component')
    indices=np.arange(n,dtype=np.int64).reshape(base.shape)
    specs=((indices[:,:-1],indices[:,1:],east_difference_m,east_conductance),
           (indices[:-1],indices[1:],south_difference_m,south_conductance))
    pparts=[];qparts=[];gparts=[];cparts=[]
    vf=v.ravel();bf=base.astype(np.float64).ravel()
    for p,q,g,c in specs:
        g=np.asarray(g,dtype=np.float64);c=np.asarray(c,dtype=np.float64)
        if g.shape!=p.shape or c.shape!=p.shape:raise ValueError('Join edge registration')
        use=vf[p]&vf[q]
        if not np.isfinite(g[use]).all() or not np.isfinite(c[use]).all() or np.any(c[use]<=0):
            raise ValueError('Join edge differences/conductance')
        pparts.append(p[use]);qparts.append(q[use]);gparts.append(g[use]);cparts.append(c[use])
    p=np.concatenate(pparts);q=np.concatenate(qparts);g=np.concatenate(gparts);c=np.concatenate(cparts)
    m=int(free.sum())
    if not m:return base.copy(),dict(status='JOIN_NULL_NO_FREE_CELLS',iterations=0,free_cells=0)
    lookup=np.full(n,-1,np.int64);lookup[free.ravel()]=np.arange(m)
    pi=lookup[p];qi=lookup[q];fp=pi>=0;fq=qi>=0;both=fp&fq
    residual_target=g-(bf[q]-bf[p]);rhs=np.zeros(m);diagonal=np.zeros(m)
    np.add.at(rhs,pi[fp],-c[fp]*residual_target[fp]);np.add.at(rhs,qi[fq],c[fq]*residual_target[fq])
    np.add.at(diagonal,pi[fp],c[fp]);np.add.at(diagonal,qi[fq],c[fq])
    if np.any(diagonal<=0):raise ValueError('Isolated free join node')
    rows=np.concatenate((np.arange(m),pi[both],qi[both]));cols=np.concatenate((np.arange(m),qi[both],pi[both]))
    values=np.concatenate((diagonal,-c[both],-c[both]));matrix=coo_matrix((values,(rows,cols)),shape=(m,m)).tocsr()
    iteration=[0]
    def tick(x):iteration[0]+=1
    correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                       M=diags(1./diagonal),callback=tick)
    error=matrix@correction-rhs;threshold=max(atol,rtol*float(np.linalg.norm(rhs)))
    if info!=0 or not np.isfinite(correction).all() or float(np.linalg.norm(error))>threshold:
        raise ValueError('Source-gradient join failed convergence: '+str((info,float(np.linalg.norm(error)),threshold)))
    result=base.astype(np.float64,copy=True);result[free]+=correction
    # Values outside ownership, including invalid bit patterns, originate only
    # from the unchanged input. There is no post-solve smoothing/floor repair.
    assert np.array_equal(result[v&fixed],base[v&fixed])
    final_error=result.ravel()[q]-result.ravel()[p]-g
    report=dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,edges=len(p),iterations=iteration[0],
        residual_l2=float(np.linalg.norm(error)),residual_limit=threshold,
        edge_error_energy_before=float(np.dot(c,residual_target**2)),edge_error_energy_after=float(np.dot(c,final_error**2)),
        maximum_correction_m=float(np.max(abs(correction))),held_values_exact=True,
        limitations=['No physical erosion or material law.', 'No feature assignment, channel or outlet invented.',
        'Harmonic interior changes can alter slope and drainage; saved checks remain required.',
        'No bank, morphology, no-copy or full terrain admission.'])
    return result,report
'''
body=raw.decode('utf-8')+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
body='# REUSE CHECK v22: same-line source-gradient join; see make_plains_stage_v22.py.\n'+body
tail='if __name__ == "__main__":\n    main()'
if tail in body:body=body.replace(tail,'')+'\n'+tail+'\n'
p=here/'l3_plains_stage_v22.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
