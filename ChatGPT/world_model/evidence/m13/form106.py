"""Structural relief and drainage competition on the original 106 footprint."""
import sys
from heapq import heappop,heappush
from time import perf_counter
import numpy as np
from scipy.ndimage import distance_transform_edt,zoom,gaussian_filter
from numba import njit

@njit
def erode(a,active,seed,width,dx,dy,resist,weight,exposure,grade=.036):
    # Route in order of the lowest reachable saddle, resolving depressions
    # from outside in. A small grading term avoids level lake surfaces.
    steps=(-width-1,-width,-width+1,-1,1,width-1,width,width+1)
    lengths=(np.hypot(dx,dy),dy,np.hypot(dx,dy),dx,dx,np.hypot(dx,dy),dy,np.hypot(dx,dy))
    seen=~active
    order=np.empty(a.size,np.int32)
    q=[(0.,np.int64(-1))]
    heappop(q)
    for j in seed:heappush(q,(a[j],np.int64(j)))
    count=0
    rec=np.zeros(a.size,np.int32)
    area=np.ones(a.size)
    span=np.ones(a.size)
    while q:
        v,i=heappop(q)
        if active[i]:
            order[count]=i
            count+=1
            best=0.
            for k in range(8):
                j=i+steps[k]
                slope=(v-a[j])/lengths[k]
                if seen[j] and slope>best:
                    best=slope
                    rec[i]=j
                    span[i]=lengths[k]
            assert best>0.
        for k in range(8):
            j=i+steps[k]
            if not seen[j]:
                seen[j]=True
                a[j]=max(a[j],v+grade*lengths[k]*resist[j]**2)
                heappush(q,(a[j],np.int64(j)))
    assert count==active.sum()
    for qid in range(count-1,-1,-1):
        i=order[qid]
        area[rec[i]]+=area[i]
    for qid in range(count):
        i=order[qid]
        j=rec[i]
        alpha=exposure*weight[i]*np.sqrt(area[i]*dx*dy)/span[i]/resist[i]
        drop=alpha*(a[i]-a[j])/(1+alpha)
        cap=195.*weight[i]+.01
        a[i]-=cap*np.tanh(drop/cap)
    return area

