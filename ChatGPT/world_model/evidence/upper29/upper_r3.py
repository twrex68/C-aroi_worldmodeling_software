"""Reconstruct tributary relief above a protected valley floor.

Physical units throughout. No terrain IDs, absolute locations or review sites.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from numba import njit
from .valley_refinement import _graph, ramp

@njit
def _water(z, order, dy, dx):
    # Fractional runoff retains oblique flow directions on smooth slopes.
    w=z.shape[1]
    levels=z.ravel()
    flow=np.full(levels.size,dy*dx)
    dirs=(-1,1,-w,w,-w-1,-w+1,w-1,w+1)
    weights=np.empty(8)
    for i in order:
        total=0.
        for k in range(8):
            pitch=dx if k<2 else dy if k<4 else np.hypot(dx,dy)
            slope=max(0.,(levels[i]-levels[i+dirs[k]])/pitch)
            weights[k]=slope**7
            total+=weights[k]
        if total>0:
            for k in range(8):
                flow[i+dirs[k]]+=flow[i]*weights[k]/total
    return flow.reshape(z.shape)


def upper_walls(height, receiver, editable, spacing, *, area=12.e6, reach=1350.,
              resistance=None, reference=None, floor_width=180.):
    """Return proposal and diagnostics in metres. Reroute before adoption.

    area is the upstream area in square metres of a main channel. reach is
    the characteristic wall extent in metres. Positive resistance slows
    incision. If unknown, use a seeded multi-scale field.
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
    ref=z if reference is None else np.asarray(reference,float)
    if (ref.shape!=z.shape or not np.isfinite(ref).all() or
            not np.isfinite(floor_width) or floor_width<0):
        raise ValueError('invalid reference or floor width')
    if not main.any():
        return z.copy(),dict(changed=0),np.zeros_like(main)
    def blur(q,span):
        return gaussian_filter(q,span/step,mode='reflect')
    dist=distance_transform_edt(~main,sampling=step)
    floor=dist<=floor_width
    feather=ramp((dist-floor_width)/(.38*reach))
    collar=ramp((distance_transform_edt(mask,sampling=step)-2*step.max())/(.30*reach))
    # Direct detail transfer from the intact terrain, without filtering
    # its heights. Keep the original lowland and the floor collar.
    base=z+feather*collar*(ref-z)
    margin=blur(ramp(1.-dist/(1.85*reach)),.18*reach)
    near=blur(base,.095*reach)
    wide=blur(base,.36*reach)
    grade=np.hypot(*np.gradient(near,dy,dx))
    side=ramp((blur(grade,.17*reach)-.14)/.29)
    weight=feather*collar*ramp(2.4*margin)*side
    if resistance is None:
        rng=np.random.default_rng(0)
        def field(s):
            return blur(rng.standard_normal(z.shape),s)*np.sqrt(4*np.pi*s*s/(dy*dx))
        resistance=.78*field(.33*reach)+.5*field(.145*reach)+.29*field(.06*reach)
    # Draw runoff from beyond the lip. Small lateral differences in
    # material deflect the contributing paths before erosion begins.
    inside=mask.copy()
    inside[1:-1,1:-1]=True
    region=np.flatnonzero(inside & (dist<2.7*reach))
    # A varying strike crosses the drainage divide. Differential retreat
    # transports existing slope detail instead of imprinting the same
    # radial scallop at every bend. Keep narrow valleys close to source.
    y,x=np.ogrid[:z.shape[0],:w]
    def sample(q,pos):
        return map_coordinates(q,pos,order=1,mode='nearest')
    gy,gx=np.gradient(blur(base,.22*reach),dy,dx)
    mag=np.maximum(.18,np.hypot(gy,gx))
    # The normal and oblique components share the same resistance field.
    hy,hx=np.gradient(blur(resistance,.19*reach),dy,dx)
    uy=.86*gy/mag+.14*np.tanh(reach*hy)
    ux=.86*gx/mag+.14*np.tanh(reach*hx)
    texture=.5*resistance
    for span in (.18,.39,.64):
        offset=[y+span*reach*uy/dy,x+span*reach*ux/dx]
        texture+=.25*sample(resistance,offset)
    motion=.155*reach*blur(np.tanh(texture),.105*reach)
    # Integrate a smooth velocity, with fixed boundaries at the floor.
    u,v=[weight*motion*q/(8*pitch) for q,pitch in zip((uy,ux),step)]
    for _ in range(3):
        pos=[y+u,x+v]
        u,v=u+sample(u,pos),v+sample(v,pos)
    shifted=map_coordinates(near,[y+u,x+v],order=3,mode='nearest')
    # Transport the broad slope only. Retain sub-slope relief in place.
    # Bound local compression by spreading displacement over a shoulder.
    work=base+feather*collar*blur(shifted-near,.083*reach)
    potential=reach*.064*np.tanh(resistance)
    for k in range(4):
        regional=blur(work,.215*reach)
        local=blur(work,.065*reach)
        guide=local+(.72-.145*k)*(regional-local)+potential/(1.+.35*k)
        water=_water(guide,region[np.argsort(-guide.ravel()[region])],dy,dx)
        stream=np.log1p(water/(.073*reach**2))
        stream[main]=0.
        # Compare adjacent ridges and hollows. Routes converging onto
        # one side do not force the opposite side to have the same form.
        load=blur(stream,.042*reach)+.72*blur(stream,.115*reach)
        contrast=blur(load,.31*reach)-load
        hollow=np.tanh(1.65*contrast)
        strength=np.minimum(.85,grade)
        work+=weight*strength*reach*.033*hollow
    # Relax projecting lips at the broader scale. Retain the relief at
    # native resolution rather than blurring the final elevation raster.
    result=work-.83*weight*np.maximum(near-wide,0.)
    result[~mask|floor]=z[~mask|floor]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
        protected_floor=int(floor.sum()),max_change_m=float(abs(result-z).max())),floor
