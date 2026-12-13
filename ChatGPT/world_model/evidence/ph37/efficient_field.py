"""Exact shortcut for independent fine-sample evaluations in the existing hill field."""

import numpy as np
from numba import njit, prange


@njit(parallel=True)
def contribution(pos,ids,starts,vectors,squared,z0,dz,width,depth,head,wchange,dchange,hchange,active,rough,glacial,resistance):
    n=len(pos)
    out=np.empty(n)
    nearest=np.empty(n)
    for p in prange(n):
        best=1.e30; mind=1.e30
        hill=active[p]; broken=rough[p]*(1.-hill); ice=glacial[p]*(1.-hill)
        for k in ids:
            a=pos[p,0]-starts[k,0]; b=pos[p,1]-starts[k,1]
            t=min(1.,max(0.,(a*vectors[k,0]+b*vectors[k,1])/squared[k]))
            a-=t*vectors[k,0]; b-=t*vectors[k,1]
            d=np.sqrt(a*a+b*b)
            mind=min(mind,d)
            bed=z0[k]+t*dz[k]
            if bed+min(.65*d,45.)>best:
                continue
            # tanh(x) >= x/(1+x) for x >= 0. The rest of the omitted terms add nonnegative relief.
            # The margin keeps any rounding in the bound below the resolution of a height comparison.
            lower=hill*88.*13.*d/(88.+13.*d)+(1.-hill)*1.15*d
            lower+=broken*68.*8.*d/(68.+8.*d)
            lower+=ice*76.*9.*d/(76.+9.*d)
            if bed+resistance[p]*lower>best+1.e-8:
                continue
            w=width[k]+t*wchange[k]; ex=depth[k]+t*dchange[k]; form=head[k]+t*hchange[k]
            gentle=1.15*d+2.1*np.log1p((d/.82)**1.55)
            valley=13.*d+12.*np.log1p((d/.72)**1.75)
            sides=hill*88.*np.tanh(valley/88.)+(1.-hill)*gentle
            sides+=broken*68.*np.tanh((8.*d+4.4*np.log1p((d/.7)**2))/68.)
            sides+=ice*76.*np.tanh((9.*d+5.2*d*d)/76.)
            highbank=ex*(-np.expm1(-min(64.,(d/max(w,.001))**1.72)))
            initiation=9.5*(1.-form)*np.log1p((d/.44)**2)
            changed=bed+resistance[p]*sides+(hill+.60*broken+.40*ice)*(highbank+initiation)
            best=min(best,changed)
        out[p]=best;nearest[p]=mind
    return out,nearest
