"""Local relief proposals on a metric raster. No file IO or domain-specific controls.

Receivers are flat indices in the same grid, with self-loops at exits.
Only interior land is editable. Reroute and verify the returned proposal
with the caller's own boundary and base-level rules before using it.
"""
from dataclasses import dataclass
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from numba import njit


@dataclass(frozen=True)
class ValleyScale:
    """Channel initiation area (square metres) and typical reach length (metres)."""
    area: float = 400_000.
    length: float = 900.


def ramp(x):
    a = np.clip(x, 0., 1.)
    return a*a*(3.-2.*a)


@njit
def _graph(order, downstream, flux):
    head = np.arange(downstream.size)
    tied = np.zeros(head.size, np.bool_)
    for i in order:
        j = downstream[i]
        if i == j:
            continue
        flux[j] += flux[i]
        if head[j] == j or flux[i] > flux[head[j]]:
            head[j] = i
            tied[j] = False
        elif flux[i] == flux[head[j]]:
            tied[j] = True
    # Stop at equal forks instead of allowing array order to pick a side.
    for i in order:
        if tied[i]:
            head[i] = i
    return head


@njit
def _walk(ids, link, width, dy, dx, target):
    """Interpolate by along-stream distance, including diagonal steps."""
    points = np.empty((2,len(ids)))
    for k in range(len(ids)):
        i = ids[k]
        left = target[k]
        while True:
            j = link[i]
            y = j//width-i//width
            x = j%width-i%width
            ds = np.hypot(y*dy,x*dx)
            if i == j or ds >= left:
                t = 0. if i == j else left/ds
                points[0,k] = i//width + t*y
                points[1,k] = i%width + t*x
                break
            i = j
            left -= ds
    return points


def round_banks(height, editable, spacing):
    """Ease opposing walls after applying external floor constraints.

    Fixed cells are valid topography. Only destination editability matters.
    Include a noneditable collar around missing data. Recheck drainage after use.
    """
    z = np.asarray(height, dtype=float)
    step = np.asarray(spacing, float)
    protected = ~np.asarray(editable, bool)
    if (z.ndim != 2 or not z.size or protected.shape != z.shape
            or step.shape != (2,) or not np.isfinite(step).all()
            or np.any(step <= 0) or not np.isfinite(z).all()):
        raise ValueError("finite heights, matching mask and positive pitches required")
    protected[[0,-1],:] = True
    protected[:,[0,-1]] = True
    # A slit has opposing walls. A single escarpment or plane is excluded.
    # Round the two lips instead of filling the drainage floor.
    result = z.copy()
    for a,b in ((1,0),(0,1),(1,1),(1,-1)):
        d = np.hypot(a*step[0],b*step[1])
        p = np.roll(z,(a,b),(0,1))
        q = np.roll(z,(-a,-b),(0,1))
        rise = np.minimum(p,q)-z
        gate = ramp((rise/d-.30)/.26)
        gate[[0,-1],:] = 0
        gate[:,[0,-1]] = 0

        for sign in (-1,1):
            offset = (sign*a,sign*b)
            excess = np.maximum(0,z-np.roll(z,offset,(0,1))-.34*d)
            result = np.minimum(result,z-excess*np.roll(gate,offset,(0,1)))
    result[protected] = z[protected]
    # A lowered bank can itself become a slot along a crossing axis.
    # Propagate from changed cells only. Limit support to four more
    # neighbours and merge simultaneous requests independently of order.
    changed = np.flatnonzero(result < z)
    width = z.shape[1]
    flat = result.reshape(-1).copy()
    locked = protected.ravel()
    for _ in range(4):
        if not changed.size:
            break
        updates = []
        for a,b in ((1,0),(0,1),(1,1),(1,-1)):
            stride = a*width+b
            d = np.hypot(a*step[0],b*step[1])
            rise = np.minimum(flat[changed+stride],flat[changed-stride])-flat[changed]
            centres = changed[rise > .56*d]
            if centres.size:
                for edge in (centres-stride,centres+stride):
                    free = ~locked[edge]
                    updates.append((edge[free],flat[centres[free]]+.34*d))
        if not updates:
            break
        changed = np.unique(np.concatenate([i for i,_ in updates]))
        for i,level in updates:
            np.minimum.at(flat,i,level)
    result = flat.reshape(z.shape)
    return result


