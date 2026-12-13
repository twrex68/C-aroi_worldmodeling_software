"""Reconstruct tributary relief above a protected valley floor.

Physical units throughout. No terrain IDs, absolute locations or review sites.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.ndimage import map_coordinates
from .valley_refinement import _graph, ramp

from .upper_valley import _water

def upper_walls(height, receiver, editable, spacing, *, area=12.e6, reach=1350.,
              resistance=None, reference=None, floor_width=180.):
    """Return proposal and diagnostics in metres. Reroute before adoption.

    area is the upstream area in square metres of a main channel. reach is
    the characteristic wall extent in metres. Positive resistance deflects
    incision. If unknown, use the surrounding relief.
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

    # Select deep valleys by their missing height relative to the
    # surrounding mass. Spread the signal before estimating orientation:
    # a local channel normal reproduces each bend on the upper walls.
    near=blur(base,.070*reach)
    terrain=blur(base,.37*reach)
    shoulder=blur(base,.68*reach)
    outer=blur(mask.astype(float),.28*reach)
    depth=blur(np.maximum(shoulder-near,0.)*main,.34*reach)
    support=blur(main.astype(float),.34*reach)
    drop=depth/(support+.0007)
    selection=ramp((drop/reach-.085)/.145)*ramp((outer-.45)/.43)
    weight=selection*feather*collar
    gy,gx=np.gradient(terrain,dy,dx)
    if resistance is None:
        # Use the relief of the surrounding land as a material proxy.
        resistance=(blur(base,.16*reach)-shoulder)/(.12*reach)
    sy,sx=np.gradient(blur(resistance,.22*reach),dy,dx)
    gy=gy+.065*np.tanh(reach*sy)
    gx=gx+.065*np.tanh(reach*sx)
    speed=np.maximum(.18,np.hypot(gy,gx))
    uy,ux=gy/speed,gx/speed
    # Contour-relative height on two scales. Projecting the lateral
    # contrast down the fall line lets separate divides and hollows
    # cross the inherited rim without moving the trunk.
    ids=np.flatnonzero(weight)
    y,x=divmod(ids,w)
    y,x=y.astype(float),x.astype(float)
    def read(a,y,x):
        return map_coordinates(a,[y,x],order=1,mode='nearest')
    def lateral(a,span):
        yy=ux*(span/dy)
        xx=-uy*(span/dx)
        i,j=np.ogrid[:a.shape[0],:w]
        return a-.5*(read(a,i+yy,j+xx)+read(a,i-yy,j-xx))
    relief=lateral(near,.30*reach)+.55*lateral(blur(base,.16*reach),.61*reach)
    carried=np.zeros_like(base)
    total=np.zeros_like(y)
    survival=np.ones_like(y)
    coverage=mask.astype(float)
    for k in range(10):
        v,u=read(uy,y,x),read(ux,y,x)
        y+=v*.092*reach/dy
        x+=u*.092*reach/dx
        # Do not borrow detail from beyond a divide or outside the mask.
        survival*=ramp((read(uy,y,x)*v+read(ux,y,x)*u-.12)/.52)*read(coverage,y,x)
        q=survival*(k+1)
        carried.flat[ids]+=q*read(relief,y,x)
        total+=q
    carried.flat[ids]/=total+3.
    # Retire the broad projecting lip, keeping fine native relief.
    correction=.90*carried-.44*relief-.66*np.maximum(near-terrain,0.)
    correction=.115*reach*np.tanh(correction/(.115*reach))
    work=base+weight*blur(correction,.055*reach)
    # Capture contributing branches outside the transition zone.
    region=np.flatnonzero((dist<3*reach)&mask)
    guide=blur(work,.068*reach)+.024*reach*np.tanh(resistance)
    water=_water(guide,region[np.argsort(-guide.ravel()[region])],dy,dx)
    runoff=blur(np.log1p(water/(.12*reach**2)),.045*reach)
    result=work+.031*reach*weight*np.tanh(blur(runoff,.24*reach)-runoff)
    result[~mask|floor]=z[~mask|floor]
    return result,dict(changed=int((result!=z).sum()),anchors=int(main.sum()),
        protected_floor=int(floor.sum()),max_change_m=float(abs(result-z).max())),floor

