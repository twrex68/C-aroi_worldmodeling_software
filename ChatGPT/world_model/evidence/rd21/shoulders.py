"""Make the two weak shoulder medians 65.30 m above the unchanged floor."""
import clarabel
import numpy as np
from scipy import sparse

from world_model.evidence.br21.fixture import section_coordinates,bank_weight
from world_model.evidence.sb21.fixture import constraints
from world_model.evidence.tv21.verify import section_values,score


def at_depth(reader,terrain,orig,labels,paths,station,case,old,inp):
    y0,y1,x0,x1=bounds=case["bounds"]
    across,reach=section_coordinates(reader,station,bounds)
    base=inp["baseline"]
    cap=bank_weight(across,reach,50.)*np.maximum(0.,inp["parent"]+110.-base)
    cap[inp["fixed"]]=0.
    sy,sx=station["station_chart_yx"]
    cap[sy-y0,sx-x0]=0.
    y,x=np.nonzero(cap>1.e-7)
    limits=constraints(reader,terrain,orig,labels,paths,y+y0,x+x0)
    assert not limits.tied
    free=np.full(base.shape,-1,dtype=int)
    free[y,x]=np.arange(y.size)
    pts=station["profile_chart_yx"]
    z,stencils=section_values(base,reader,pts,bounds)
    previous,_=section_values(old,reader,pts,bounds)
    expected=65.30
    rows=[]
    rhs=[]
    for half in (1000,2000):
        ids=[i for i in range(81) if -half<=50*(i-40)<=-.75*half]
        order=sorted(ids,key=lambda i:previous[i])
        samples={}
        for i in ids:
            row,col=pts[i]
            a=np.zeros(y.size)
            for yy,xx in stencils[i]:
                var=free[yy-y0,xx-x0]
                if var>=0:
                    a[var]=(1-abs(yy-row))*(1-abs(xx-col))
            samples[i]=a
        for prev,nxt in zip(order,order[1:]):
            rows.append(samples[prev]-samples[nxt])
            rhs.append(z[nxt]-z[prev])
        centers=order[(len(order)-1)//2:len(order)//2+1]
        median=np.mean([samples[i] for i in centers],axis=0)
        reference=np.mean([z[i] for i in centers])
        target=z[40]+expected-reference
        rows.extend([median,-median])
        rhs.extend([target+1.e-7,-target+1.e-7])
    I=sparse.eye(y.size,format="csc")
    A=sparse.vstack([limits.matrix(y.size),I,-I,sparse.csc_matrix(rows)],format="csc")
    b=np.r_[limits.bounds,cap[y,x],np.zeros(y.size),rhs]
    s=clarabel.DefaultSettings()
    s.verbose=False
    s.max_threads=1
    s.tol_feas=s.tol_gap_rel=s.tol_gap_abs=1.e-10
    solution=clarabel.DefaultSolver(I,-(old-base)[y,x],A,b,[clarabel.NonnegativeConeT(len(b))],s).solve()
    assert str(solution.status) in ("Solved","AlmostSolved"),str(solution.status)
    delta=np.clip(solution.x,0.,cap[y,x])
    assert np.max(A@delta-b)<1.e-6
    field=base.copy()
    field[y,x]+=delta
    heights,_=section_values(field,reader,pts,bounds)
    dim={str(2*half):score(heights,half) for half in (1000,2000)}
    assert all(abs(r["incision_m"]-expected)<1.e-5 for r in dim.values())
    return field,dim