def refine_valleys(height, receiver, editable, spacing, *, scale=ValleyScale(), resistance=None, ease_banks=True, coherent=False):
    """Return a fresh float64 surface and diagnostics; never mutate inputs.

    spacing is (row, column) in metres. Noneditable cells may convey flow.
    Supply finite terrain with a strictly descending eight-neighbour graph,
    self exits and optional finite relative resistance (higher is harder).
    Invalid/gap cells must be masked, filled and self-receiving by the caller.
    """
    z = np.asarray(height, dtype=np.float64)
    to = np.asarray(receiver)
    mask = np.asarray(editable, bool)
    step = np.asarray(spacing, float)
    if z.ndim != 2 or z.shape != to.shape or z.shape != mask.shape or not z.size:
        raise ValueError("same nonempty raster shape required")
    if (step.shape != (2,) or not np.isfinite(step).all() or np.any(step<=0)
            or not np.isfinite([scale.area,scale.length]).all() or scale.area<=0
            or scale.length < 6*step.max() or not np.isfinite(z).all()):
        raise ValueError("finite data, positive scales and at least six samples per reach required")
    if to.dtype.kind not in "iu" or to.min()<0 or to.max()>=z.size:
        raise ValueError("invalid receiver indices")
    to = to.ravel().astype(np.int64,copy=False)
    width = z.shape[1]
    ids = np.flatnonzero(to!=np.arange(z.size))
    j = to[ids]
    if (np.any(abs(ids//width-j//width)>1) or np.any(abs(ids%width-j%width)>1)
            or np.any(z.ravel()[j]>=z.ravel()[ids])):
        raise ValueError("each edge must descend to an adjacent cell")
    if resistance is not None:
        resistance = np.asarray(resistance,float)
        if resistance.shape!=z.shape or not np.isfinite(resistance).all():
            raise ValueError("invalid bank resistance")
    flux = np.full(z.size,step.prod())
    head = _graph(ids[np.argsort(-z.ravel()[ids])],to,flux)
    protected = ~mask | (to.reshape(z.shape)==np.arange(z.size).reshape(z.shape))
    protected[[0,-1],:] = True
    protected[:,[0,-1]] = True
    ids = np.flatnonzero((flux>=scale.area)&~protected.ravel())
    if not ids.size:
        return z.copy(),dict(stations=0,changed=0)
    span = scale.length*np.clip((flux[ids]/scale.area)**.10,.8,1.65)
    xy = np.array(np.divmod(ids,width),float)
    def arm(t):
        return [_walk(ids,link,width,*step,span*t) for link in (head,to)]
    up,dn = arm(.5)
    a,b = arm(.21)
    delta = (dn-up)*step[:,None]
    length = np.hypot(*delta)
    normal = np.array([-delta[1],delta[0]])/np.maximum(1.,length)
    def cross(pair):
        return ((xy-.5*(pair[0]+pair[1]))*step[:,None]*normal).sum(0)
    outer,inner = cross((up,dn)),cross((a,b))
    # Distinguish sharp local kinks from already broad valley bends.
    kink = ramp((abs(inner)/span-.031)/.060)
    straight = np.exp(-(outer/(.084*span))**2)
    offset = normal*(span*.17)/step[:,None]
    def contrast(grid):
        def sample(where):
            return map_coordinates(grid,where,order=1,mode="nearest")
        return sample(xy-offset)-sample(xy+offset)
    pressure = contrast(z)/(.075*span)
    if resistance is not None:
        pressure += contrast(resistance)
    # Resolve a straight corridor toward the easier bank. Symmetric
    # terrain has no preferred side and receives no invented meander.
    force = straight*(.84*outer+.089*span*np.tanh(pressure))
    bend = (1.-kink)*force-kink*inner
    bend *= ramp((length/span-.36)/.36)
    bend = np.clip(bend,-.13*span,.13*span)
    radius = scale.length*.13
    if coherent:
        # Gentle arcs have an inner departure proportional to the square
        # of distance. A corner departs nearly linearly. Only remove
        # excess angularity, without undoing an established bend.
        close = cross(arm(.11))
        excess = close - (.11/.21)**2*inner
        abrupt = ramp((abs(excess)/span-.010)/.023)
        # Distinguish a quiet corridor from an inflection in an S-bend
        # using both intermediate departures from the long chord.
        side = np.array([((pt-xy)*step[:,None]*normal).sum(0) for pt in (a,b)])
        quiet = np.exp(-((outer**2+.5*(side**2).sum(0))/(.068*span)**2))
        # Existing small bows provide a direction even between similar
        # banks. Displace toward recesses only in low-curvature terrain.
        bow = .65*outer + .85*inner
        drive = .088*span*np.tanh(bow/(.055*span)+.72*pressure)
        bend = quiet*(1.-abrupt)*drive - abrupt*excess
        bend *= ramp((length/span-.42)/.36)
        bend = np.clip(bend,-.10*span,.10*span)
        radius = scale.length*.085
    def blur(arr,sigma):
        return gaussian_filter(arr,sigma/step,mode="nearest")
    def spread(values):
        seeds = np.zeros(z.size)
        seeds[ids] = values
        return blur(seeds.reshape(z.shape),radius)
    weight = np.minimum(3.,(flux[ids]/scale.area)**.33)
    influence = spread(weight)
    feather = ramp(distance_transform_edt(~protected,sampling=step)/(2*radius))
    support = feather*ramp(influence*radius/step.mean()*5)
    def extend(q):
        return support*spread(q*weight)/np.maximum(influence,1.e-12)
    field = [extend(v*bend)/pitch for v,pitch in zip(normal,step)]
    # Transport the sides with the valley floor using a smooth inverse
    # map. A small cell-scale filter removes only residual knife edges.
    row,col = np.ogrid[:z.shape[0],:width]
    u,v = [f/4 for f in field]
    def at(grid,p):
        return map_coordinates(grid,p,order=1,mode="nearest")
    for _ in range(2):
        points = [row-u,col-v]
        u,v = u+at(u,points),v+at(v,points)
    warped = map_coordinates(z,[row-u,col-v],order=3,mode="nearest")
    moved = np.hypot(u*step[0],v*step[1])
    warped[moved<1.e-6] = z[moved<1.e-6]
    warped[protected] = z[protected]
    result = round_banks(warped,~protected,step) if ease_banks else warped
    return result,dict(stations=len(ids),changed=int((result!=z).sum()),
                       offset_p95_m=float(np.percentile(moved.ravel()[ids],95)),
                       max_change_m=float(abs(result-z).max()))
