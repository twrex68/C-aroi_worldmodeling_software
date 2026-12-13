"""Regrade large valley flanks while retaining channel controls and divides."""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from numba import njit
from .valley_refinement import _graph, ramp


@njit
def _runoff(z, order, width, dy, dx):
    """Partition local runoff over all lower neighbours on the evolving wall."""
    water = np.full(z.size,dy*dx)
    weights = np.empty(8)
    offsets = (-width,width,-1,1,-width-1,-width+1,width-1,width+1)
    for i in order:
        total = 0.
        for k in range(8):
            step = dy if k<2 else dx if k<4 else np.hypot(dy,dx)
            slope = max(0.,(z[i]-z[i+offsets[k]])/step)
            weights[k] = slope**5
            total += weights[k]
        if total>0:
            for k in range(8):
                water[i+offsets[k]] += water[i]*weights[k]/total
    return water


def sidewalls(height, receiver, editable, spacing, *, area=12.e6, reach=1350.,
              resistance=None, seed=0):
    """Return proposal and diagnostics in metres. Reroute before adoption.

    area is the upstream area in square metres of a main channel. reach is
    the characteristic wall extent in metres. Positive resistance slows
    incision. If unknown, a stationary material field modulates erosion only.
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
    _graph(ids[np.argsort(-z.ravel()[ids])],to,flux)
    main = flux.reshape(z.shape)>=area
    if not main.any() or not mask.any():
        return z.copy(),dict(changed=0,anchors=int(main.sum()))
    def blur(a,s):
        return gaussian_filter(a,s/step,mode='reflect')
    distance = distance_transform_edt(~main,sampling=step)
    corridor = blur(ramp(1-distance/(reach*1.35)),reach*.14)
    corridor = ramp(corridor*1.85)
    # Keep the principal floor at its original height. The wall influence
    # rolls off towards the divide and through protected ground.
    taper = ramp((distance_transform_edt(mask,sampling=step)-1.6*max(step))/(4*max(step)))
    toe = np.tanh(distance/(.22*reach))
    broad = blur(z,.22*reach)
    slope = np.hypot(*np.gradient(broad,dy,dx))
    relief = np.hypot(*np.gradient(blur(z,.095*reach),dy,dx))
    weight = corridor*taper*toe*ramp((np.maximum(slope,relief)-.08)/.23)
    weight[~mask|main] = 0.
    # A broad transport step rounds the lip. Local relief in convergent
    # hollows is rebuilt below, with no imposed channel cross section.
    # Limit regrading on already dissected spurs and avoid lowering
    # hill crests by the full depth of the adjacent hollow.
    middle = blur(z,.095*reach)
    local = blur(z,.04*reach)
    roll = local-z
    relief_loss = np.clip(broad-middle,-.035*reach,.035*reach)
    # A sharp shoulder has much more local than neighbourhood slope.
    # Let the lip relax into the slope without flattening its entire spur.
    rim = ramp((relief-slope+.025)/.25)
    work = z + weight*(.43*roll+.26*relief_loss+.32*rim*(middle-local))
    if resistance is None:
        rng = np.random.default_rng(seed)
        def material(scale):
            s = scale*reach
            return blur(rng.standard_normal(z.shape),s)*np.sqrt(4*np.pi*s*s/(dy*dx))
        resistance = .8*material(.19)+.5*material(.072)
    # Pull material contrasts and hollow relief from upslope into the
    # flank. Sample along terrain gradients, not the trunk centreline.
    # This supports tapering oblique spurs on either bank independently.
    region = np.flatnonzero(weight>.001)
    if not len(region):
        return z.copy(),dict(changed=0,anchors=int(main.sum()))
    def at(a,xy):
        return map_coordinates(a,xy,order=1,mode='nearest')
    xy = np.array(np.divmod(region,w),float)
    grad = np.gradient(blur(z,.075*reach),dy,dx)
    texture = resistance+.55*np.tanh((local-middle)/(.018*reach))
    carried = np.zeros(len(region))
    keep = np.ones(len(region))
    total = np.zeros(len(region))
    for _ in range(8):
        carried += keep*at(texture,xy)
        total += keep
        g = np.array([at(a,xy) for a in grad])
        mag = np.hypot(*g)
        xy += .062*reach*g/(step[:,None]*np.maximum(mag,.075))
        keep *= .92*ramp(mag/.10)
    strength = np.zeros(z.shape)
    strength.ravel()[region] = carried/total
    strength = blur(strength,.035*reach)
    erodibility = 1.-.86*np.tanh(strength)
    # Relative retreat about the mean flank profile. No displacement
    # on flats or main channel cells. Suppress isolated grade reversals.
    retreat = .095*reach*np.tanh(strength)*np.minimum(.75,.5*(relief+slope))
    # Spread the retreat before truncation by the toe and ridge, so
    # small individual hollows do not become a row of isolated ribs.
    work += weight*blur(retreat,.075*reach)
    region = np.flatnonzero(distance<reach*1.8)
    region = region[(region%w!=0)&(region%w!=w-1)&(region>=w)&(region<z.size-w)]
    for _ in range(5):
        order = region[np.argsort(-work.ravel()[region])]
        water = _runoff(work.ravel(),order,w,dy,dx).reshape(z.shape)
        # Concentrated runoff carries tributary hollows down to the toe.
        flow = np.log1p(water/(.026*reach**2))
        flow[main] = 0.
        power = blur(flow,.045*reach)*erodibility
        grade = np.hypot(*np.gradient(blur(work,.04*reach),dy,dx))
        incision = np.minimum(grade,.95)*np.tanh(power)
        contrast = incision-blur(incision,.22*reach)
        work += weight*(.14*(blur(work,.042*reach)-work)-.025*reach*contrast)
    work[weight==0] = z[weight==0]
    return work,dict(changed=int((work!=z).sum()),anchors=int(main.sum()),
                     max_change_m=float(abs(work-z).max()),
                     main_error_m=float(abs(work[main]-z[main]).max()))
