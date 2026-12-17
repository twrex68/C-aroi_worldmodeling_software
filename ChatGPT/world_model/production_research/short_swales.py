"""Reshape locally straight drainage and narrow aligned grooves on a DEM."""
import numpy as np
from scipy.ndimage import (gaussian_filter, maximum_filter, minimum_filter,
                           map_coordinates, distance_transform_edt)
from .channel_network import connected_surface, forest, distribute_fall
from .tributary_curves import reconnect, fair, trough


def runs(h, delta, width, pitch):
    """Find repeated flow directions and uninterrupted concave cross-sections."""
    flow = np.zeros_like(h, bool)
    rake = np.zeros_like(h, bool)
    for dy, dx in ((0,1),(1,0),(1,1),(1,-1)):
        size = max(3, int(round(320./(pitch*np.hypot(dy,dx)))) | 1)
        if dy and dx:
            footprint = np.eye(size, dtype=bool)[::dx]
        else:
            footprint = np.ones((size if dy else 1, size if dx else 1), bool)

        def streak(mask):
            core = minimum_filter(mask, footprint=footprint, mode='constant')
            return maximum_filter(core, footprint=footprint, mode='constant')

        flow |= streak(abs(delta) == abs(dy*width+dx))
        # Include straight incisions that do not carry a mapped river.
        # A long planar hillside by itself is not evidence of a groove.
        for step in (1,2):
            offset = (dx*step,-dy*step)
            a = np.roll(h, offset, (0,1))
            b = np.roll(h, tuple(-v for v in offset), (0,1))
            low = np.minimum(a,b)-h > .12
            low[:step] = low[-step:] = False
            low[:,:step] = low[:,-step:] = False
            rake |= streak(low)
    return flow, rake


def arcs(nodes, links, local, pitch, rng):
    """Bend a straight reach across its local tangent, tapering at both ends."""
    ids = local[nodes]
    paths = dict(zip(ids.tolist(), links[ids].tolist()))
    vectors = np.zeros((2,)+local.shape)
    width = local[1,0]-local[0,0]
    seen = set()
    for i,j in paths.items():
        if i in seen:
            continue
        delta = j-i
        first = i
        while paths.get(first-delta)==first:
            first -= delta
        line = []
        while paths.get(first)==first+delta:
            seen.add(first)
            line.append(first)
            first += delta
        dy,dx = divmod(delta+width+1,width)
        direction = np.array([dy-1,dx-1],float)
        length = len(line)*np.linalg.norm(direction)*pitch
        if length < 360.:
            continue
        normal = np.array([-direction[1],direction[0]])/np.linalg.norm(direction)
        # A single signed bow on short tangents. Long ones change bank
        # at irregular intervals instead of getting a periodic ripple.
        count = max(1, round(length/rng.uniform(710.,1050.)))
        intervals = rng.uniform(.8,1.2,count)
        knots = np.r_[0,np.cumsum(intervals)/intervals.sum()]
        phase = np.interp((np.arange(len(line))+.5)/len(line),knots,np.arange(count+1))
        offset = rng.choice([-1.,1.])*min(117.,length/count*.155)*np.sin(np.pi*phase)
        r,c = np.divmod(np.array(line)-local[0,0],width)
        vectors[:,r,c] = normal[:,None]*offset
    return vectors


def ledges(h, pitch):
    """Locate parallel bank steps even on a slope with no local minimum."""
    score = np.zeros_like(h)
    # A line must have consistent cross-slope curvature for at least
    # 420 m. Compare both signs, as a terrace has a lip and a toe.
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        n = max(3, round(420./(pitch*np.hypot(dy,dx))) | 1)
        kernel = (np.eye(n,dtype=bool)[::dx] if dy*dx else
                  np.ones((n if dy else 1,n if dx else 1),bool))
        cross = np.roll(h,(dx,-dy),(0,1))+np.roll(h,(-dx,dy),(0,1))-2*h
        cross[[0,-1],:] = 0.
        cross[:,[0,-1]] = 0.
        for sign in (-1.,1.):
            strong = minimum_filter(sign*cross,footprint=kernel,mode='constant')
            score = np.maximum(score,maximum_filter(strong,footprint=kernel,mode='constant'))
    return score