@njit
def limit(z,mask,W,dx,dy,lower,upper,strength):
    # Multiple directional sweeps propagate slope limits into ridges.
    diag=np.hypot(dx,dy)
    for turns in range(3):
        for step in (1,-1):
            for k in range(W+1,z.size-W-1):
                i=k if step==1 else z.size-1-k
                if not mask[i]:continue
                m=strength[i]
                v=min(z[i],z[i-step*W]+m*dy,z[i-step]+m*dx,
                      z[i-step*W-step]+m*diag,z[i-step*W+step]+m*diag)
                z[i]=max(lower[i],min(upper[i],v))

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
        base[sl]=z[k]
        fixed[sl]=pins[k]
        code[sl]=codes[k]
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
    rng=np.random.default_rng(1062026)
    def field(sx,sy):
        b=rng.normal(size=(max(4,int(H*ns/sy)),max(4,int(W*dx/sx))))
        return zoom(b,(H/b.shape[0],W/b.shape[1]),order=3)
    y,x=np.ogrid[:H,:W]
    rad=np.hypot((y-summit[0])*ns,(x-summit[1])*dx)
    fade=smooth((dist-250)/4700)*smooth((base-270)/850)
    # Long axis follows the authored bearing. Folded subsidiary divides
    # break up the former single rounded shoulder at several scales.
    from spine import backbone,sheet
    X=(x-summit[1])*dx/1000
    Y=(summit[0]-y)*ns/1000
    mass=backbone(X,Y,peak,field,summit)
    prior=base.copy()
    for k in np.flatnonzero(stamp):prior[box(k)]=g['prior'][k]
    blend=smooth((dist-250)/11500)
    fabric=base+blend*(mass-base)
    fabric[~domain]=base[~domain]
    panels=[('01    Original',base),('02    C-019',prior)]
    if g['job']=='shape':
        sheet(g,panels+[('03    Proposed divide',fabric)],dx,ns,'PLAN')
        g['save']('FRAME.json',dict(summit=list(map(int,summit)),shape=[int(H),int(W)],dx=dx,ns=ns))
        return
    # Equal-height controls influence their surroundings only as far as
    # needed for a continuous transition. The summit is unique.
    near,ix=distance_transform_edt(~fixed,sampling=(ns,dx),return_indices=True)
    # Let the inherited high spill lines carry their shoulders across the
    # fall line. The shape correction is long-wave, before small channels.
    strength_at_pins=gaussian_filter(np.exp(-(near/3800)**2),(28,32))
    freedom=np.clip(1-1.31*strength_at_pins,0,1)
    delta=fabric-base
    fabric=base+freedom*np.maximum(delta,-.21*near-65)
    fabric[~domain]=base[~domain]
    level=base[tuple(ix)]
    lower=np.maximum(250.,level-near*.72)
    upper=np.minimum(peak-1.,level+near*.66)
    upper[oldpaths]=np.minimum(upper[oldpaths],base[oldpaths])
    upper[fixed]=base[fixed]
    lower=np.minimum(lower,upper)
    lower[fixed]=base[fixed]

    rock=1.+.23*np.tanh(field(2700,5700))+.16*np.tanh(field(710,1400))+.12*np.tanh(field(205,380))+.14*np.tanh(field(64,75))
    strength=np.clip(.68*rock,.42,1.02)
    relief=np.zeros_like(base)
    for scale,amp in [(3100,139),(1340,86),(620,44),(295,23),(132,11),(61,4)]:
        f=field(scale,scale*1.27)
        relief+=amp*(.65-np.abs(f)+.38*f)
    raw=fabric+fade*smooth(rad/1600)*relief
    raw=np.minimum(raw,peak-1.-np.minimum(225,.041*rad))

    raw[domain]=np.clip(raw[domain],lower[domain],upper[domain])
    raw[~domain]=base[~domain]
    def clamp(a):
        limit(a.ravel(),domain.ravel(),W,dx,ns,lower.ravel(),upper.ravel(),strength.ravel())
    clamp(raw)
    body=raw.copy()
    formed=perf_counter()
    for step in range(16):
        # Uplift away from the base and repeated upstream incision.
        body+=fade*(12*rock*smooth(rad/1400)+(.036*(raw-body)))
        body[~domain]=base[~domain]
        body[fixed]=base[fixed]
        area=erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),fade.ravel(),.132,.036)
        clamp(body)
    # Keep the broad divide from the pre-incision design. Vary the
    # direction of local channel bends below the scale of the main spurs.
    from scipy.ndimage import map_coordinates
    sy=field(1100,1400)*104+field(400,380)*31
    sx=field(1400,1100)*114+field(385,430)*34
    factor=fade*smooth(near/850)
    warp=map_coordinates(body,[y+sy*factor/ns,x+sx*factor/dx],order=1,mode='nearest')
    body=warp+.17*gaussian_filter(fabric-warp,(23,27))*factor
    # Preserve the resolved C-019 microrelief nearest the fixed lines.
    fraction=smooth((near-260)/1650)
    body=prior+fraction*(body-prior)

    # Regenerate tributaries across the joins. Recondition only the places
    # with missing grade, retaining the earlier incision on the steeper faces.
    clamp(body)
    saved=body.copy()
    for step in range(6):
        body+=fade*(7*rock*smooth(rad/1250)+.035*(saved-body))
        body[~domain]=base[~domain]
        body[fixed]=base[fixed]
        erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),fade.ravel(),.076,.065)
        clamp(body)
    # Smooth transitions in rock while keeping the measured controls exact.
    body=gaussian_filter(body,.91)
    body=base+smooth((dist-250)/2300)*(body-base)
    body[fixed]=base[fixed]
    body[~domain]=base[~domain]
    clamp(body)
    graded=perf_counter()
    from world_model.evidence.ht35.landform import neighbors
    sys.path.insert(0,str(g['E']/'hm33'))
    from world_model.evidence.ht35.routing import fill,direction
    work=z.copy()
    for k in np.flatnonzero(stamp):work[k]=body[box(k)]
    valid=np.ones_like(wet)
    nb=neighbors(p)
    final=fill(work,valid,wet,nb,ns,ew)
    dest=direction(final,valid,wet,nb,ns,ew)
    mapped=base.copy()
    for k in np.flatnonzero(stamp):mapped[box(k)]=final[k]
    sheet(g,panels+[('03    C-020 after routing',mapped)],dx,ns,'CONTOURS')
    done=perf_counter()
    out=g['out']
    values=final[stamp]
    g['save']('BUILD.json',dict(formed_s=formed-t,erosion_s=graded-formed,routing_s=done-graded,
        peak=float(final.max()),fixed_error=float(abs(final[pins]-z[pins]).max()),fixed_changes=int((final[pins]!=z[pins]).sum()),
        changed_elsewhere=int((final[~stamp]!=z[~stamp]).sum()),changed=int((values!=z[stamp]).sum()),
        rerouted=int((codes!=dest).sum()),repair_max=float((final-work).max()),filled_over_1=int((final-work>1).sum())))
    np.savez_compressed(out/'SURFACE.npz',height=values,codes=dest[stamp],native=p[stamp],prior=z[stamp],before=work[stamp],
        structure=np.stack([raw[box(k)] for k in np.flatnonzero(stamp)]),pins=pins[stamp],outside_directions=dest[~stamp],
        parent_sha256=g['digest'](g['src']),ns=ns,ew=ew[stamp])






