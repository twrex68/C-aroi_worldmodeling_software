"""Break up aligned secondary hollows independently of the active river network."""
import numpy as np
from scipy.ndimage import (distance_transform_edt, gaussian_filter, map_coordinates,
                           maximum_filter, minimum_filter)
from .channel_network import connected_surface, forest, distribute_fall, breach
from .tributary_curves import reconnect, fair, trough
from .channel_tangents import tangents, tight_turns


def swath(h, pitch, narrow=False):
    """Continuous confidence in parallel cross-slope hollows on the DEM."""
    score = np.zeros_like(h)
    for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
        interval = pitch*np.hypot(dy,dx)
        n = max(3,round((375. if narrow else 300.)/interval)|1)
        kernel = (np.eye(n,dtype=bool)[::dx] if dx*dy else
                  np.ones((n if dy else 1,n if dx else 1),bool))
        line = np.zeros_like(h)
        # Detect the valley from both sides at several bank spacings.
        for k in range(1,2 if narrow else 1+max(1,round(120./interval))):
            a = np.roll(h,(k*dx,-k*dy),(0,1))
            b = np.roll(h,(-k*dx,k*dy),(0,1))
            depth = np.minimum(a,b)-h
            depth[:k] = depth[-k:] = 0.
            depth[:,:k] = depth[:,-k:] = 0.
            core = minimum_filter(depth,footprint=kernel,mode='constant')
            line = np.maximum(line, maximum_filter(core,footprint=kernel,mode='constant')/k)
        # A nearby similar axis matters more than a single natural valley.
        # Allow a stagger along the valley to include offset neighbours.
        density = line if narrow else maximum_filter(line,footprint=kernel,mode='constant')
        outer = max(3,round(560./interval))
        padded = np.pad(density,outer)
        neighbour = np.zeros_like(h)
        for offset in range(max(2,round(130./interval)),outer+1):
            for sign in (-1,1):
                r,c = outer+sign*dx*offset,outer-sign*dy*offset
                neighbour = np.maximum(neighbour,padded[r:r+len(h),c:c+h.shape[1]])
        score = np.maximum(score,np.minimum(line,neighbour))
    return np.clip(score/.24,0.,1.)


