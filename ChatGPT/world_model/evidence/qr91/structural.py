"""Analytical structural specimens, not an LP dispatcher or qualified carver.

Separate initial landform geometry, lithology, fluvial evolution, and glacial
or alluvial overprint. No LV87 heights, inherited receivers, Earth patches,
or post-process noise texture. All constants are engineering hypotheses.
These analytical boundary outlets have no authority over world hydrology.
"""
from dataclasses import dataclass
import heapq
import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt, gaussian_filter

from world_model.terrain_quality import require_reusable


@dataclass(frozen=True)
class Frame:
    size: int
    spacing_m: float = 50.
    origin_x_m: float = -12800.
    origin_y_m: float = -12800.

    def coordinates(self):
        if self.size < 9 or self.spacing_m != 50.:
            raise ValueError('Native 50 m structural specimens required')
        return np.meshgrid(self.origin_x_m + np.arange(self.size)*self.spacing_m,
                           self.origin_y_m + np.arange(self.size)*self.spacing_m)


def perturbation(x, y, seed, amplitude):
    """Low-amplitude initial heterogeneity; never added to final elevations."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(x)
    for wavelength in (6100., 3300., 1700., 850., 430.):
        for _ in range(3):
            angle, phase = rng.uniform(0, 2*np.pi, 2)
            out += (wavelength/6100.)**.75*np.sin(
                2*np.pi*(x*np.cos(angle)+y*np.sin(angle))/wavelength+phase)
    return amplitude*out/4.


def initial_surface(family, frame, seed):
    x, y = frame.coordinates()
    if family == 'canyon_mesa':
        # Resistant, gently tilted cap and lower receiving country. The
        # irregular external edge is not a ring of equal radial ravines.
        edge = 1000.+1000.*np.sin(y/6100.)+430.*np.sin(y/2400.+.7)
        t = np.clip((edge-x+800.)/1700., 0., 1.)
        cap = t*t*(3.-2.*t)
        datum = 1120.+.006*y+.003*x
        height = datum+950.*cap+perturbation(x,y,seed,16.)
        uplift = np.zeros_like(x)
        # A weak substrate between persistent resistant bed packages.
        structure = 1900.+.006*y+.003*x
        return height, uplift, structure
    if family == 'sharp_alpine':
        # Persistent massif and subsidiary structural ridges separated by
        # saddles. Strong east-facing relief, not a radially rounded hill.
        axis = -2300.+700.*np.sin(y/5100.)
        ridge = np.exp(-((x-axis)/4700.)**2)
        spur = .45*np.exp(-((x+6500.+.38*y)/2900.)**2)
        long = .73+.19*np.cos(y/4400.)+.08*np.cos(y/1700.+.5)
        uplift = (ridge+.35*spur)*long
        height = 1300.+.012*y+2150.*np.minimum(uplift,1.15)
        height += perturbation(x,y,seed,100.)
        return height, uplift, np.zeros_like(x)
    if family == 'hill_plain':
        # A dissected upland terminates into an open receiving plain. R19
        # hill relief scale is a world binding later, not a new absolute base.
        edge = 1500.+900.*np.sin(y/7400.)
        t = np.clip((edge-x+4000.)/8000.,0.,1.)
        hills = t*t*(3.-2.*t)
        regional = 640.+.0025*y-.0015*x
        height = regional+155.*hills+perturbation(x,y,seed,27.)*hills
        return height, hills, np.zeros_like(x)
    raise ValueError('Unknown structural family')


@njit
def flood_receivers(height, spacing):
    """Priority-flood topology only; no filled heights are installed as terrain.

    Receiver paths through numerical initial pits may temporarily be uphill.
    The implicit erosion solve cuts those routes; legitimate world lakes are
    outside this analytical-only model and must not use this assumption.
    """
    ny,nx=height.shape
    count=ny*nx
    seen=np.zeros(count,np.uint8)
    level=height.ravel().copy()
    parent=np.full(count,-1,np.int64)
    order=np.empty(count,np.int64)
    heap=[(0.,np.int64(0))]
    heap.pop()
    for i in range(count):
        y,x=i//nx,i%nx
        if y==0 or x==0 or y==ny-1 or x==nx-1:
            seen[i]=1
            heapq.heappush(heap,(level[i],np.int64(i)))
    n=0
    while heap:
        value,i=heapq.heappop(heap)
        order[n]=i;n+=1
        y,x=i//nx,i%nx
        for dy in range(-1,2):
            for dx in range(-1,2):
                yy,xx=y+dy,x+dx
                if (dy==0 and dx==0) or yy<0 or xx<0 or yy>=ny or xx>=nx:
                    continue
                j=yy*nx+xx
                if seen[j]:continue
                seen[j]=1
                parent[j]=i
                if level[j]<=value:level[j]=np.nextafter(value,np.inf)
                heapq.heappush(heap,(level[j],np.int64(j)))
    receiver=np.full(count,-1,np.int64)
    length=np.ones(count,np.float64)*spacing
    for i in range(count):
        y,x=i//nx,i%nx
        if y==0 or x==0 or y==ny-1 or x==nx-1:continue
        best=0.
        for dy in range(-1,2):
            for dx in range(-1,2):
                yy,xx=y+dy,x+dx
                if dy==0 and dx==0:continue
                j=yy*nx+xx
                distance=spacing*np.sqrt(float(dx*dx+dy*dy))
                grade=(level[i]-level[j])/distance
                if grade>best:
                    best=grade;receiver[i]=j;length[i]=distance
        if receiver[i]<0:
            receiver[i]=parent[i]
            yy,xx=parent[i]//nx,parent[i]%nx
            length[i]=spacing*np.sqrt(float((yy-y)**2+(xx-x)**2))
    area=np.ones(count,np.float64)*spacing*spacing
    for k in range(count-1,-1,-1):
        i=order[k]
        if receiver[i]>=0:area[receiver[i]]+=area[i]
    return receiver,length,area,order


@njit
def erode(height, receiver, length, area, order, mobility, uplift, dt):
    """Implicit n=1 stream-power experiment, time is uncalibrated model time."""
    z=height.ravel().copy()
    k=mobility.ravel()
    u=uplift.ravel()
    for index in range(len(order)):
        i=order[index];r=receiver[i]
        if r<0:continue
        coefficient=k[i]*np.sqrt(area[i])/length[i]*dt
        top=z[i]+dt*u[i]
        z[i]=min(top,(top+coefficient*z[r])/(1.+coefficient))
    return z.reshape(height.shape)


def _lithology(z, structure, enabled):
    if not enabled:return np.full_like(z,.00075)
    relative=z-structure
    # Finite beds with different resistance, not a sinusoid painted onto
    # elevation. Resistant cap, lower ledge, weak intervening strata.
    cap=1./(1.+np.exp(-np.clip((relative-50.)/12.,-50,50)))
    ledge=np.exp(-((relative+275.)/34.)**4)
    return .0012*(1.-.965*cap)*(1.-.90*ledge)


def evolve(family, frame, seed, *, steps=180, structural_effect=True, checkpoint=None):
    quality=dict(schema='terrain-quality-state-v1',origins=[dict(run_id='qr91-structural-analytical')],
                 morphology_state='development')
    require_reusable(quality,'development_input')
    initial,uplift,structure=initial_surface(family,frame,seed)
    if checkpoint is None:
        z=initial.copy();start=0
    else:
        require_reusable(checkpoint['quality'],'restart')
        if checkpoint['family']!=family or checkpoint['seed']!=seed or checkpoint['frame']!=frame:
            raise ValueError('Restart belongs to a different structural specimen')
        if checkpoint['structural_effect']!=structural_effect:
            raise ValueError('Restart process switches changed')
        z=checkpoint['height'].copy();start=checkpoint['step']
    if steps<start:raise ValueError('Cannot reverse an erosion checkpoint')
    for step in range(start,steps):
        receiver,length,area,order=flood_receivers(z,frame.spacing_m)
        if family=='canyon_mesa':
            mobility=_lithology(z,structure,structural_effect)
            u=np.zeros_like(z);dt=350.
            diffuse=.014
        elif family=='sharp_alpine':
            mobility=np.full_like(z,.00018)
            u=.0018*uplift;dt=350.
            diffuse=.006
        else:
            mobility=np.full_like(z,.00021)
            u=.000015*uplift;dt=120.
            diffuse=.08
        z=erode(z,receiver,length,area,order,mobility,u,dt)
        # Conservative nearest-neighbor transport in the analytical interior.
        # It redistributes material; it is not curvature-only crest clipping.
        flux=diffuse*(z[2:,1:-1]+z[:-2,1:-1]+z[1:-1,2:]+z[1:-1,:-2]-4*z[1:-1,1:-1])
        z[1:-1,1:-1]+=flux
    checkpoint=dict(family=family,seed=seed,frame=frame,step=steps,height=z.copy(),
                    structural_effect=structural_effect,quality=quality)
    pre_overprint=z.copy()
    receiver,length,area,order=flood_receivers(z,frame.spacing_m)
    area=area.reshape(z.shape)
    if structural_effect and family in {'sharp_alpine','hill_plain'}:
        z=_valley_overprint(family,z,area,frame.spacing_m)
    return dict(height=z,initial=initial,pre_overprint=pre_overprint,area_m2=area,
                checkpoint=checkpoint,quality=quality)


def _valley_overprint(family,z,area,spacing):
    """Area-dependent troughs or alluvial valley floors, preserving divides.

    No rate or glacier history is inferred. This is an explicit cross-profile
    construction hypothesis to test against locally qualified fine sections.
    """
    threshold=1.8e6 if family=='sharp_alpine' else .8e6
    channel=area>threshold
    if not channel.any():return z.copy()
    distance,indices=distance_transform_edt(~channel,sampling=spacing,return_indices=True)
    floor=z[tuple(indices)]
    a=area[tuple(indices)]/1e6
    if family=='sharp_alpine':
        width=np.clip(95.*a**.32,100.,650.)
        # Flat-ish lower trough, steep walls above; broader downstream.
        trough=floor-65.+65.*(distance/width)**2.15
        cut=np.minimum(z,trough)
        # Only cut valleys, never all slopes or interfluves with one filter.
        return np.maximum(z-520.,cut)
    width=np.clip(60.*a**.25,50.,240.)
    floodplain=floor+.0015*distance+.00005*distance**2
    blend=np.clip(1.-distance/(2.5*width),0.,1.)
    # Depositional infilling, not a miniature sharp canyon in every hill.
    deposit=np.maximum(z,floodplain)
    return z+blend*np.minimum(deposit-z,12.)
