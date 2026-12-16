"""Scale-aware valley sides on an existing D8 surface. Units are metres."""
import numpy as np
from scipy import ndimage as nd
from numba import njit

@njit
def _constrain(z, q, locked, proposal, w, active):
    # Every winning D8 slope defines a linear inequality against each rival.
    # Project in change space, leaving a fraction of the original margin.
    a=proposal.copy()
    for sweep in range(24):
        violations=0
        for i in active:
            j=q[i]
            if i==j:continue
            y,x=divmod(i,w)
            jy,jx=divmod(j,w)
            dj=np.hypot(jy-y,jx-x)
            for dy in range(-1,2):
                for dx in range(-1,2):
                    if y+dy<0 or y+dy>=z.size//w or x+dx<0 or x+dx>=w:continue
                    k=i+w*dy+dx
                    if k==j:continue
                    # k == i checks strict descent against a zero slope.
                    ratio=0. if k==i else dj/np.hypot(dy,dx)
                    margin=(z[i]-z[j])-ratio*(z[i]-z[k])
                    loss=a[j]-a[i]+ratio*(a[i]-a[k])
                    if loss<=.94*max(0.,margin):continue
                    violations+=1
                    if sweep>=16:
                        a[i]=a[j]=a[k]=0.
                    else:
                        ci=1.-ratio
                        denom=ci*ci*(0. if locked[i] else 1.)+(0. if locked[j] else 1.)+ratio*ratio*(0. if locked[k] else 1.)
                        if denom>0:
                            step=(loss-.85*margin+1e-9)/denom
                            if not locked[i]:a[i]+=ci*step
                            if not locked[j]:a[j]-=step
                            if not locked[k]:a[k]+=ratio*step
        if not violations:break
    return a

def shape(z,q,area,locks,spacing):
    """Focus existing cross-valley relief in small drainages without a fixed channel width."""
    km2=area.reshape(z.shape)*(spacing/1000.)**2
    strength=np.clip((km2-.5)/1.5,0,1)*np.clip((30-km2)/20,0,1)
    strength[locks]=0
    # Smooth the line support across the valley, then return material to
    # the inner slopes. Suppress crowding at confluences and fade near locks.
    core=np.minimum(1.,nd.gaussian_filter(strength,95/spacing)*np.sqrt(2*np.pi)*95/spacing)
    flank=nd.gaussian_filter(core,160/spacing)
    span=nd.maximum_filter(z,2*round(500/spacing)+1)-nd.minimum_filter(z,2*round(500/spacing)+1)
    scale=np.minimum(4.,.075*nd.gaussian_filter(span,200/spacing))
    target=(flank-core)*scale*np.minimum(1.,nd.distance_transform_edt(~locks)*spacing/350)
    free=(abs(target)>1e-4)&~locks
    active=np.flatnonzero(nd.maximum_filter(free,3))
    change=_constrain(z.ravel(),q.ravel(),(~free).ravel(),np.where(free,target,0.).ravel(),z.shape[1],active)
    return z+change.reshape(z.shape)
