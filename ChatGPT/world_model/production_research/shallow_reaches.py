"""Redistribute long, aligned drainage paths together with their valley sides."""
import numpy as np
from scipy.ndimage import maximum_filter, gaussian_filter, map_coordinates, distance_transform_edt
from .channel_network import forest, connected_surface, distribute_fall
from .tributary_curves import fair, reconnect, trough


def mobility(points, dest, area, heights, pitch):
    """Measure lateral spread about chords at two physical lengths.

    Trace through junctions on the dominant incoming branch. A one-cell
    dogleg should not split a kilometre-scale straight reach in two.
    """
    ids = np.arange(len(dest))
    upstream = ids.copy()
    live = ids != dest
    ranked = np.argsort(area, kind='stable')
    for i in ranked[live[ranked]]:
        upstream[dest[i]] = i
    weight = np.zeros(len(ids))
    for length, width, strength in ((1100., 94., .55), (3600., 235., 1.)):
        half = max(2, round(.5*length/pitch))
        a = b = ids
        left, right = [], []
        for _ in range(half):
            a, b = upstream[a], dest[b]
            left.append(a)
            right.append(b)
        chord = points[b]-points[a]
        span = np.maximum(1., np.linalg.norm(chord, axis=1))
        normal = np.column_stack((-chord[:,1], chord[:,0]))/span[:,None]
        side = np.zeros_like(span)
        for j in left + [ids] + right:
            delta = points[j] - points[a]
            side = np.maximum(side, np.abs((delta*normal).sum(axis=1)))
        grade = np.maximum(0., heights[a]-heights[b])/span
        shallow = 1./(1.+(grade/.004)**2)
        reach = np.clip((span/length-.37)/.46, 0., 1.)
        straight = np.exp(-(side/width)**2)
        weight = np.maximum(weight, strength*reach*straight*(.74+.26*shallow))
    return weight


def refine(z, wet, receivers, region, editable, pitch, seed):
    """Advect the banks and the bed with the same bounded velocity field.

    z contains stage on wet cells. The caller supplies an editable mask
    buffered from watershed divides and prescribed controls.
    """
    inside = np.ones_like(wet)
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    links, area, order = forest(z, inside, seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    nodes = (area[local]*pitch**2 >= 350000.) & ~seeds[region]
    ids = local[nodes]
    if not len(ids):
        return z.copy(), 0, 0
    index = np.full(z.size, -1, dtype=int)
    index[ids] = np.arange(len(ids))
    dest = index[links[ids]]
    dest = np.where(dest < 0, index[ids], dest)
    h = z[region]
    points = np.argwhere(nodes)*float(pitch)
    strength = mobility(points, dest, area[ids], h[nodes], pitch)
    clearance = distance_transform_edt(editable[region])*pitch
    rng = np.random.default_rng(seed)

    def field(scale):
        a = gaussian_filter(rng.standard_normal(h.shape), scale/pitch)
        return a / max(1.e-8, a.std())

    def spread(radius, mask):
        # Extend the movement into both shoulders. Keep the large reach
        # component independent of short feeder spacing.
        base = np.zeros_like(h)
        base[nodes] = mask
        sigma = radius/pitch
        # An aligned trunk must carry its side branches with it.
        peak = maximum_filter(base, 2*round(sigma)+1)
        return gaussian_filter(peak, sigma*.82)

    long = spread(740., np.clip((strength-.55)/.30, 0., 1.))
    short = spread(320., np.clip((strength-.16)/.35, 0., 1.))
    fade = np.minimum(1., clearance/640.)
    velocity = np.array([fade*(long*field(830.)*450. + short*field(305.)*112.)
                         for _ in range(2)])
    speed = np.maximum(1., np.linalg.norm(velocity,axis=0))
    velocity *= np.minimum(1., np.minimum(690., .53*clearance)/speed)
    # Integrate both ways to avoid a gap or fold on the outer bank.
    def move(coords, sign):
        pos = coords.copy()
        for _ in range(8):
            pos += sign/(8*pitch)*np.array([map_coordinates(v,pos,order=1,mode='nearest')
                                            for v in velocity])
        return pos

    moved = move(points.T/pitch, 1.).T*pitch
    inverse = move(np.indices(h.shape,dtype=float), -1.)
    banks = map_coordinates(h, inverse, order=1, mode='nearest')
    # Fair only the affected network. Recover a continuous floor where
    # interpolation over a narrow trough would dam a shallow channel.
    activation = np.minimum(1., (short+long)*1.6)
    # Broad valley transport cannot by itself curve short tangents.
    # Give the bed room to wander inside its moved shoulders, with
    # more travel on aligned stretches and no independent junctions.
    wander = np.column_stack([(45.*field(165.)+25.*field(105.))[nodes]
                              for _ in range(2)])
    amplitude = np.minimum(1., strength*2.8)
    wander *= amplitude[:,None]
    curve = fair(moved, dest, area[ids], clearance[nodes], pitch, wander)
    curve = moved + activation[nodes,None]*(curve-moved)
    guide = trough(h.shape, curve, dest, h[nodes]-.09*pitch, pitch)
    proposal = z.copy()
    cover = activation*np.minimum(1., clearance/180.)
    proposal[region] = banks + cover*np.minimum(0., guide-banks)
    proposal[~editable] = z[~editable]
    step = np.full_like(z, 1.e-10)
    routed = connected_surface(proposal, inside, seeds, step)
    blocked = ~editable & (routed > z)
    if blocked.any():
        reconnect(proposal,routed,z,receivers,order,blocked,seeds,editable,step)
        routed = connected_surface(proposal,inside,seeds,step)
    if not np.array_equal(routed[~editable], z[~editable]):
        raise ValueError("Unresolved fixed inlet")
    rec, _, order = forest(routed,inside,seeds)
    result = distribute_fall(routed,inside,seeds,editable,rec,order,.001)
    return result, int((strength>.3).sum()), int(blocked.sum())
