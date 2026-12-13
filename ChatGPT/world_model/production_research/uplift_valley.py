"""Drainage-aware mountain uplift. Arrays use metres, spacing is (row, column)."""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from numba import njit
from .upper_valley import _water
from .valley_refinement import ramp, _graph


def prepare_uplift(mass, bed, inherited, domain, grade, spacing, reach=1350.):
    """Prepare slope budgets BEFORE clipping the proposed uplift to the old bed.

    Returns influence, modified limiting grade, and tributary convergence.
    Inherited lines provide upper bounds. The caller enforces actual height
    controls and carries these fields through each uplift and incision step.
    """
    mass,bed,grade=[np.asarray(q,float) for q in (mass,bed,grade)]
    inherited,domain=[np.asarray(q,bool) for q in (inherited,domain)]
    step=np.asarray(spacing,float)
    if (mass.ndim!=2 or min(mass.shape)<3 or step.shape!=(2,) or
        not np.isfinite(step).all() or step.min()<=0 or
        not np.isfinite(reach) or reach<8*step.max() or
        any(a.shape!=mass.shape for a in (bed,grade,inherited,domain)) or
        any(not np.isfinite(a).all() for a in (mass,bed,grade)) or grade.min()<=0):
        raise ValueError('invalid uplift grid')
    source=inherited & domain
    if not source.any():
        return np.zeros_like(mass),grade.copy(),np.zeros_like(mass)
    def blur(a,scale):
        return gaussian_filter(a,scale*reach/step,mode='reflect')
    # A wider support for depth than for runoff prevents each individual
    # inherited vertex becoming the focus of a separate fan of gullies.
    change=np.maximum(0.,mass-bed)
    coverage=blur(source.astype(float),.55)
    depth=blur(source*change,.55)/(coverage+.0004)
    distance=distance_transform_edt(~source,sampling=step)
    weight=ramp((depth/reach-.055)/.24)*ramp(1.85-distance/reach)
    weight*=ramp(distance_transform_edt(domain,sampling=step)/(.46*reach))
    # Let the valley attract the pre-existing catchments before the
    # narrow prescribed bed has replaced their longitudinal grades.
    depression=blur(depth*ramp(1.-distance/(1.42*reach)),.28)
    guide=blur(mass,.085)-.84*depression
    active=domain.copy()
    active[[0,-1],:]=False
    active[:,[0,-1]]=False
    ids=np.flatnonzero(active)
    flow=_water(guide,ids[np.argsort(-guide.ravel()[ids])],*step)
    power=np.log1p(flow/(.065*reach**2))
    power[source]=0.
    load=blur(power,.068)+.7*blur(power,.17)
    convergence=np.tanh(2.4*(load-blur(load,.42)))
    # Hollow grades fall upstream while intervening spurs can stand
    # taller. Bound both changes relative to the local rock resistance.
    ratio=1.10-.54*convergence
    adjusted=grade+weight*(np.clip(grade*ratio,.28,1.08)-grade)
    return weight,adjusted,convergence


@njit
def limit_uplift(z,domain,lower,upper,grade,weight,dy,dx):
    """Fast sweeping with a continuous-direction upwind gradient bound.

    Preserve the original eight-edge update away from the inherited join.
    Apply the height bounds on every sweep, including exact fixed points.
    """
    h,w=z.shape
    diag=np.hypot(dx,dy)
    for _ in range(3):
        for sign in (1,-1):
            for k in range(w+1,z.size-w-1):
                i=k if sign==1 else z.size-1-k
                r,c=divmod(i,w)
                if c==0 or c==w-1 or not domain[r,c]:
                    continue
                slope=grade[r,c]
                v=min(z[r,c],z[r-sign,c]+slope*dy,z[r,c-sign]+slope*dx,
                      z[r-sign,c-sign]+slope*diag,z[r-sign,c+sign]+slope*diag)
                if weight[r,c]>0.:
                    a=min(z[r,c-1],z[r,c+1])
                    b=min(z[r-1,c],z[r+1,c])
                    # Solve ((u-a)/dx)^2 + ((u-b)/dy)^2 = slope^2
                    # only if both neighbours are upwind.
                    u=min(a+dx*slope,b+dy*slope)
                    if u>max(a,b):
                        d=dy*dy+dx*dx
                        u=(a*dy*dy+b*dx*dx+dx*dy*np.sqrt(max(0.,slope*slope*d-(a-b)**2)))/d
                    v-=weight[r,c]*max(0.,v-u)
                z[r,c]=max(lower[r,c],min(upper[r,c],v))


def transfer(height,receiver,editable,spacing,reference,delta,influence,
             area=12.e6,floor_width=180.,reach=1350.):
    """Apply paired pre-routing height differences to an established mountain."""
    z=np.asarray(height,float)
    dy,dx=spacing
    to=receiver.ravel()
    ids=np.flatnonzero(to!=np.arange(z.size))
    if np.any(z.ravel()[to[ids]]>=z.ravel()[ids]):
        raise ValueError('non-descending graph')
    flux=np.full(z.size,float(dy*dx))
    _graph(ids[np.argsort(-z.ravel()[ids])],to,flux)
    main=flux.reshape(z.shape)>=area
    if not main.any():
        return z.copy(),dict(changed=0),main
    distance=distance_transform_edt(~main,sampling=spacing)
    floor=distance<=floor_width
    blend=ramp((distance-floor_width)/(.32*reach))
    blend*=ramp((distance_transform_edt(editable,sampling=spacing)-2*max(spacing))/(.33*reach))
    # The historical and current beds can diverge. Do not reintroduce
    # abandoned channels. Limit the differential, not the reference detail.
    support=ramp(2.15-distance/reach)*influence
    bound=.13*reach
    shift=bound*np.tanh(delta/bound)
    result=z+blend*(reference-z+support*shift)
    result[floor|~editable]=z[floor|~editable]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
        protected_floor=int(floor.sum()),max_change_m=float(abs(result-z).max())),floor
