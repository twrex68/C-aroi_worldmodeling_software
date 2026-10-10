"""Source-level bank lower bounds with conservative hillslope transport.

Pilot NumPy/Python kernels; not a production throughput claim. Floor-free runs
delegate to the unchanged engine. Lower bounds restrict removal of existing
material: they never add material after transport or change held water cells.
"""
import numpy as np


def incise(order, recv, z, acc, dist, protect, k, m, dt, crit, floor, area):
    withheld = 0.0
    count = 0
    for c in order:
        r = recv[c]
        if r < 0 or protect[c] or acc[c] < crit[c] or z[r] >= z[c]:
            continue
        a = k[c] * acc[c]**m * dt / dist[c]
        wanted = (z[c] + a*z[r]) / (1+a)
        limited = max(wanted, floor[c])
        if limited > wanted:
            count += 1
            withheld += (limited-wanted)*area[c]
        z[c] = limited
    return dict(incision_limited_cells=count, incision_withheld_m_km2=float(withheld))


def diffuse(z, protect, gyy, gxy, gyx, gxx, area, D, sc, dt, n_sub, floor):
    """Limit outgoing face volumes against each donor's available material.

    All outgoing faces share the same donor factor, so multiple faces cannot
    collectively erode below a bound. A face applies identical opposite volumes
    to its two cells. Protected cells exchange no diffusion volume, as in v4.
    """
    H,W=z.shape
    py=np.asarray(protect).reshape(H,W).astype(bool)
    A=np.asarray(area).reshape(H,W)
    df=np.asarray(D).reshape(H,W)
    low=np.asarray(floor).reshape(H,W)
    ly=np.hypot(np.asarray(gyy,float),np.asarray(gxy,float)).reshape(H,W)*1000
    lx=np.hypot(np.asarray(gyx,float),np.asarray(gxx,float)).reshape(H,W)*1000
    before=float(np.sum(z*A))
    limited_count=0;withheld=0.
    for _ in range(n_sub):
        vols=[]
        for axis,length,width in ((0,ly,lx),(1,lx,ly)):
            sa=(slice(0,-1),slice(None)) if axis==0 else (slice(None),slice(0,-1))
            sb=(slice(1,None),slice(None)) if axis==0 else (slice(None),slice(1,None))
            dist=.5*(length[sa]+length[sb]);face=.5*(width[sa]+width[sb])
            dc,dn=df[sa],df[sb]
            dfac=np.divide(2*dc*dn,dc+dn,out=np.zeros_like(dc),where=(dc>0)&(dn>0))
            slope=np.clip((z[sa]-z[sb])/dist,-.9*sc,.9*sc)
            v=dfac*slope/(1-(slope/sc)**2)*face*(dt/n_sub)/1e6
            v=np.where(py[sa]|py[sb],0.,v)
            vols.append((sa,sb,v))
        outgoing=np.zeros_like(z)
        for sa,sb,v in vols:
            outgoing[sa]+=np.maximum(v,0);outgoing[sb]+=np.maximum(-v,0)
        available=np.maximum(z-low,0)*A
        factor=np.ones_like(z)
        np.divide(available,outgoing,out=factor,where=outgoing>0)
        np.minimum(factor,1,out=factor)
        delta=np.zeros_like(z)
        for sa,sb,v in vols:
            adjusted=v*np.where(v>=0,factor[sa],factor[sb])
            limited_count+=int(np.count_nonzero(adjusted!=v))
            withheld+=float(np.sum(np.abs(v)-np.abs(adjusted)))
            delta[sa]-=adjusted;delta[sb]+=adjusted
        z+=delta/A
    return dict(diffusion_limited_faces=limited_count,diffusion_withheld_m_km2=withheld,
                diffusion_volume_residual_m_km2=float(np.sum(z*A))-before)
