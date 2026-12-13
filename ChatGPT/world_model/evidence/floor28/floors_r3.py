"""Continuous valley floors from distributed channel constraints.

Physical units throughout. No terrain IDs, absolute locations or review sites.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from .valley_refinement import _graph, ramp

def continuous_floors(height, receiver, editable, spacing, *, area=12.e6, reach=1350.,
              resistance=None):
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
    if not main.any() or not mask.any():
        return z.copy(),dict(changed=0,anchors=int(main.sum()))
    def blur(a,s):
        return gaussian_filter(a,s/step,mode='reflect')
    # Blur channel mass rather than treating each D8 edge as a hard
    # elevation constraint. A straight run of samples has unit density.
    def density(signal,s):
        return blur(signal,s)*np.sqrt(2*np.pi)*s/step.mean()
    radius = max(1.28*step.max(),reach*.049)

    main_weight = main.astype(float)
    influence = density(main_weight,radius*1.55)
    corridor = ramp(blur(main_weight,.45*reach)*4*reach/step.mean())
    collar = ramp((distance_transform_edt(mask,sampling=step)-2*step.max())/(.44*reach))
    # Concentrated side drainage relieves the rims. Ridges between
    # tributaries retain relief. The main trunk is excluded from this
    # signal so it cannot impart a repeated cross section.
    threshold = reach**2
    side = np.minimum(1.,flux.reshape(z.shape)/(.27*threshold))
    side[main]=0
    gullies = density(side**1.4,reach*.073)
    broader = blur(gullies,reach*.235)
    near = blur(z,.058*reach)
    wide = blur(z,.31*reach)
    grade = np.hypot(*np.gradient(near,dy,dx))
    if resistance is None:
        # A continuous material field bends the slope contours at
        # several wavelengths. It is never added to the heights.
        rng=np.random.default_rng(0)
        def field(s):
            return blur(rng.standard_normal(z.shape),s)*np.sqrt(4*np.pi*s*s/(dy*dx))
        resistance=.78*field(.52*reach)+.54*field(.21*reach)+.23*field(.083*reach)
    contrast = np.tanh((broader-gullies)*1.75+.30*np.tanh(resistance))
    form = blur(contrast,.05*reach)
    slope = ramp((blur(grade,.12*reach)-.12)/.36)
    lip = np.maximum(near-wide,0.)
    # Compare hollows and spur roots on either side of the direction of
    # steepest descent. Extend that transverse structure obliquely into
    # the lower flank. The direction follows local relief rather than
    # radiating from the nearest channel pixel.
    gy,gx=np.gradient(wide,dy,dx)
    ry,rx=np.gradient(blur(resistance,.18*reach),dy,dx)
    gy+=.13*reach*ry
    gx+=.13*reach*rx
    mag=np.maximum(.16,np.hypot(gy,gx))
    iy,ix=np.indices(z.shape,dtype=float)
    def sample(a,y,x):
        return map_coordinates(a,[y,x],order=1,mode='nearest')
    contrast=np.zeros_like(z)
    source=blur(z,.082*reach)
    for span in (.15,.33,.54):
        y=iy+span*reach*gy/(dy*mag)
        x=ix+span*reach*gx/(dx*mag)
        py=.28*reach*gx/(dy*mag)
        px=-.28*reach*gy/(dx*mag)
        crest=sample(source,y,x)-.5*(sample(source,y-py,x-px)+sample(source,y+py,x+px))
        contrast+=np.tanh(crest/(.047*reach))/3
    spurs=blur(contrast,.076*reach)
    spurs-=blur(spurs,.42*reach)
    walls=slope*(.015*reach*form+.116*reach*spurs-.37*lip)+.22*(near-z)
    # Advect the existing surface across the slope. The velocity is
    # continuous through bends and tends to zero near the floor. Scaling
    # and squaring reduces foldover where two steep faces approach.
    grad=np.gradient(blur(z,.135*reach),dy,dx)
    length=np.hypot(*grad)
    fraction=np.exp(-2.8*density(main_weight,.163*reach))
    drive=np.tanh(resistance+.45*(broader-gullies))
    amount=blur(.155*reach*drive*fraction*slope,.095*reach)
    yy,xx=np.ogrid[:z.shape[0],:w]
    u,v=[amount*g/(pitch*8*np.maximum(length,.29)) for g,pitch in zip(grad,step)]
    for _ in range(3):
        pos=[yy+u,xx+v]
        u,v=(u+map_coordinates(u,pos,order=1,mode='nearest'),
             v+map_coordinates(v,pos,order=1,mode='nearest'))
    shifted=map_coordinates(z,[yy+u,xx+v],order=3,mode='nearest')
    # Ease sharp compressions in the transported slope. Thin ridges
    # remain outside this relief gate.
    steep=np.hypot(*np.gradient(shifted,dy,dx))
    soften=blur(ramp((steep-.72)/.49),.064*reach)
    shifted+=.79*soften*(blur(shifted,.095*reach)-shifted)
    surface=blur(shifted,radius)
    # Join the two flanks through a common smoothly varying bed. Spread
    # differences from the input bed over the full toe, never pinning a
    # one-cell-wide line. Repeat once to reduce long-profile bias.
    blend = 1.-np.exp(-3.2*influence)
    work = shifted+walls*(1-blend)+.79*blend*(surface-shifted)
    for width in (radius*2.3,radius*1.22):
        mass=density(main_weight,width)
        bias=density((work-z)*main_weight,width)
        work-=bias/np.maximum(mass,.015)*(1.-np.exp(-1.65*mass))
    # A final scale-space pass spans the join itself.
    work+=ramp(influence/.35)*(blur(work,.025*reach)-work)
    weight = collar*corridor
    weight[~mask]=0.
    result = z+weight*(work-z)
    result[weight==0] = z[weight==0]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
        bed_shift_p95_m=float(np.percentile(abs(result[main]-z[main]),95)),
        max_change_m=float(abs(result-z).max()))
