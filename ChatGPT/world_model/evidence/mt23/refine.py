"""Structural relief and drainage competition on the original 106 footprint."""
import sys

from time import perf_counter
import numpy as np
from scipy.ndimage import distance_transform_edt,zoom,gaussian_filter


def build(g):
    t=perf_counter()
    p,stamp,z,pins,core,ns,ew,codes,wet=[g[k] for k in ('p','stamp','z','pins','core','ns','ew','codes','wet')]
    h,w=z.shape[1:]
    dx=ew[core[0]]
    lo=p[stamp].min(0)-1
    shape=tuple((p[stamp].max(0)-lo+2)*[h,w])
    H,W=shape
    active=np.zeros(shape,bool)
    base=np.zeros(shape)
    fixed=np.zeros(shape,bool)
    code=np.zeros(shape,int)
    def box(k):
        y,x=(p[k]-lo)*[h,w]
        return np.s_[y:y+h,x:x+w]
    for k in np.flatnonzero(stamp):
        sl=box(k)
        base[sl]=g['prior'][k]
        fixed[sl]=pins[k]
        code[sl]=g['pcodes'][k]
        active[sl]=True
    dist=distance_transform_edt(active,sampling=(ns,dx))
    domain=dist>250.
    seed=np.flatnonzero((dist<=250)&(dist>165))
    summit=tuple((p[core[0]]-lo)*[h,w]+core[1:])
    peak=z[core]
    # Retain upper bounds along inherited spill drainage paths and inlets.
    oldpaths=(active&~domain)|fixed
    u=np.flatnonzero(oldpaths)
    shifts=np.array([0,-W,W,-1,1,-W-1,-W+1,W-1,W+1])
    while len(u):
        v=u+shifts[code.ravel()[u]]
        u=v[domain.ravel()[v]&~oldpaths.ravel()[v]]
        oldpaths.ravel()[u]=True
    def smooth(x):
        a=np.clip(x,0,1)
        return a*a*(3.-2*a)
    rng=np.random.default_rng(1062213)
    def field(sx,sy):
        b=rng.normal(size=(max(4,int(H*ns/sy)),max(4,int(W*dx/sx))))
        return zoom(b,(H/b.shape[0],W/b.shape[1]),order=3)
    y,x=np.ogrid[:H,:W]
    rad=np.hypot((y-summit[0])*ns,(x-summit[1])*dx)
    from scipy.ndimage import map_coordinates
    from world_model.evidence.m13.spine import sheet
    older=base.copy()
    for k in np.flatnonzero(stamp):older[box(k)]=g['older'][k]
    panels=[('01    C-022',older),('02    C-021',base)]
    def blur(a,r):return gaussian_filter(a,(r/ns,r/dx))
    # A metric displacement field follows the rock fabric at three
    # scales. Compose short steps so adjacent hillsides turn together.
    margin=distance_transform_edt(~fixed,sampling=(ns,dx))
    free=smooth((dist-260)/2400)*smooth(rad/1300)
    near=blur(smooth(margin/770),180)*smooth(margin/290)
    def velocity():
        large=field(2450,3150)*76
        mid=field(1030,900)*84
        fine=field(375,445)*19
        return free*near*(large+mid+fine)
    u,v=velocity()/dx,velocity()/ns
    a,b=u/8,v/8
    for _ in range(3):
        coords=[y+b,x+a]
        a=a+map_coordinates(a,coords,order=1,mode='nearest')
        b=b+map_coordinates(b,coords,order=1,mode='nearest')
    # Broaden abrupt narrow cuts before resampling. Exponential weights
    # prefer low samples near the floor without expanding a flat shelf.
    def bank(z,scale,depth):
        local=blur(z,scale)
        residual=np.clip((local-z)/depth,-5,5)
        correction=blur(np.exp(residual),scale)
        return local-depth*np.log(correction)
    source=bank(base,40,20)
    source=np.minimum(.48*base+.52*source,base+9)
    source[~domain]=base[~domain]
    raw=map_coordinates(source,[y+b,x+a],order=3,mode='nearest')
    # Limit loss of small-spur contrast. Preserve the unwarped regional
    # profile and fade back before reaching controls or external joins.
    body=blur(raw,18)
    body+=.024*(body-blur(body,295))
    body-=.58*blur(body-base,1050)
    weight=free*smooth(margin/185)
    body=base+weight*(body-base)
    from thalweg import trace
    body,count=trace(base,body,domain,code,shifts,a,b,dx,ns,free,margin)
    body-=.099*free*(body-blur(body,380))
    # Use fine structure from the displaced parent, excluding incisions
    # with large local curvature and newly cut channel floors.
    band=blur(raw,39)-blur(raw,121)
    retain=free*smooth(margin/225)*np.exp(-((raw-body)/29)**2)
    body+=.208*retain*np.clip(band,-21,23)
    body[domain]=np.clip(body[domain],245,peak-.5)
    body[fixed]=base[fixed]
    body[~domain]=base[~domain]
    formed=perf_counter()
    length=np.hypot(a*dx,b*ns)
    stats=dict(channel_samples=count,offset_m=np.percentile(length[domain],[50,90,99]).tolist(),
        protected_path_samples=int(oldpaths.sum()),changes_vs_parent=int((base!=body).sum()))
    graded=perf_counter()
    from world_model.evidence.ht35.landform import neighbors
    sys.path.insert(0,str(g['E']/'hm33'))
    from world_model.evidence.ht35.routing import fill,direction
    work=z.copy()
    for k in np.flatnonzero(stamp):work[k]=body[box(k)]
    valid=np.ones_like(wet)
    nb=neighbors(p)
    final=fill(work,valid,wet,nb,ns,ew)
    # A fixed upstream height only needs an outlet below it. Use the
    # provisional fill to stop each constraint at the first working exit.
    provisional=base.copy()
    for k in np.flatnonzero(stamp):provisional[box(k)]=final[k]
    cap=np.full(base.size,np.inf)
    mask=fixed|(active&~domain)
    start=np.flatnonzero(mask&(provisional>base))
    cap[start]=base.ravel()[start]
    ordered=np.flatnonzero(oldpaths)
    for i in ordered[np.argsort(-base.ravel()[ordered])]:
        if cap[i]==np.inf:continue
        j=i+shifts[code.ravel()[i]]
        if not domain.ravel()[j]:continue
        level=max(base.ravel()[j],cap[i]-.004)
        if provisional.ravel()[j]>level:
            cap[j]=min(cap[j],level)
    cap=cap.reshape(base.shape)
    limited=np.minimum(body,cap)
    # Spread any necessary incision laterally, avoiding single-cell walls.
    from scipy.ndimage import minimum_filter
    lower=limited.copy()
    lower[~active]=np.inf
    for _ in range(7):
        lower=np.minimum(lower,np.minimum(minimum_filter(lower,size=(3,1))+ns*.68,
                                           minimum_filter(lower,size=(1,3))+dx*.68))
        lower=np.minimum(lower,minimum_filter(lower,size=3)+np.hypot(dx,ns)*.68)
    lower[~active]=0.
    # Controls can be the high or the low side of an old incision.
    # Feather the high side too. Neither projection moves a fixed point.
    from scipy.ndimage import maximum_filter
    toe=np.where(fixed,base,-np.inf)
    for _ in range(9):
        toe=np.maximum(toe,np.maximum(maximum_filter(toe,size=(3,1))-ns*.80,
                                      maximum_filter(toe,size=(1,3))-dx*.80))
        toe=np.maximum(toe,maximum_filter(toe,size=3)-np.hypot(dx,ns)*.80)
    # Feather narrow control cuts into the hillside. Restrict this
    # operation to a short distance from a control or restored exit.
    around=distance_transform_edt(~(fixed|np.isfinite(cap)),sampling=(ns,dx))
    local=smooth((310-around)/190)
    soft=limited.copy()
    soft[~active]=np.inf
    for _ in range(5):
        soft=np.minimum(soft,np.minimum(minimum_filter(soft,size=(3,1))+ns*.51,
                                         minimum_filter(soft,size=(1,3))+dx*.51))
        soft=np.minimum(soft,minimum_filter(soft,size=3)+np.hypot(dx,ns)*.51)
    soft[~active]=0.
    lower+=local*(np.minimum(soft,lower)-lower)
    bankcut=blur(limited-lower,45)
    body=np.minimum(cap,np.maximum(toe,np.minimum(limited,lower+.19*bankcut)))
    # Soften both walls next to a one-cell floor while leaving it open.
    body[fixed]=base[fixed]
    for _ in range(2):
        edge=body.copy()
        for aa,bb in [(1,0),(0,1),(1,1),(1,-1)]:
            d=np.hypot(ns*aa,dx*bb)
            left=np.roll(body,(aa,bb),(0,1))
            right=np.roll(body,(-aa,-bb),(0,1))
            lip=np.where(np.minimum(left,right)>body+.46*d,body+.43*d,np.inf)
            edge=np.minimum(edge,np.roll(lip,(aa,bb),(0,1)))
            edge=np.minimum(edge,np.roll(lip,(-aa,-bb),(0,1)))
        body[domain&~fixed]=edge[domain&~fixed]
    body[~domain]=base[~domain]
    stats['control_starts']=int(start.size)
    stats['capped']=int(np.isfinite(cap).sum())
    for k in np.flatnonzero(stamp):work[k]=body[box(k)]
    final=fill(work,valid,wet,nb,ns,ew)
    if (final[pins]!=z[pins]).any() or (final[~stamp]!=z[~stamp]).any():
        # At a perimeter re-entry, the parent path is an exact feasible
        # bound. Log use of this fallback separately.
        stats['fallback']=True
        body[oldpaths]=np.minimum(body[oldpaths],base[oldpaths])
        for k in np.flatnonzero(stamp):work[k]=body[box(k)]
        final=fill(work,valid,wet,nb,ns,ew)
    dest=direction(final,valid,wet,nb,ns,ew)
    mapped=base.copy()
    for k in np.flatnonzero(stamp):mapped[box(k)]=final[k]
    sheet(g,panels+[('03    C-023 after routing',mapped)],dx,ns,'CONTOURS')
    done=perf_counter()
    out=g['out']
    values=final[stamp]
    g['save']('BUILD.json',dict(**stats,formed_s=formed-t,erosion_s=graded-formed,routing_s=done-graded,
        peak=float(final.max()),fixed_error=float(abs(final[pins]-z[pins]).max()),fixed_changes=int((final[pins]!=z[pins]).sum()),
        changed_elsewhere=int((final[~stamp]!=z[~stamp]).sum()),changed=int((values!=z[stamp]).sum()),
        rerouted=int((codes!=dest).sum()),repair_max=float((final-work).max()),filled_over_1=int((final-work>1).sum())))
    np.savez_compressed(out/'SURFACE.npz',height=values,codes=dest[stamp],native=p[stamp],prior=z[stamp],before=work[stamp],
        structure=np.stack([raw[box(k)] for k in np.flatnonzero(stamp)]),pins=pins[stamp],outside_directions=dest[~stamp],
        parent_sha256=g['digest'](g['src']),ns=ns,ew=ew[stamp])

















