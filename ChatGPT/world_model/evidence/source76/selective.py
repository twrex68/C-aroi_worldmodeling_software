"""Source-first contributing area, anchored channel incision, no direct bank lowering."""
import numpy as np
from numba import njit
from regional import accumulate

def choose(z,edges,terminal,preferred=None):
    ids=np.arange(z.size).reshape(z.shape)
    q=ids.copy()
    best=np.zeros_like(z)
    for a,b,length in edges:
        grade=(z[a]-z[b])/length
        for i,j,g in ((a,b,grade),(b,a,-grade)):
            tie=(g==best[i])&(g>0)
            first=ids[j]<q[i]
            if preferred is not None:
                prior=preferred.reshape(z.shape)[i]
                first=(ids[j]==prior)|((q[i]!=prior)&first)
            hit=(g>best[i])|(tie&first)
            np.copyto(q[i],ids[j],where=hit)
            np.copyto(best[i],g,where=hit)
    q[terminal]=ids[terminal]
    return q.ravel()

@njit
def grade(z,q,k,free):
    # Downstream boundary condition after accumulation. Never deepen a control.
    target=z.copy()
    for i in np.argsort(z):
        if free[i]:
            target[i]=z[i]-(z[i]-target[q[i]])*(k[i]/(1.+k[i]))
    return z-target

def limit(z,q,edges,run,desired,required=None):
    # For each donor i, receiver r, alternative j, protect the slope gap.
    # Deeper r helps. Bound the combined adverse effect of lowering i and j.
    flat=z.ravel()
    live=q!=np.arange(q.size)
    fall=flat-flat[q]
    if np.any(fall[live]<=0):raise ValueError('Non-descending link')
    bound=np.minimum(desired,.95*fall)
    rows=np.arange(q.size).reshape(z.shape)
    if required is not None:live &= required.ravel()
    for a,b,length in edges:
        for i,j in ((rows[a],rows[b]),(rows[b],rows[a])):
            take=live[i]&(q[i]!=j)&((desired[i]>0)|(desired[j]>0))
            x,y=i[take],j[take]
            ratio=np.broadcast_to(length,i.shape)[take]/run[x]
            margin=np.maximum(0.,fall[x]*ratio-(flat[x]-flat[y]))
            donor=np.maximum(0.,ratio-1.)*desired[x]
            cost=donor+desired[y]
            scale=np.minimum(1.,.95*margin/np.maximum(cost,1.e-30))
            ii=donor>0
            bound[x[ii]]=np.minimum(bound[x[ii]],desired[x[ii]]*scale[ii])
            bound[y]=np.minimum(bound[y],desired[y]*scale)
    return bound

def carve(z,q,edges,terminal,free,local,inflow,run,rock,required=None):
    if np.any(free&terminal) or not np.array_equal(q,choose(z,edges,terminal,q)):
        raise ValueError('Unverified graph or editable outlet')
    # The queue releases a receiver only after every donor has arrived.
    area,_=accumulate(q,local+inflow,np.zeros(q.size,bool))
    k=5.*np.sqrt(area)*.05/run*np.exp(-.35*np.clip(rock.ravel(),-2.,2.))
    desired=grade(z.ravel(),q,k,free.ravel())
    cut=limit(z,q,edges,run,desired,required)
    final=z-cut.reshape(z.shape)
    check=choose(final,edges[::-1],terminal,q)
    if np.any((check!=q)&(True if required is None else required.ravel())):raise ValueError(f'Changed {np.count_nonzero(check!=q)} receivers')
    assert np.array_equal(z[~free],final[~free])
    if required is not None:
        return final,area,desired,cut,check
    return final,area,dict(eligible=int(free.sum()),incised=int((final<z).sum()),
        median_m=float(np.median(cut[free.ravel()])),max_m=float(cut.max()),
        mean_proposed_m=float(desired[free.ravel()].mean()),mean_actual_m=float(cut[free.ravel()].mean()),
        confluences=int((np.bincount(q[~terminal.ravel()],minlength=q.size)>=2).sum()))
