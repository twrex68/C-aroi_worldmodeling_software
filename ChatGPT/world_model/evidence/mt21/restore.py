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

@njit
def outlets(z,b,order,W):
    # Edges on the inherited graded surface form a DAG. Dynamic programming
    # chooses a low saddle and uses local excavation to break ties.
    offsets=(-W-1,-W,-W+1,-1,1,W-1,W,W+1)
    rec=np.zeros(z.size,np.int32)
    saddle=z.copy()
    for i in order:
        best=1.e20
        for step in offsets:
            j=i+step
            if b[j]>=b[i]:continue
            cost=saddle[j]+.13*(z[j]-b[j])+.04*z[j]
            if cost<best:
                best=cost
                rec[i]=j
        assert rec[i]!=0
        saddle[i]=max(z[i],saddle[rec[i]])
    cuts=0
    for i in order[::-1]:
        if has_descent(z,i,offsets):continue
        k=i
        while rec[k]!=0:
            j=rec[k]
            top=max(b[j],z[k]-.25)
            if z[j]>top:
                z[j]=top
                cuts+=1
            k=j
            if z[k]==b[k] and rec[k]==0:break
            if has_descent(z,k,offsets) and saddle[k]<=z[k]:break
    return cuts

@njit
def has_descent(z,i,offsets):
    for step in offsets:
        if z[i+step]<z[i]:return True
    return False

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
    rng=np.random.default_rng(1062113)
    def field(sx,sy):
        b=rng.normal(size=(max(4,int(H*ns/sy)),max(4,int(W*dx/sx))))
        return zoom(b,(H/b.shape[0],W/b.shape[1]),order=3)
    y,x=np.ogrid[:H,:W]
    rad=np.hypot((y-summit[0])*ns,(x-summit[1])*dx)
    from scipy.ndimage import map_coordinates
    from world_model.evidence.m13.spine import sheet
    older=base.copy()
    for k in np.flatnonzero(stamp):older[box(k)]=g['older'][k]
    panels=[('01    C-019',older),('02    C-020',base)]
    def blur(a,r):return gaussian_filter(a,(r/ns,r/dx))
    # Detect deficits against nearby relief on C-020. Avoid distributing
    # identical detail over summits, deeply cut faces and apron.
    rms=np.sqrt(blur((base-blur(base,350))**2,740))
    gap=smooth((63-rms)/44)
    gate=smooth((dist-300)/4200)*smooth((base-390)/620)*smooth(rad/1100)
    near=distance_transform_edt(~oldpaths,sampling=(ns,dx))
    gate*=smooth(near/490)
    weight=gate*gap
    # Generate upper branches as catchments on the inherited slope.
    # Long ridges turn as local aspect changes. Interpolate multiple
    # scale lengths to avoid a fixed frequency or repeated orientation.
    gy,gx=np.gradient(blur(base,790),ns,dx)
    norm=np.sqrt(gx*gx+gy*gy+.0016)
    ux,uy=gx/norm,gy/norm
    rock=1+.23*np.tanh(field(1860,2470))+.18*np.tanh(field(525,730))+.11*np.tanh(field(150,146))
    rough=np.zeros_like(base)
    for length,amp in [(1850,130),(890,91),(420,46),(190,22),(88,9)]:
        n=field(length,length)
        along=length*.48
        v=map_coordinates(n,[y+uy*along/ns,x+ux*along/dx],order=1,mode='reflect')
        wv=map_coordinates(n,[y-uy*along/ns,x-ux*along/dx],order=1,mode='reflect')
        f=.5*n+.25*(v+wv)
        rough+=amp*(.67-abs(f)+.45*f)
    # Lift only above the drained floor. Retain every inherited fixed
    # downstream path. Clip the local increment well below the summit.
    upper=np.maximum(base,np.minimum(peak-2.,base+weight*410))
    lower=base
    raw=np.minimum(upper,base+weight*np.maximum(0,112+rough))
    strength=np.clip(.79*rock,.53,1.02)
    def clamp(a):
        limit(a.ravel(),domain.ravel(),W,dx,ns,lower.ravel(),upper.ravel(),strength.ravel())
    clamp(raw)
    body=raw.copy()
    formed=perf_counter()
    for step in range(9):
        body+=weight*(13*rock+.056*(raw-body))
        area=erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),weight.ravel(),.135,.003)
        clamp(body)
    # Bend only the added branches, leaving inherited rock faces intact.
    inc=body-base
    dy=field(780,1080)*103+field(280,330)*27
    de=field(1020,760)*107+field(350,340)*31
    warped=map_coordinates(inc,[y+dy/ns,x+de/dx],order=1,mode='nearest')
    inc=gaussian_filter(.22*inc+.78*warped,.83)
    body=base+inc
    clamp(body)
    # Re-route after bending. Only the added relief can be removed, so
    # erosion tapers off as a tributary approaches the inherited channel.
    for step in range(4):
        body+=weight*rock*3.5
        clamp(body)
        erode(body.ravel(),domain.ravel(),seed,W,dx,ns,rock.ravel(),np.sqrt(weight).ravel(),.094,.014)
        clamp(body)
    body=base+gaussian_filter(body-base,.62)
    clamp(body)
    # Retain relief where C-020 was already rough. Avoid a high plateau
    # near the crest by tapering the maximum increment toward the peak.
    body=base+np.minimum(.86*(body-base),.62*(peak-base))
    order=np.flatnonzero(domain)
    order=order[np.argsort(base.ravel()[order])]
    cuts=[]
    for phase in range(3):
        cuts.append(outlets(body.ravel(),base.ravel(),order,W))
        if phase<2:clamp(body)
    stats=dict(outlet_steps=cuts,changed_parent=int(np.sum(body!=base)),weight_mean=float(weight[domain].mean()),
        inherited_paths=int(oldpaths.sum()),max_addition=float((body-base).max()))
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
    sheet(g,panels+[('03    C-021 after routing',mapped)],dx,ns,'CONTOURS')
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









