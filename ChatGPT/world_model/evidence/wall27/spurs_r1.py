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
    # Round broad projecting lips, keeping the small-scale residual
    # of the original relief. Trunk samples are hard anchors.
    wide=blur(z,.29*reach)
    near=blur(z,.063*reach)
    gradient=np.hypot(*np.gradient(near,dy,dx))
    shoulder=np.maximum(near-wide,0.)
    envelope=blur(ramp(1.-distance/(1.6*reach)),.14*reach)
    toe=np.tanh(distance/(.18*reach))
    weight=collar*toe*ramp(envelope*1.75)
    weight[main|~mask]=0.
    rim=blur(shoulder,.045*reach)*ramp(gradient/.35)
    change=-.57*rim-.93*cut+.23*(near-z)
    result=z+weight*change
    result[weight==0]=z[weight==0]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
                       max_change_m=float(abs(result-z).max()),
                       main_error_m=float(abs(result[main]-z[main]).max()))
