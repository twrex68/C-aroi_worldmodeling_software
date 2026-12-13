"""Regrade large valley flanks while retaining channel controls and divides."""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from numba import njit
from .valley_refinement import _graph, ramp


@njit
def _profiles(z, to, order, flux, w, dy, dx, area, reach, strength):
    """Integrate side channels uphill from their own main-stem confluence."""
    dist = np.full(z.size, np.inf)
    bed = z.copy()
    for i in order:
        if flux[i]>=area:
            dist[i]=0.
            continue
        j=to[i]
        if j==i or dist[j]>=2.5*reach:
            continue
        step=np.hypot((j//w-i//w)*dy,(j%w-i%w)*dx)
        dist[i]=dist[j]+step
        # Larger tributaries grade more gently. A finite adjustment length
        # prevents the confluence from dictating the entire upstream bed.
        area_fraction=flux[i]/(reach*reach)
        grade=(.10+.59/(1+(area_fraction/.13)**.62))*(1.+.33*strength[i])
        target=bed[j]+grade*step
        share=np.exp(-step/(reach*.81))
        bed[i]=min(z[i],target*share+(1.-share)*z[i])
    return bed,dist

@njit
def _envelope(z, floor, grade, dy, dx, maximum):
    """Fast sweeping solution of |grad h| = grade with Dirichlet beds."""
    h,w = z.shape
    a = np.full((h,w),1.e12)
    for r in range(h):
        for c in range(w):
            if floor[r,c]: a[r,c]=z[r,c]
    for _ in range(3):
        for dr,dc in ((1,1),(-1,1),(-1,-1),(1,-1)):
            for i in range(1,h-1):
                r=i if dr==1 else h-1-i
                for j in range(1,w-1):
                    c=j if dc==1 else w-1-j
                    if floor[r,c] or not maximum[r,c]:continue
                    x=min(a[r,c-1],a[r,c+1])
                    y=min(a[r-1,c],a[r+1,c])
                    low=min(x,y)
                    if low>1.e10: continue
                    s=grade[r,c]
                    value=min(x+s*dx,y+s*dy)
                    if value>max(x,y):
                        denom=dx**2+dy**2
                        value=(x*dy**2+y*dx**2+dx*dy*np.sqrt(max(0.,s*s*denom-(x-y)**2)))/denom
                    a[r,c]=min(a[r,c],value)
    return a


def sidewalls(height, receiver, editable, spacing, *, area=12.e6, reach=1350.,
              resistance=None):
    """Return proposal and diagnostics in metres. Reroute before adoption.

    area is the upstream area in square metres of a main channel. reach is
    the characteristic wall extent in metres. Positive resistance slows
    incision. If unknown, use multi-scale shoulder relief.
    Supply complete finite terrain and a halo. Self-receivers are outlets.
    """
    z = np.asarray(height,float)
    mask = np.asarray(editable,bool).copy()
    links = np.asarray(receiver)
    step = np.asarray(spacing,float)
    if (z.ndim!=2 or min(z.shape)<3 or links.shape!=z.shape or mask.shape!=z.shape
            or not np.isfinite(z).all() or links.dtype.kind not in 'iu'
            or links.min()<0 or links.max()>=z.size or step.shape!=(2,)
            or not np.isfinite(step).all() or np.any(step<=0)
            or not np.isfinite([area,reach]).all() or area<=0 or reach<8*step.max()):
        raise ValueError('invalid metric grid, graph or scale')
    dy,dx = step
    w = z.shape[1]
    to = links.ravel().astype(np.int64,copy=False)
    ids = np.flatnonzero(to!=np.arange(z.size))
    j = to[ids]
    if (np.any(abs(ids//w-j//w)>1) or np.any(abs(ids%w-j%w)>1)
            or np.any(z.ravel()[j]>=z.ravel()[ids])):
        raise ValueError('edges must descend to neighbours')
    mask.ravel()[to==np.arange(z.size)] = False
    mask[[0,-1],:] = False
    mask[:,[0,-1]] = False
    if resistance is not None:
        resistance = np.asarray(resistance,float)
        if resistance.shape!=z.shape or not np.isfinite(resistance).all():
            raise ValueError('invalid material field')
    flux = np.full(z.size,dy*dx)
    ordered = ids[np.argsort(-z.ravel()[ids])]
    _graph(ordered,to,flux)
    main = flux.reshape(z.shape)>=area
    if not main.any() or not mask.any():
        return z.copy(),dict(changed=0,anchors=int(main.sum()))
    def blur(a,s):
        return gaussian_filter(a,s/step,mode='reflect')
    if resistance is None:
        # The same material realization spans the full grid. Its only
        # role is in the local slope field, never as vertical noise.
        random=np.random.default_rng(0)
        def rock(s):
            return blur(random.standard_normal(z.shape),s)*np.sqrt(4*np.pi*s*s/(dx*dy))
        material=.87*rock(.31*reach)+.48*rock(.105*reach)
    else:
        material=resistance
    if resistance is None:
        # No random terrain. Estimate relative resistance from broad
        # interfluves, with a second scale for projecting spur roots.
        resistance=(blur(z,.16*reach)-blur(z,.46*reach))/(.075*reach)
    strength=np.tanh(resistance)
    bed,along=_profiles(z.ravel(),to,ordered[::-1],flux,w,dy,dx,area,reach,strength.ravel())
    along=along.reshape(z.shape)
    delta=z-bed.reshape(z.shape)
    distance=distance_transform_edt(~main,sampling=step)
    collar=ramp((distance_transform_edt(mask,sampling=step)-1.6*max(step))/(5*max(step)))
    flow=flux.reshape(z.shape)/reach**2
    # Taper graded hollows towards channel heads. Diffuse their incision
    # into their flanks at scales that increase with contributing area.
    support=ramp((2.35*reach-along)/reach)
    cut=np.zeros_like(z)
    for size,sigma in ((.025,.068),(.22,.15),(1.,.26)):
        density=ramp(flow/size)*support*(~main)
        depth=.19*reach*np.tanh(delta/(.19*reach))
        spread=blur(density,sigma*reach)
        load=blur(density*depth,sigma*reach)
        cut=np.maximum(cut,load/(spread+.24*step.mean()/(sigma*reach)))
    # The local propagation speed lets side drainage cross a constant
    # radius rim. Both banks share the floor but not a width or slope.
    grade=.58+.34*np.tanh(material+.32*strength-1.55*cut/(.1*reach))
    envelope=_envelope(z,main,grade,dy,dx,distance<2.5*reach)
    zone=blur(ramp(1.-distance/(2.05*reach)),.16*reach)
    toe=np.tanh(distance/(.105*reach))
    broad=blur(z,.26*reach)
    near=blur(z,.052*reach)
    relief=np.hypot(*np.gradient(near,dy,dx))
    weight=collar*toe*ramp(zone*1.65)*ramp((blur(relief,.22*reach)-.14)/.29)
    weight[main|~mask]=0.
    # Subtract the trend of a homogeneous valley with the same trunk.
    # It is the bank-specific departure that carries material and branch
    # information. A common upward ramp otherwise builds a false shelf.
    reference=_envelope(z,main,np.full(z.shape,.58),dy,dx,distance<2.5*reach)
    departure=envelope-reference
    departure-=blur(departure,.51*reach)
    anomaly=blur(.115*reach*np.tanh(departure/(.115*reach)),.077*reach)
    # Limit changes to local relief. Extend tributary hollows below
    # their own divides, with spurs higher than the two adjacent hollows.
    branches=blur(cut,.29*reach)-cut
    branch=.065*reach*np.tanh(branches/(.065*reach))
    # Blend the rising surface with the preserved surrounding divides
    # gradually. The upper bound is local to avoid new artificial ridges.
    lip=np.maximum(0.,near-broad)
    # Steep banks can support more local relief than saddles and floors.
    grade_weight=ramp((blur(relief,.085*reach)-.08)/.36)
    change=grade_weight*(.90*anomaly+1.20*branch-.27*lip)+.22*(near-z)
    change=blur(change,.048*reach)+.16*(blur(z,.033*reach)-z)
    result=z+weight*change
    result[weight==0]=z[weight==0]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
                       max_change_m=float(abs(result-z).max()),
                       main_error_m=float(abs(result[main]-z[main]).max()))