def _refine(z,wet,receivers,region,editable,pitch,seed):
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    inside = np.ones_like(wet)
    links,area,order = forest(z,inside,seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    h = z[region]
    mobile = editable[region] & ~seeds[region]
    clearance = distance_transform_edt(mobile)*pitch
    fade = np.minimum(1.,clearance/135.)
    rng = np.random.default_rng(seed)
    def noise(scale):
        a = gaussian_filter(rng.standard_normal(h.shape),scale/pitch)
        return a/max(a.std(),1.e-8)

    network = (area[local]*pitch**2>=480000.) & ~seeds[region]
    dist = distance_transform_edt(~network)*pitch if network.any() else np.full_like(h,np.inf)
    paired = swath(h,pitch)*mobile
    reach = max(3,round(190./pitch)|1)
    support = gaussian_filter(maximum_filter(paired,size=reach),68./pitch)
    influence = fade*np.minimum(1.,1.65*support)*np.clip((dist-35.)/110.,0.,1.)
    # Bank spacing varies along the fall line. Transport the two sides
    # through a shared smooth field so adjacent troughs cannot cross.
    grid = np.indices(h.shape,dtype=float)
    velocity = np.array([noise(155.)*56.+noise(74.)*19. for _ in range(2)])*influence
    pos = grid.copy()
    for _ in range(5):
        pos -= np.array([map_coordinates(v,pos,order=1,mode='nearest')
                         for v in velocity])/(5*pitch)
    moved = map_coordinates(h,pos,order=1,mode='nearest')
    # Attenuate only the narrow repeating residual, retaining the
    # underlying trend and transferring the grain of the two shoulders.
    detail = moved-gaussian_filter(moved,70./pitch)
    banks = moved-influence*np.clip(detail,-4.,4.)*.74

    # Fair angular approaches on the dominant upstream branch. Only
    # move the floor near an abrupt turn or a sustained straight run.
    turns = tight_turns(links,area,local,seeds.ravel(),pitch)
    drift = tangents(h,links,area,local,mobile,pitch,rng)
    adjust = (turns | (np.linalg.norm(drift,axis=0)>2.)) & network & mobile
    ids = local[network]
    if adjust.any():
        index = np.full(z.size,-1,dtype=int)
        index[ids] = np.arange(len(ids))
        dest = index[links[ids]]
        dest = np.where(dest<0,index[ids],dest)
        points = np.argwhere(network)*float(pitch)
        distance = distance_transform_edt(~adjust)*pitch
        weight = np.exp(-.5*(distance/145.)**2)
        curve = fair(points,dest,area[ids],clearance[network],pitch,drift[:,network].T)
        curve = points + (curve-points)*weight[network,None]
        bed = trough(h.shape,curve,dest,h[network]-.078*pitch,pitch)
        blend = fade*weight
        fill = np.clip(gaussian_filter(h,95./pitch)-h,0.,5.)
        banks += blend*(np.minimum(banks+fill,bed)-banks)
    proposal = z.copy()
    proposal[region] += np.clip(banks-h,-14.,12.)
    proposal[~editable] = z[~editable]
    step = np.full_like(z,1.e-10)
    def project(proposal):
        routed = connected_surface(proposal,inside,seeds,step)
        held = ~editable & (routed>z)
        if held.any():
            reconnect(proposal,routed,z,receivers,order,held,seeds,editable,step)
            routed = connected_surface(proposal,inside,seeds,step)
            pending = ~editable & (routed>z)
            if pending.any():
                breach(proposal,z,receivers.ravel(),order,pending,seeds,editable)
                routed = connected_surface(proposal,inside,seeds,step)
        if not np.array_equal(routed[~editable],z[~editable]):
            raise ValueError('Fixed inlet could not drain')
        rec, _, current_order = forest(routed,inside,seeds)
        result = distribute_fall(routed,inside,seeds,editable,rec,current_order,.001)
        return result, held

    result, held = project(proposal)
    # Projection can leave a second straight incision alongside the
    # new floor. Re-evaluate the actual drainage after changing the banks.
    # Retain the dominant stream and let the shallower sides relax.
    for _ in range(2):
        paired = swath(result[region],pitch,narrow=True)*mobile
        if not paired.any():
            break
        _,acc,_ = forest(result,inside,seeds)
        runoff = acc[local]*pitch**2/1.e6
        zone = maximum_filter(paired,size=max(3,round(220./pitch)|1))
        weight = np.minimum(1.,gaussian_filter(zone,56./pitch)*1.6)*fade
        # Flow-weighted movement, shared by the banks on each side.
        # Narrow unchannelled notches merge into the slope at the toe.
        a = result[region]
        coords = grid.copy()
        v = np.array([noise(132.) for _ in range(2)])*weight*62.
        for _ in range(4):
            coords -= np.array([map_coordinates(u,coords,order=1,mode='nearest')
                                 for u in v])/(4*pitch)
        carried = map_coordinates(a,coords,order=1,mode='nearest')
        retain = runoff/(runoff+.28)
        target = carried + .85*(1.-retain)*(gaussian_filter(carried,93./pitch)-carried)
        proposal = result.copy()
        proposal[region] += weight*np.clip(target-a,-7.,8.)
        proposal[region] = h+np.clip(proposal[region]-h,-15.,14.)
        proposal[~editable] = z[~editable]
        result, blocked = project(proposal)
        held |= blocked
    return result, int(adjust.sum()), int(held.sum())


def refine(z, wet, receivers, region, editable, pitch, seed):
    """Check the entire connected result, even when only one window moved."""
    from .flow_form import finish_channels
    result, adjusted, held = _refine(z, wet, receivers, region, editable, pitch, seed)
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    result = finish_channels(result, np.ones_like(wet), wet, seeds, editable, pitch, seed)
    return result, adjusted, held
