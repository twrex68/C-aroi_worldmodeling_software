"""Screen nonoverlapping 4 km main-stream blocks at matched sites."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates, distance_transform_edt
from scipy.signal import find_peaks
from .valley_refinement import _graph

def samples(z,to,domain,fixed,step):
    w=z.shape[1]
    ids=np.flatnonzero(domain)
    flux=np.full(z.size,float(np.prod(step)))
    _graph(ids[np.argsort(-z.ravel()[ids])],to,flux)
    trunk=ids[flux[ids]>=12e6]
    # Follow largest donor upstream from each exit, assigning each edge once.
    donor={}
    for i in trunk[np.argsort(flux[trunk])]:
        donor[to[i]]=i
    ends=set()
    ends.update(i for i in trunk if donor[to[i]]!=i or not domain.flat[to[i]])
    pin=distance_transform_edt(~fixed,sampling=step)
    valid=distance_transform_edt(domain,sampling=step)
    for end in sorted(ends):
        line=[to[end],end]
        while line[-1] in donor:line.append(donor[line[-1]])
        pts=np.array(divmod(np.array(line),w)).T*step
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        if s[-1]<4000:continue
        u=np.arange(0,s[-1],100.)
        axis=gaussian_filter1d(np.stack([np.interp(u,s,a) for a in pts.T]),2.5,axis=1,mode='nearest')
        dy,dx=np.gradient(gaussian_filter1d(axis,4,axis=1),axis=1)
        norm=np.array([-dx,dy])/np.maximum(1,np.hypot(dx,dy))
        for k in range(0,len(u)-39,40):
            centre=axis[:,k:k+40]/np.array(step)[:,None]
            if map_coordinates(valid,centre,order=1).min()<1800:continue
            for side in [-1,1]:
                xy=centre[:,:,None]+side*norm[:,k:k+40,None]*np.arange(0,1800,100)/np.array(step)[:,None,None]
                yield dict(end=int(end),km=int(k//10),length=round(s[-1]/1000,2),side=side,
                    pin_m=int(np.median(map_coordinates(pin,centre,order=1))),
                    y=int(centre[0,20]),x=int(centre[1,20])),xy

def measure(section):
    rise=section-section[:,:1]
    inner=rise[:,4:10].mean(1)
    outer=rise[:,12:].mean(1)
    def troughs(v,prom):
        return find_peaks(-gaussian_filter1d(v,1.25),prominence=prom,distance=5)[0]
    def short(p):
        a,b=troughs(inner,p),troughs(outer,p*.65)
        return sum(not np.any(abs(i-b)<=4) for i in a)
    return [round(float(np.median(inner)),1),len(troughs(inner,30)),short(30),short(20),short(40)]

def screen(base, receivers, domain, fixed, spacing, comparisons, inherited=None):
    """Matched longitudinal hollow counts and wall definition.

    Receivers are flat downstream indices. Supply the same reference domain
    and complete upstream coverage for every comparison in one report.
    Output counts are by bank, not independent probability samples.
    """
    base=np.asarray(base,float)
    to=np.asarray(receivers).ravel()
    valid=np.flatnonzero(domain)
    if (base.ndim!=2 or base.shape!=domain.shape or fixed.shape!=base.shape
            or to.size!=base.size or to.dtype.kind not in 'iu'
            or to.min()<0 or to.max()>=base.size or len(spacing)!=2
            or not np.isfinite(spacing).all() or min(spacing)<=0
            or any(v.shape!=base.shape for v in comparisons.values())
            or not np.isfinite(base).all()
            or any(not np.isfinite(v).all() for v in comparisons.values())):
        raise ValueError('invalid bank screen input')
    links=valid[valid!=to[valid]]
    if np.any(base.flat[to[links]]>=base.flat[links]):
        raise ValueError('reference links must descend')
    samples_list=list(samples(base,to,domain,fixed,spacing))
    if not samples_list:
        return [],dict(eligible=0)
    records,coords=zip(*samples_list)
    xy=np.stack(coords,axis=1)
    if inherited is not None and inherited.any():
        dist=distance_transform_edt(~inherited,sampling=spacing)
        for r,d in zip(records,map_coordinates(dist,xy[:,:,:,0],order=1)):
            r['path_m']=int(np.median(d))
    for r in records:r['banks']={}
    for name,grid in [('reference',base),*comparisons.items()]:
        if name=='reference' and grid is not base:
            raise ValueError('reserved comparison name')
        for r,section in zip(records,map_coordinates(grid,xy,order=1)):
            # Steepest 200 m rise between 200 and 1000 m for each
            # station, then median along the 4 km bank.
            grade=(section[:,4:11]-section[:,2:9])/200.
            r['banks'][name]=measure(section)+[round(float(np.median(grade.max(1))),4)]
    eligible=[r for r in records if r['banks']['reference'][0]>=150]
    summary=dict(eligible=len(eligible))
    for name,predicate in [('long',lambda r:r['length']>=12),
                           ('short',lambda r:r['length']<12),
                           ('inherited',lambda r:r.get('path_m',np.inf)<500),
                           ('other',lambda r:r.get('path_m',np.inf)>=500)]:
        rows=[r for r in eligible if predicate(r)]
        stats=summary[name]=dict(banks=len(rows),lines=len(set(r['end'] for r in rows)))
        if not rows:continue
        for key in rows[0]['banks']:
            a=np.asarray([r['banks'][key] for r in rows])
            flags=a[:,2]>=2
            ref=np.asarray([r['banks']['reference'][2]>=2 for r in rows])
            stats[key]=dict(flags_20_30_40=[int((a[:,i]>=2).sum()) for i in (3,2,4)],
                new=int((flags&~ref).sum()),cleared=int((ref&~flags).sum()),
                rise_m=float(np.median(a[:,0])),grade=float(np.median(a[:,5])),
                grade_loss_over_10pct=sum(bool(r['banks'][key][5]<.9*r['banks']['reference'][5]) for r in rows))
    return records,summary

