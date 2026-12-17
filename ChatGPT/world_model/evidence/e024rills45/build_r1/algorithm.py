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
            rake |= streak(np.minimum(a,b)-h > .12)
    return flow, rake


def refine(z, wet, receivers, region, editable, pitch, seed):
    """Shift short straight floors across the local fall line. Keep exits fixed."""
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    inside = np.ones_like(wet)
    links, area, order = forest(z,inside,seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    h = z[region]
    clearance = distance_transform_edt(editable[region])*pitch
    nodes = (area[local]*pitch**2 >= 160000.) & ~seeds[region]
    flow, rake = runs(h, np.where(nodes,links[local]-local,0), z.shape[1], pitch)
    active = (flow|rake) & editable[region]
    if not active.any():
        return z.copy(), 0, 0
    fade = np.minimum(1.,clearance/180.)
    distance = distance_transform_edt(~active)*pitch
    support = np.exp(-.5*(distance/160.)**2)*fade
    rng = np.random.default_rng(seed)

    def field(radius):
        a = gaussian_filter(rng.normal(size=h.shape), radius/pitch)
        return a/max(a.std(),1.e-9)

    # Carry short feeder walls with the bed, with independent scales for
    # the long displacement and the local deflection within the hollow.
    drift = np.array([field(305.)*85.+field(130.)*42. for _ in range(2)])
    drift *= np.minimum(1.,.45*clearance/np.maximum(1.,np.linalg.norm(drift,axis=0)))
    grid = np.indices(h.shape,dtype=float)
    pos = grid.copy()
    for _ in range(5):
        pos -= np.array([map_coordinates(v*support,pos,order=1,mode='nearest')
                         for v in drift])/(5*pitch)
    banks = map_coordinates(h,pos,order=1,mode='nearest')
    ids = local[nodes]
    if ids.size:
        index = np.full(z.size,-1,dtype=int)
        index[ids] = np.arange(len(ids))
        dest = index[links[ids]]
        dest = np.where(dest<0,index[ids],dest)
        points = np.argwhere(nodes)*float(pitch)
        shift = drift[:,nodes].T
        curve = fair(points,dest,area[ids],clearance[nodes],pitch,shift)
        bend = np.minimum(1.,support[nodes]*1.6)
        curve = points + (curve-points)*bend[:,None]
        bed = trough(h.shape,curve,dest,h[nodes]-.085*pitch,pitch)
        # Retire the old incision before setting the shifted floor.
        fill = np.clip(gaussian_filter(banks,90./pitch)-banks,0.,4.)
        banks += support*fill
        banks += support*np.minimum(0.,bed-banks)
    proposal = z.copy()
    proposal[region] += np.clip(banks-h,-19.,16.)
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
