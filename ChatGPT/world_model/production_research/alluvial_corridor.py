"""Rework valley deposits on an existing DEM without rebuilding the uplands."""
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
from .floodplain import ease, bend_frame
from .valley_landscape import fabric


@njit
def contributing_cells(ground, wet):
    """Truncate upstream area at the study edge. Only local input is used."""
    h,w=ground.shape
    a=ground.ravel()
    area=np.ones(a.size)
    for i in np.argsort(a)[::-1]:
        if wet.flat[i]:
            continue
        y,x=i//w,i%w
        best=0.
        outlet=-1
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not (0<=y+dy<h and 0<=x+dx<w) or not (dy or dx):
                    continue
                j=i+w*dy+dx
                drop=(a[i]-a[j])/(1.41421356237 if dx*dy else 1.)
                if drop>best:
                    best=drop
                    outlet=j
        if outlet>=0:
            area[outlet]+=area[i]
    return area.reshape(ground.shape)


def history(axis,radius,points,pitch,seed):
    """Trace abandoned arcs using spatially lagged bend migration and drift."""
    path=axis*pitch
    step=np.median(np.linalg.norm(np.diff(path,axis=0),axis=1))
    frame=bend_frame(path,pitch)
    line=gaussian_filter1d(path,120/step,axis=0)
    rng=np.random.default_rng(seed)
    drift=gaussian_filter1d(rng.standard_normal(len(line)),1500/step)
    drift/=max(drift.std(),1.e-6)
    index=np.arange(len(line))
    swale=np.zeros(len(points))
    ridge=np.zeros_like(swale)
    for age in (.43,.76,1.):
        source=index-age*(1500/step)
        curve=np.interp(source,index,frame[:,2])
        slip=np.interp(source,index,drift)
        displacement=age*radius*(11*curve+3.8*slip)
        track=line+frame[:,:2]*displacement[:,None]
        # Densify before sampling so adjacent sections cannot imprint separate pits.
        t=np.arange(0,len(track)-1,.25)
        distance,near=cKDTree(np.column_stack([np.interp(t,index,c) for c in track.T])).query(points)
        k=t[near].astype(int)
        size=radius[k]*(.46+.36*age)
        strength=ease((abs(displacement[k])/radius[k]-1.)/3.)
        swale=np.maximum(swale,strength*np.exp(-.5*(distance/size)**2))
        ridge=np.maximum(ridge,strength*np.exp(-.5*((distance-2*size)/(.72*size))**2))
    return swale,ridge


def grade_contact(z,wet,offset,col,pitch):
    """Spread one-sided scarps away from a shared drainage divide."""
    result=z.copy()
    left=col-1
    width=850.
    common=np.maximum(z[:,left],z[:,col])
    # Retain the actual divide profile. Introduce a shoulder on its low side
    # with a variable reach set by the height of the contact step.
    for bank,direction in ((left,-1),(col,1)):
        step=np.maximum(0.,common-z[:,bank+direction])
        reach=gaussian_filter1d(np.clip(240.+step*42.,250.,width),2.)
        for n in range(1,int(width/pitch)+1):
            x=bank+n*direction
            if not 0<=x<z.shape[1]:
                break
            share=(1-ease(n*pitch/reach))*ease((offset[:,x]-200)/400.)
            shoulder=common-.005*n*pitch
            result[:,x]+=share*np.maximum(0.,shoulder-z[:,x])
    return np.where(wet,z,result)


def rebuild(z,wet,axis,station,levels,radius,depth,seam,pitch,seed):
    y,x=np.indices(z.shape)
    dy=y-axis[station,0]
    dx=x-axis[station,1]
    r=radius[station]
    water=levels[station]
    off=pitch*np.hypot(dy,dx)-r
    rise=z-water
    # Protect high ground even on a spur that approaches the active river.
    weight=(1-ease((off-2350)/1050))*(1-ease((rise-45)/30))
    weight*=ease(np.minimum(x,z.shape[1]-1-x)*pitch/1200.)
    work=(weight>0)&~wet
    rng=np.random.default_rng(seed)
    deposits=fabric(z.shape,pitch,rng,[(670,1.),(230,.49),(92,.18)])
    former,levee=history(axis,radius,np.column_stack((y[work],x[work]))*pitch,pitch,seed+1)
    area=contributing_cells(np.where(wet,water,z),wet)*pitch**2/1.e6
    sources=ease((np.log1p(area/.08)-.55)/2.2)
    sources[wet]=0.
    # Narrow feeder beds with wider shoulders. These depend on runoff from
    # the retained relief, not random placement of cuts along the river.
    feeder=np.minimum(1.,2.1*gaussian_filter(sources,53/pitch)+
                      2.8*gaussian_filter(sources,145/pitch))
    supply=np.tanh(deposits[work])
    distance=off[work]
    zrel=rise[work]
    height=depth[station[work]]
    terrace=ease((supply+.38*former-.02)/.46)
    scour=np.maximum(feeder[work],former*.88)
    # Retained terrace islands, scroll ridges and connected channels.
    low=1.1+.0017*distance
    bench=(.42+.56*terrace)*zrel+height*(.36+.66*levee+.52*supply)
    bed=low+(np.maximum(low,bench)-low)*(1-.94*scour)
    # Retain the active bank except at the larger feeder mouths.
    bank=(1-ease(distance/390))*(1-.86*feeder[work])*height*(1.1+.83*supply)
    bed+=ease((distance-250)/240)*(1-ease((distance-1300)/600))*terrace*height*(1.05+.76*supply)*(1-scour)
    target=water[work]+bed+bank
    out=z.copy()
    out[work]+=weight[work]*(target-z[work])
    if seam is None:  # Single district, no shared face.
        return out
    return grade_contact(out,wet,off,seam,pitch)


@njit
def retain_outlets(raw,prior,valid,wet,blocked,col):
    """Reopen only blocked routes on the original district interiors.

    On the parent, paired dry contact columns are graded after the two
    interiors drain. A feasible descent therefore exists without using
    either paired column. The trace stops on the first connected wet cell.
    """
    h,w=prior.shape
    seen=np.zeros(prior.shape,np.bool_)
    for start in np.flatnonzero(blocked):
        y,x=start//w,start%w
        while not wet[y,x] and not seen[y,x]:
            seen[y,x]=True
            raw[y,x]=min(raw[y,x],prior[y,x])
            best=prior[y,x]
            r,c=y,x
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    i,j=y+dy,x+dx
                    if not (0<=i<h and 0<=j<w and valid[i,j]):
                        continue
                    if (j==col or j==col-1) and not (wet[i,col] or wet[i,col-1]):
                        continue
                    if prior[i,j]<best:
                        best=prior[i,j]
                        r,c=i,j
            assert best<prior[y,x]
            y,x=r,c
    return int(seen.sum())
