"""Move short straight beds with their cross-sections, retaining longitudinal fall."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from .channel_network import connected_surface, forest, distribute_fall, breach
from .tributary_curves import reconnect
from .short_swales import ledges


def tangents(h, links, area, local, mobile, pitch, rng):
    """Use the lower bank and approaching turns to choose a bend direction."""
    width = local[1,0]-local[0,0]
    ids = local[(area[local]*pitch**2 >= 240000.) & mobile]
    paths = dict(zip(ids.tolist(), links[ids].tolist()))
    used = set()
    upstream = {}
    for i,j in paths.items():
        if j not in upstream or area[i] > area[upstream[j]]:
            upstream[j] = i
    shift = np.zeros((2,)+local.shape)
    for i,j in paths.items():
        if i in used or i==j:
            continue
        delta = j-i
        first = i
        while paths.get(first-delta)==first:
            first -= delta
        line = []
        last = first
        while paths.get(last)==last+delta:
            used.add(last)
            line.append(last)
            last += delta
        dy,dx = divmod(delta+width+1,width)
        tangent = np.array([dy-1,dx-1],float)
        length = len(line)*pitch*np.linalg.norm(tangent)
        if length < max(335.,5*pitch):
            continue
        normal = np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
        p = np.array(np.divmod(np.asarray(line)-local[0,0],width))
        def side(sign):
            return map_coordinates(h,p+sign*normal[:,None]*(80./pitch),order=1,mode='nearest')
        # The approach points into the bend and the exit points away.
        def point(idx):
            return np.array(divmod(idx,width))
        entry = point(first)-point(upstream.get(first,first))
        exit_step = point(paths.get(last,last))-point(last)
        tilt = np.median(side(-1)-side(1))
        preference = np.tanh(tilt/5.) + .7*normal@(entry-exit_step)
        sign = np.sign(preference+rng.uniform(-.25,.25))
        count = max(1,round(length/rng.uniform(780.,1170.)))
        intervals = rng.uniform(.8,1.2,count)
        t = np.arange(len(line))/len(line)
        phase = np.interp(t,np.r_[0.,np.cumsum(intervals)/intervals.sum()],np.arange(count+1))
        wave = np.sin(phase*np.pi)
        offset = sign*min(120.,.151*length/count)*wave
        shift[:,p[0],p[1]] = normal[:,None]*offset
    return shift


def tight_turns(links, area, local, seeds, pitch):
    """Flag discontinuities in the direction of the dominant branch."""
    width = local[1,0]-local[0,0]
    ids = local[(area[local]*pitch**2 >= 700000.) & ~seeds[local]]
    upstream = {}
    for i in ids[np.argsort(area[ids],kind='stable')]:
        upstream[links[i]] = i
    a, b = ids.copy(), ids.copy()
    valid = np.ones(len(ids),bool)
    for _ in range(max(2,round(210./pitch))):
        valid &= ~seeds[b]
        a = np.array([upstream.get(i,-1) for i in a],dtype=int)
        b = links[b]
    valid &= a>=0
    def xy(i):
        return np.column_stack(np.divmod(i,width))
    before = xy(ids)-xy(a)
    after = xy(b)-xy(ids)
    dot = (before*after).sum(axis=1)
    scale = np.linalg.norm(before,axis=1)*np.linalg.norm(after,axis=1)
    flag = valid & (dot < .59*scale)
    turns = np.zeros(local.shape,bool)
    turns[np.divmod(ids[flag]-local[0,0],width)] = True
    return turns


def refine(z,wet,receivers,region,editable,pitch,seed,*,inside=None):
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    if inside is None:
        inside = np.ones_like(wet)
    seeds &= inside
    editable = editable & inside & ~seeds
    links,area,order = forest(z,inside,seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    h = z[region]
    mobile = editable[region] & ~seeds[region]
    rng = np.random.default_rng(seed)
    clearance = distance_transform_edt(mobile)*pitch
    shift = tangents(h,links,area,local,mobile,pitch,rng)
    shift *= np.minimum(1.,.52*clearance/np.maximum(1.,np.linalg.norm(shift,axis=0)))
    moved = np.linalg.norm(shift,axis=0)>1.
    # Transport coherent narrow ribs between mapped channels. Do not
    # smooth the entire slope or replace the large-scale topography.
    ridges = (ledges(h,pitch)>.32) & mobile
    if not (moved|ridges).any():
        return z.copy(),0,0
    grid = np.indices(h.shape,dtype=float)
    def field():
        a = gaussian_filter(rng.normal(size=h.shape),155./pitch)
        return a/max(1.e-8,a.std())
    velocity = np.zeros_like(grid)
    if ridges.any():
        distance = distance_transform_edt(~ridges)*pitch
        velocity = np.array([field(),field()])*37.*np.exp(-.5*(distance/115.)**2)
    if moved.any():
        d,nearest = distance_transform_edt(~moved,return_indices=True)
        weight = np.exp(-.5*(d*pitch/156.)**2)
        for k in range(2):
            extended = gaussian_filter(shift[k,nearest[0],nearest[1]],49./pitch)
            velocity[k] = velocity[k]*(1.-weight)+weight*extended
    velocity *= np.minimum(1.,clearance/135.)
    inverse = grid.copy()
    for _ in range(5):
        inverse -= np.array([map_coordinates(v,inverse,order=1,mode='nearest')
                             for v in velocity])/(5*pitch)
    banks = map_coordinates(h,inverse,order=1,mode='nearest')
    if moved.any():
        # Conserve the old height at each station on the relocated floor.
        # Interpolation alone lifts the bottom in narrow valleys, and the
        # subsequent flood then tends to restore the old straight route.
        centres = grid[:,moved]+shift[:,moved]/pitch
        r,c = np.rint(centres).astype(int)
        floor = np.full_like(h,np.inf)
        np.minimum.at(floor,(r,c),h[moved])
        previous = h + np.clip(gaussian_filter(h,95./pitch)-h,0.,7.)
        banks[moved] = np.maximum(banks[moved],previous[moved])
        # Feather steep cuts across both banks, keeping the station low.
        cut = np.maximum(0.,banks-floor)
        shoulder = gaussian_filter(cut,46./pitch)
        banks -= np.maximum(cut,shoulder*1.65)
    proposal = z.copy()
    proposal[region] += np.clip(banks-h,-18.,15.)
    proposal[~editable] = z[~editable]
    step = np.full_like(z,1.e-10)

    def project(proposed):
        routed = connected_surface(proposed,inside,seeds,step)
        held = inside & ~editable & (routed>z)
        if held.any():
            # The reference links must always be traversed in the
            # reference topological order, even after a second flood.
            reconnect(proposed,routed,z,receivers,order,held,seeds,editable,step)
            routed = connected_surface(proposed,inside,seeds,step)
            pending = inside & ~editable & (routed>z)
            if pending.any():
                breach(proposed,z,receivers.ravel(),order,pending,seeds,editable)
                routed = connected_surface(proposed,inside,seeds,step)
        routed[~inside] = z[~inside]
        if not np.array_equal(routed[~editable],z[~editable]):
            raise ValueError('Fixed inlet could not drain')
        rec, _, current_order = forest(routed,inside,seeds)
        result = distribute_fall(routed,inside,seeds,editable,rec,current_order,.001)
        return result, held

    result, blocked = project(proposal)
    # Flow can shortcut an outside bank despite a smooth design curve.
    # Preserve existing bends at tight junctions, then check downstream
    # flow again because a changed path can displace a junction.
    for _ in range(2):
        actual, counts, _ = forest(result,inside,seeds)
        turns = tight_turns(actual,counts,local,seeds.ravel(),pitch)
        if not turns.any():
            break
        distance = distance_transform_edt(~turns)*pitch
        t = np.clip((distance-245.)/240.,0.,1.)
        blend = t*t*(3.-2.*t)
        proposal = result.copy()
        proposal[region] = h + (result[region]-h)*blend
        proposal[~editable] = z[~editable]
        result, held = project(proposal)
        blocked |= held
    return result, int(moved.sum()), int(blocked.sum())