def refine(z, wet, receivers, region, editable, pitch, seed):
    """Shift short straight floors across the local fall line. Keep exits fixed."""
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    inside = np.ones_like(wet)
    links, area, order = forest(z,inside,seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    h = z[region]
    clearance = distance_transform_edt(editable[region])*pitch
    nodes = (area[local]*pitch**2 >= 160000.) & ~seeds[region]
    _, rake = runs(h, np.where(nodes,links[local]-local,0), z.shape[1], pitch)
    rng = np.random.default_rng(seed)
    guide = nodes & (area[local]*pitch**2 >= 600000.)
    arcs_xy = arcs(guide,links,local,pitch,rng)
    straight = np.any(arcs_xy!=0,axis=0)
    size = max(3,round(600./pitch)|1)
    relief = maximum_filter(h,size)-minimum_filter(h,size)
    step_edge = (ledges(h,pitch)>.16) & (relief<28.) & editable[region]
    rake &= relief < 22.
    active = (straight|rake) & editable[region]
    if not (active|step_edge).any():
        return z.copy(), 0, 0
    fade = np.minimum(1.,clearance/180.)
    distance = distance_transform_edt(~active)*pitch
    support = np.exp(-.5*(distance/120.)**2)*fade if active.any() else np.zeros_like(h)
    rng = np.random.default_rng(seed)

    def field(radius):
        a = gaussian_filter(rng.normal(size=h.shape), radius/pitch)
        return a/max(a.std(),1.e-9)

    # Carry short feeder walls with the bed, with independent scales for
    # the long displacement and the local deflection within the hollow.
    drift = np.array([field(275.)*67.+field(135.)*28. for _ in range(2)])
    if straight.any():
        dist, close = distance_transform_edt(~straight,return_indices=True)
        blend = np.exp(-.5*(dist*pitch/115.)**2)
        carry = arcs_xy[:,close[0],close[1]]
        for axis in range(2):
            drift[axis] = (1-blend)*drift[axis]+blend*gaussian_filter(carry[axis],48./pitch)
    drift *= np.minimum(1.,.45*clearance/np.maximum(1.,np.linalg.norm(drift,axis=0)))
    grid = np.indices(h.shape,dtype=float)
    pos = grid.copy()
    for _ in range(5):
        pos -= np.array([map_coordinates(v*support,pos,order=1,mode='nearest')
                         for v in drift])/(5*pitch)
    source = h
    if step_edge.any():
        # Interpolate only the narrow ledge. Keep the broad tilt and
        # break the continuity of repeated parallel risers.
        gap = distance_transform_edt(~step_edge)*pitch
        amount = np.exp(-.5*(gap/105.)**2)*fade
        shoulder = gaussian_filter(h,115./pitch)
        texture = field(165.)*.52+field(70.)*.17
        replacement = np.clip(shoulder-h,-4.,4.)+texture
        source = h+amount*replacement
    banks = map_coordinates(source,pos,order=1,mode='nearest')
    ids = local[nodes]
    if ids.size:
        index = np.full(z.size,-1,dtype=int)
        index[ids] = np.arange(len(ids))
        dest = index[links[ids]]
        dest = np.where(dest<0,index[ids],dest)
        points = np.argwhere(nodes)*float(pitch)
        shift = drift[:,nodes].T.copy()
        curve = fair(points,dest,area[ids],clearance[nodes],pitch,shift)
        bend = np.minimum(1.,support[nodes]*1.6)
        curve = points + (curve-points)*bend[:,None]
        bed = trough(h.shape,curve,dest,h[nodes]-.085*pitch,pitch)
        # Retire the old incision before setting the shifted floor.
        fill = np.clip(gaussian_filter(banks,90./pitch)-banks,0.,4.)
        banks += support*fill
        # The floor moved farther than its old groove. Fade from the
        # displaced geometry so that the new bed also reaches the turn.
        cy,cx = np.rint(curve.T/pitch).astype(int)
        weight = np.zeros_like(h)
        np.maximum.at(weight,(cy,cx),bend)
        floor_weight = maximum_filter(weight,size=max(3,round(125./pitch)|1))
        cover = np.maximum(support,gaussian_filter(floor_weight,38./pitch)*fade)
        banks += cover*np.minimum(0.,bed-banks)
    proposal = z.copy()
    proposal[region] += np.clip(banks-h,-15.,12.)
    proposal[~editable] = z[~editable]
    step = np.full_like(z,1.e-10)
    routed = connected_surface(proposal,inside,seeds,step)
    blocked = ~editable & (routed>z)
    if blocked.any():
        reconnect(proposal,routed,z,receivers,order,blocked,seeds,editable,step)
        routed = connected_surface(proposal,inside,seeds,step)
    if not np.array_equal(routed[~editable],z[~editable]):
        raise ValueError('Fixed inlet could not drain')
    rec, _, order = forest(routed,inside,seeds)
    result = distribute_fall(routed,inside,seeds,editable,rec,order,.001)
    return result, int(active.sum()), int(blocked.sum())
